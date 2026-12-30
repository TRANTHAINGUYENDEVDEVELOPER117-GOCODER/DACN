"""
Luật phân tích tĩnh và cách chấm điểm đe dọa (0-100).

Nguyên tắc:
- Mỗi luật chỉ tính điểm MỘT lần, dù xuất hiện bao nhiêu lần trong file.
- Dấu hiệu bình thường (URL, email, fetch, curl...) không cộng điểm.
- Các dấu hiệu cùng nhóm (group) từ nhiều engine chỉ tính một lần, lấy mức cao nhất.
- Điểm của nhóm Low và Medium có trần, nên nếu không có dấu hiệu High/Critical
  thì file không thể vượt ngưỡng "độc hại".
- Khớp chữ ký hoặc mã băm mã độc đã biết thì điểm không thấp hơn KNOWN_MALWARE_FLOOR.
"""
import json
import re
from typing import Dict, List

MALICIOUS_THRESHOLD = 50  # điểm > ngưỡng này => is_malicious
KNOWN_MALWARE_FLOOR = 90  # điểm tối thiểu khi khớp chữ ký hoặc mã băm mã độc đã biết
VIRUSTOTAL_FLOOR = 85     # điểm tối thiểu khi nhiều engine VirusTotal cùng phát hiện

SEVERITY_WEIGHTS = {'Critical': 40, 'High': 25, 'Medium': 10, 'Low': 3}
SEVERITY_CAPS = {'Medium': 30, 'Low': 10}

# (mã luật, regex, mô tả, mức độ)
STATIC_RULES = [
    # --- Critical: gần như không có trong file hợp lệ ---
    ('remote_injection', r'CreateRemoteThread|NtCreateThreadEx|QueueUserAPC',
     'API tạo luồng trong tiến trình khác (process injection)', 'Critical'),
    ('decode_and_eval', r'(?:eval|exec)\s*\(\s*(?:atob|unescape|base64_decode|gzinflate|str_rot13|base64\.b64decode)\s*\(',
     'Giải mã rồi thực thi ngay chuỗi bị che giấu', 'Critical'),
    ('delete_backups', r'vssadmin(?:\.exe)?\s+delete\s+shadows|wbadmin\s+delete\s+catalog',
     'Xóa bản sao lưu hệ thống (hành vi ransomware)', 'Critical'),
    ('wipe_disk', r'del\s+(?:/[fsq]\s+){2,3}[a-z]:\\|rm\s+-rf\s+/(?:\s|\*|$)|format\s+[a-z]:\s*/',
     'Xóa toàn bộ ổ đĩa', 'Critical'),

    # --- High: rất đáng ngờ, nhưng một mình chưa đủ kết luận ---
    ('download_and_run', r'(?:curl|wget)\b[^\r\n|]{0,200}\|\s*(?:ba)?sh\b|DownloadString\s*\(|DownloadFile\s*\(',
     'Tải mã từ mạng về để chạy', 'High'),
    ('encoded_powershell', r'powershell(?:\.exe)?\b[^\r\n]{0,100}\s-(?:e|enc|encodedcommand)\s',
     'PowerShell chạy lệnh bị mã hóa', 'High'),
    ('keyboard_hook', r'WH_KEYBOARD_LL|GetAsyncKeyState|SetWindowsHookEx',
     'API theo dõi bàn phím', 'High'),
    ('process_memory_write', r'WriteProcessMemory|VirtualAllocEx',
     'API ghi vào bộ nhớ tiến trình khác', 'High'),
    ('autorun_registry', r'Software\\+Microsoft\\+Windows\\+CurrentVersion\\+Run',
     'Khóa registry tự khởi động cùng Windows', 'High'),
    ('reverse_shell', r'reverse shell|\bnc(?:at)?\b[^\r\n]{0,40}\s-e\s|/dev/tcp/\d',
     'Reverse shell', 'High'),
    ('ransom_note', r'your files have been encrypted|all your files (?:are|were) encrypted',
     'Thông điệp đòi tiền chuộc', 'High'),

    # --- Medium: cần xem xét, cũng gặp trong phần mềm hợp lệ ---
    ('dynamic_eval', r'\beval\s*\(', 'Thực thi chuỗi bằng eval()', 'Medium'),
    ('shell_exec', r'\bshell_exec\s*\(|\bpassthru\s*\(', 'Thực thi lệnh shell từ PHP', 'Medium'),
    ('scheduled_task', r'schtasks(?:\.exe)?\s+/create', 'Tạo tác vụ tự chạy', 'Medium'),
    ('registry_write', r'\breg(?:\.exe)?\s+add\s', 'Ghi registry bằng dòng lệnh', 'Medium'),
    ('wmic_exec', r'wmic\s+process\s+call\s+create', 'Tạo tiến trình qua WMIC', 'Medium'),
    ('world_writable', r'chmod\b[^\r\n]{0,20}\b777\b', 'Mở toàn quyền truy cập file (777)', 'Medium'),
    ('account_change', r'\bnet\s+(?:user\s+\S+\s+\S+\s+/add|localgroup\s+administrators)',
     'Thay đổi tài khoản/quyền quản trị', 'Medium'),
    ('sandbox_evasion', r'IsDebuggerPresent|checkForVM', 'Dò trình gỡ lỗi/máy ảo', 'Medium'),
    ('browser_credentials', r'User Data\\+Default\\+Login Data', 'Truy cập mật khẩu lưu trong trình duyệt', 'Medium'),

    # --- Low: từ khóa, bài viết hợp lệ cũng có thể nhắc tới ---
    ('kw_malware', r'\b(?:keylogger|trojan|ransomware|rootkit|spyware|botnet|backdoor)\b',
     'Nhắc tới tên loại mã độc', 'Low'),
    ('kw_c2', r'C&C|command\s*(?:and|&)\s*control|\bC2\b', 'Nhắc tới máy chủ điều khiển', 'Low'),
    ('kw_theft', r'stolen[ _]data|exfiltrat|keystrokes', 'Nhắc tới đánh cắp dữ liệu', 'Low'),
    ('system_command', r'\bos\.system\s*\(|\bsubprocess\.|\bsystem\s*\(', 'Gọi lệnh hệ thống', 'Low'),
    ('hardcoded_secret', r'\b(?:password|secret|api[_-]?key)\s*=\s*["\'][^"\']{4,}',
     'Thông tin bí mật viết thẳng trong file', 'Low'),
]

# Khả năng kết nối mạng: chỉ để hiển thị, không cộng điểm
NETWORK_PATTERNS = [
    r'https?://', r'ftp://', r'\bsocket\.', r'\burllib\.', r'\brequests\.', r'\bfetch\s*\(',
    r'XMLHttpRequest', r'\bWebSocket\b', r'\bnetcat\b', r'\btelnet\b', r'\bwget\b', r'\bcurl\b',
]

_RULES = [(rid, re.compile(p, re.IGNORECASE), desc, sev) for rid, p, desc, sev in STATIC_RULES]
_NETWORK = [re.compile(p, re.IGNORECASE) for p in NETWORK_PATTERNS]

MALWARE_FAMILIES = ('trojan', 'ransomware', 'keylogger', 'spyware', 'rootkit', 'backdoor', 'worm',
                    'cryptominer', 'botnet', 'banking_malware', 'data_exfiltration', 'dropper')


def scan_static(content: str) -> List[Dict]:
    """Trả về mỗi luật khớp một lần, kèm dòng đầu tiên và số lần xuất hiện."""
    threats = []
    for rule_id, regex, description, severity in _RULES:
        matches = regex.finditer(content)
        first = next(matches, None)
        if first is None:
            continue
        threats.append({
            'type': 'Suspicious Code Pattern',
            'rule': rule_id,
            'pattern': first.group()[:200],
            'description': description,
            'severity': severity,
            'line': content.count('\n', 0, first.start()) + 1,
            'occurrences': 1 + sum(1 for _ in matches),
        })
    threats.extend(_scan_behavior_report(content))
    return threats


def _scan_behavior_report(content: str) -> List[Dict]:
    """
    Nhận dạng báo cáo hành vi dạng JSON (có "family" và "behavior_summary").
    Kết luận dựa trên những gì chính báo cáo đó khai báo.
    """
    if not content.lstrip('\ufeff \t\r\n').startswith('{'):
        return []
    try:
        report = json.loads(content.lstrip('\ufeff'))
    except (ValueError, RecursionError):
        return []
    if not isinstance(report, dict):
        return []
    family, behaviors = report.get('family'), report.get('behavior_summary')
    if not isinstance(family, str) or not isinstance(behaviors, list) or not behaviors:
        return []
    if not any(name in family.lower() for name in MALWARE_FAMILIES):
        return []

    def threat(rule, description, severity):
        return {'type': 'Behavior Report', 'rule': rule, 'pattern': family[:200],
                'description': description, 'severity': severity}

    threats = [
        threat('report_family', f'Báo cáo hành vi xác định họ mã độc: {family[:60]}', 'Critical'),
        threat('report_behaviors', f'Báo cáo ghi nhận {len(behaviors)} hành vi độc hại', 'High'),
    ]
    if report.get('keywords_detected'):
        threats.append(threat('report_keywords', 'Báo cáo có từ khóa đặc trưng của mã độc', 'Medium'))
    return threats


def count_network_indicators(content: str) -> int:
    return sum(1 for regex in _NETWORK if regex.search(content))


def virustotal_is_malicious(vt_result: Dict) -> bool:
    """Kết quả demo là dữ liệu giả lập nên không bao giờ được tính."""
    if not vt_result or vt_result.get('demo_mode') or not vt_result.get('malicious'):
        return False
    return vt_result.get('stats', {}).get('malicious', 0) >= 3 and vt_result.get('detection_rate', 0) > 30


def calculate_score(threats: List[Dict], virustotal: Dict = None) -> int:
    """Cộng điểm các nhóm dấu hiệu khác nhau, có trần cho nhóm Low và Medium."""
    unique = {}
    for threat in threats:
        kind = threat.get('type')
        if kind == 'VirusTotal Detection':
            continue
        key, severity = threat.get('group') or threat.get('rule') or kind, threat.get('severity', 'Low')
        if SEVERITY_WEIGHTS.get(severity, 0) >= SEVERITY_WEIGHTS.get(unique.get(key), 0):
            unique[key] = severity

    totals = {}
    for severity in unique.values():
        totals[severity] = totals.get(severity, 0) + SEVERITY_WEIGHTS.get(severity, 0)
    score = sum(min(total, SEVERITY_CAPS.get(severity, 100)) for severity, total in totals.items())

    if 'known_malware' in unique:
        score = max(score, KNOWN_MALWARE_FLOOR)
    if virustotal_is_malicious(virustotal):
        score = max(score, VIRUSTOTAL_FLOOR)
    return min(score, 100)
