"""Quy trình phân tích một file, dùng chung cho website (chế độ inline) và worker (chế độ queue).

Chỉ phân tích tĩnh: đọc nội dung file, KHÔNG BAO GIỜ chạy file được tải lên.
"""
import hashlib
import json
import logging
import os
import re
import time

import magic

import engines
import jobs
import outbound
import outbox
import threat_scoring
from audit_logger import AuditLogger
from database import db
from email_alerter import DEFAULT_ALERT_CONFIG, EmailAlerter
from pdf_generator import PDFReportGenerator
from quarantine_manager import QuarantineManager
from virustotal_api import VirusTotalAPI

logger = logging.getLogger(__name__)

virustotal = VirusTotalAPI()  # tắt khi chưa có VIRUSTOTAL_API_KEY
email_alerter = EmailAlerter.from_environment()
pdf_generator = PDFReportGenerator()
audit_logger = AuditLogger()

# File chờ phân tích, và file đã phân tích nhưng chưa bị cách ly để người dùng có thể bấm "Cách ly"
UPLOAD_DIR = os.path.abspath('uploads')
SAMPLE_PREFIX = 'sample_'
SAMPLE_MAX_AGE = 24 * 3600  # giây
os.makedirs(UPLOAD_DIR, exist_ok=True)

jobs.create_table()
outbox.create_table()
quarantine_manager = QuarantineManager(restore_dir=os.path.join(UPLOAD_DIR, 'restored'))

NO_SAMPLE = 'Không còn file đã tải lên trên máy chủ'
BROKEN = 'Hệ thống gặp lỗi khi phân tích file này'


class ClamAVNotReady(Exception):
    pass


def sample_path(analysis_id):
    return os.path.join(UPLOAD_DIR, f'{SAMPLE_PREFIX}{int(analysis_id)}.bin')


def remove_old_samples():
    """Xóa các mẫu tạm quá hạn (chỉ file do hệ thống tự tạo: sample_<id>.bin)."""
    for name in os.listdir(UPLOAD_DIR):
        if re.fullmatch(SAMPLE_PREFIX + r'\d+\.bin', name):
            path = os.path.join(UPLOAD_DIR, name)
            try:
                if time.time() - os.path.getmtime(path) > SAMPLE_MAX_AGE:
                    os.remove(path)
            except OSError as e:
                logger.warning(f"Could not remove old sample {name}: {e}")


def clamav_ready():
    clamav = next(e for e in engines.ENGINES if e.name == 'clamav')
    info = clamav.info()
    return info['state'] == 'ready' and bool(info['data_version'])


class FileAnalyzer:
    def analyze_file(self, file_path, data=None):
        """Phân tích nội dung file. Truyền data khi đã có sẵn trong bộ nhớ, vì phần mềm diệt virus
        trên máy có thể xóa bản ghi ra đĩa trước khi kịp đọc."""
        if data is None:
            with open(file_path, 'rb') as f:
                data = f.read()
        sample = engines.Sample(data, os.path.basename(file_path))
        results = engines.run(sample)
        threats = engines.to_threats(results)
        network = threat_scoring.count_network_indicators(sample.text)

        analysis_result = {
            'status': 'completed',
            'is_malicious': False,
            'threat_level': 0,
            'file_hashes': {name: hashlib.new(name, data).hexdigest() for name in ('md5', 'sha1', 'sha256')},
            'engines': results,
            'coverage': engines.coverage(results),
            'details': {
                'file_size': len(data),
                'file_type': magic.from_buffer(data, mime=True),
                'file_extension': os.path.splitext(file_path)[1].lower(),
                'line_count': len(sample.text.splitlines()) if sample.is_text else 0,
                'sandbox_analysis': {'executed': False, 'network_activity': network > 0, 'detected_threats': threats},
                'suspicious_patterns': len(threats),
                'network_connections': network,  # chỉ để hiển thị, không cộng điểm
            },
        }

        if virustotal.enabled:
            vt_result = virustotal.check_file_hash(sample.sha256)
            analysis_result['virustotal'] = vt_result
            if threat_scoring.virustotal_is_malicious(vt_result):
                threats.append({
                    'type': 'VirusTotal Detection',
                    'description': f"{vt_result['stats']['malicious']} engine trên VirusTotal cảnh báo",
                    'severity': 'Critical',
                })

        try:
            analysis_result['iocs'] = sample.iocs
            threats.extend({
                'type': indicator['type'],
                'description': f"{indicator['reason']}: {indicator['value'][:50]}",
                'severity': indicator['severity'],
            } for indicator in sample.iocs['suspicious_indicators'])
        except Exception:
            logger.exception('IOC extraction failed')
            analysis_result['iocs'] = {'error': 'Không trích xuất được'}

        score = threat_scoring.calculate_score(threats, analysis_result.get('virustotal'))
        analysis_result['threat_level'] = score
        analysis_result['is_malicious'] = score > threat_scoring.MALICIOUS_THRESHOLD
        return analysis_result


def submit(user_id, file_name, data, ip_address, extra, worker=None):
    """Ghi nhận file tải lên và tạo job. Trả về job."""
    analysis_id = db.log_analysis(user_id, file_name, len(data), json.dumps({'status': 'queued', **extra}))
    try:
        with open(sample_path(analysis_id), 'wb') as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())  # máy chủ mất điện ngay sau đó vẫn còn file
    except OSError:  # phần mềm diệt virus trên máy chủ chặn ghi, chế độ inline vẫn phân tích được từ bộ nhớ
        logger.warning('Could not write the uploaded sample to disk')
    return jobs.add(analysis_id, user_id, ip_address, worker)


def process(analysis_id, ip_address=None, data=None, wait_for_clamav=False):
    """Phân tích, báo cáo, cách ly. Mỗi bước xong được lưu ngay, chạy lại sau sự cố thì bỏ qua bước đã xong."""
    row = db.get_analysis(analysis_id)
    if not row:
        raise FileNotFoundError(NO_SAMPLE)
    result, name = json.loads(row['analysis_result']), row['file_name']
    user = db.get_user_by_id(row['user_id']) or {}
    owner = {'user_id': row['user_id'], 'username': user.get('username', 'Unknown')}
    path = sample_path(analysis_id)

    def save():
        db.update_analysis_result(analysis_id, json.dumps(result))

    if 'threat_level' not in result:
        if data is None:
            with open(path, 'rb') as f:
                data = f.read()
        found = FileAnalyzer().analyze_file(name, data)
        clamav = next((e for e in found.get('engines', []) if e['engine'] == 'clamav'), None)
        if wait_for_clamav and clamav and clamav['status'] == 'error' and not clamav_ready():
            raise ClamAVNotReady  # ClamAV dừng giữa chừng, chưa ghi kết quả thiếu
        result.update(found, status='processing', analysis_id=analysis_id)
        save()
        audit_logger.log_file_analysis(
            **owner, file_name=name, file_size=row['file_size'], threat_level=result['threat_level'],
            is_malicious=result.get('is_malicious', False), ip_address=ip_address, analysis_id=analysis_id)

    level, email = result['threat_level'], user.get('email')

    if not outbound.GATEWAY and 'email_alert_sent' not in result:
        result['email_alert_sent'] = False
        if email and level >= DEFAULT_ALERT_CONFIG['alert_threshold']:
            try:
                sent = email_alerter.send_threat_alert(
                    recipient_emails=[email], analysis_result=result, file_name=name, threat_level=level)
                result['email_alert_sent'] = bool(sent) and not email_alerter.demo_mode
            except Exception:
                logger.exception('Failed to send email alert')
        save()

    if 'pdf_report' not in result:
        try:
            # Mã lượt phân tích trong tên file để hai báo cáo tạo cùng lúc không ghi đè nhau
            safe = ''.join(c for c in name if c.isalnum() or c in ' -_')[:50]
            pdf_path = pdf_generator.generate_report(
                analysis_result=result, file_name=name,
                output_filename=f"report_{safe}_{time.strftime('%Y%m%d_%H%M%S')}_{analysis_id}.pdf")
            result['pdf_report'] = {'generated': True, 'path': pdf_path, 'filename': os.path.basename(pdf_path)}
            audit_logger.log_report_generation(
                **owner, report_type='PDF', report_id=os.path.basename(pdf_path), ip_address=ip_address)
        except Exception:
            logger.exception('Failed to generate PDF report')
            result['pdf_report'] = {'generated': False, 'error': 'Không tạo được báo cáo'}
        if not outbound.GATEWAY:
            result['pdf_sent_to_email'] = False
        save()
        if not outbound.GATEWAY and email and result['pdf_report']['generated']:
            try:
                sent = email_alerter.send_report_email(
                    recipient_email=email, analysis_result=result, file_name=name, pdf_path=result['pdf_report']['path'])
                result['pdf_sent_to_email'] = bool(sent) and not email_alerter.demo_mode
            except Exception:
                logger.exception('Failed to send PDF report via email')

    if 'quarantine' not in result:
        try:
            result['quarantine'] = quarantine_manager.auto_quarantine_if_dangerous(
                file_path=path, original_filename=name, analysis_result=result, **owner,
                threat_threshold=DEFAULT_ALERT_CONFIG['alert_threshold'], delete_original=False)
        except Exception:
            logger.exception('Failed to auto-quarantine')
            result['quarantine'] = {'auto_quarantined': False, 'error': 'Không cách ly được file'}
        save()
        if result['quarantine'].get('auto_quarantined'):
            audit_logger.log_action(
                action_type='QUARANTINE_AUTO', action_description=f"File '{name}' auto-quarantined (Threat: {level}/100)",
                **owner, resource_type='FILE', resource_id=str(analysis_id), ip_address=ip_address, status='SUCCESS',
                details={'file_name': name, 'threat_level': level, 'quarantine_id': result['quarantine'].get('quarantine_id')})

    if result['quarantine'].get('auto_quarantined') and os.path.exists(path):
        os.remove(path)
    if outbound.GATEWAY and email:  # worker không ra được Internet, gateway.py gửi sau
        if level >= DEFAULT_ALERT_CONFIG['alert_threshold']:
            outbox.add(analysis_id, 'alert')
        if result['pdf_report']['generated']:
            outbox.add(analysis_id, 'report')
    result['status'] = 'completed'
    save()
    return result


def mark_failed(analysis_id, reason):
    row = db.get_analysis(analysis_id)
    if row:
        result = {**json.loads(row['analysis_result']), 'status': 'failed', 'error': reason}
        db.update_analysis_result(analysis_id, json.dumps(result))


def run_job(job, data=None):
    """Chạy một job đã nhận. Trả về trạng thái mới: done, queued hoặc failed."""
    may_wait = data is None and job['waits'] < jobs.MAX_WAITS
    try:
        if may_wait and not clamav_ready():
            raise ClamAVNotReady
        process(job['analysis_id'], job['ip_address'], data, wait_for_clamav=may_wait)
    except ClamAVNotReady:
        jobs.wait_for_clamav(job)
        return 'queued'
    except FileNotFoundError:
        jobs.fail(job, NO_SAMPLE)
        mark_failed(job['analysis_id'], NO_SAMPLE)
        return 'failed'
    except Exception:
        logger.exception('Analysis %s failed', job['analysis_id'])
        if data is None and jobs.retry(job, BROKEN):
            return 'queued'
        if data is not None:
            jobs.fail(job, BROKEN)
        mark_failed(job['analysis_id'], BROKEN)
        return 'failed'
    jobs.finish(job)
    return 'done'
