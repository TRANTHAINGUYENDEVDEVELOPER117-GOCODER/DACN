"""Tra cứu VirusTotal bằng mã băm. Không bao giờ gửi file.

Tắt trừ khi có VIRUSTOTAL_API_KEY trong .env. API miễn phí giới hạn 4 lượt mỗi phút
và không được dùng cho sản phẩm thương mại.
"""
import logging
import threading
import time
from typing import Dict

import requests

import outbound
from config import read_secret

logger = logging.getLogger(__name__)

FAILED = {'error': True, 'message': 'Không tra cứu được VirusTotal'}


class VirusTotalAPI:
    base_url = 'https://www.virustotal.com/api/v3'
    min_request_interval = 15  # giây

    def __init__(self):
        self.last_request_time = 0
        self._lock = threading.Lock()

    @property
    def enabled(self) -> bool:
        return outbound.enabled('virustotal') is not False  # chưa hỏi được gateway thì vẫn thử, để lỗi hiện ra

    def _rate_limit(self):
        with self._lock:
            wait = self.min_request_interval - (time.time() - self.last_request_time)
            if wait > 0:
                time.sleep(wait)
            self.last_request_time = time.time()

    def check_file_hash(self, file_hash: str) -> Dict:
        if not self.enabled:
            return {'skipped': True, 'message': 'Chưa cấu hình VirusTotal'}
        if outbound.GATEWAY:
            try:
                return outbound.ask_gateway('virustotal', file_hash, timeout=90)  # gateway có thể phải chờ đến lượt
            except outbound.Skipped as reason:
                return {'skipped': True, 'message': str(reason)}
            except (outbound.Unavailable, TimeoutError):
                return dict(FAILED)
        self._rate_limit()
        try:
            response = requests.get(f'{self.base_url}/files/{file_hash}', timeout=30, headers={
                'x-apikey': read_secret('VIRUSTOTAL_API_KEY'), 'Accept': 'application/json'})
            if response.status_code == 404:
                return {'found': False, 'message': 'File chưa được scan trên VirusTotal'}
            if response.status_code != 200:
                logger.error('VirusTotal API error: %s', response.status_code)
                return dict(FAILED)
            return self._parse_vt_response(response.json())
        except (requests.RequestException, ValueError, AttributeError) as e:
            logger.error('VirusTotal request failed: %s', type(e).__name__)
            return dict(FAILED)

    @staticmethod
    def _parse_vt_response(data: Dict) -> Dict:
        attributes = data.get('data', {}).get('attributes', {})
        stats = attributes.get('last_analysis_stats', {})
        total = sum(stats.values())
        malicious = stats.get('malicious', 0)
        return {
            'found': True,
            'malicious': malicious > 0,
            'detection_rate': round(malicious / total * 100, 2) if total else 0,
            'stats': {key: stats.get(key, 0) for key in ('malicious', 'suspicious', 'undetected', 'harmless', 'timeout')},
            'total_engines': total,
            'detections': [
                {'engine': name, 'result': r.get('result') or 'Malicious', 'category': 'malicious'}
                for name, r in attributes.get('last_analysis_results', {}).items() if r.get('category') == 'malicious'][:10],
            'file_type': attributes.get('type_description', 'Unknown'),
            'file_size': attributes.get('size', 0),
            'first_seen': attributes.get('first_submission_date', ''),
            'last_analysis': attributes.get('last_analysis_date', ''),
            'reputation': attributes.get('reputation', 0),
            'tags': attributes.get('tags', []),
        }
