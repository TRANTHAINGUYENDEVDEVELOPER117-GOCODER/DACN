import bisect
import hashlib
import re
import logging
from typing import Dict, List, Set
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

MAX_PER_TYPE = 1000  # mỗi loại chỉ dấu giữ tối đa chừng này

# Đuôi file thường bị nhận nhầm thành tên miền, ví dụ kernel32.dll hay server.js
FILE_SUFFIXES = {
    'exe', 'dll', 'sys', 'pdb', 'mui', 'ocx', 'drv', 'cpl', 'txt', 'log', 'ini', 'cfg', 'conf', 'json', 'xml', 'yml',
    'yaml', 'js', 'ts', 'css', 'html', 'htm', 'php', 'py', 'pyc', 'cpp', 'cs', 'java', 'class', 'jar', 'bat', 'cmd',
    'ps', 'vbs', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'svg', 'ico', 'bmp',
    'dat', 'bin', 'tmp', 'bak', 'manifest', 'config', 'resources', 'rar', 'tar', 'gz', 'db', 'sqlite', 'csv',
}


BASE58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'


def is_bitcoin_address(text):
    """Địa chỉ Bitcoin có 4 byte kiểm lỗi ở cuối, nhờ đó loại được chuỗi chữ số trùng dạng ngẫu nhiên."""
    number = 0
    for char in text:
        if char not in BASE58:
            return False
        number = number * 58 + BASE58.index(char)
    if number >= 1 << 200:
        return False
    raw = number.to_bytes(25, 'big')
    return hashlib.sha256(hashlib.sha256(raw[:21]).digest()).digest()[:4] == raw[21:]


def line_finder(content):
    """Hàm đổi vị trí thành số dòng. Ghi trước vị trí xuống dòng để không phải đếm lại từ đầu file."""
    breaks = [m.start() for m in re.finditer('\n', content)]
    return lambda position: bisect.bisect_left(breaks, position) + 1

class IOCExtractor:
    """
    Trích xuất Indicators of Compromise (IOCs) từ file
    - IP addresses
    - Domain names
    - URLs
    - Email addresses
    - File hashes (MD5, SHA1, SHA256)
    - Crypto wallet addresses
    - Registry keys
    - File paths
    """
    
    def __init__(self):
        # Patterns cho các loại IOCs
        self.patterns = {
            'ipv4': r'\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b',
            'domain': r'\b(?:[a-zA-Z0-9](?:[a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?\.){1,8}[a-zA-Z]{2,24}\b',
            'email': r'\b[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9.-]{1,190}\.[A-Za-z]{2,24}\b',
            'url': r'https?://[^\s<>"\'{}|\\^`\[\]]{1,2000}',
            'md5': r'\b[a-fA-F0-9]{32}\b',
            'sha1': r'\b[a-fA-F0-9]{40}\b',
            'sha256': r'\b[a-fA-F0-9]{64}\b',
            'btc_wallet': r'\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b',
            'eth_wallet': r'\b0x[a-fA-F0-9]{40}\b',
            'registry_key': r'\bHKEY_[A-Z_]{1,30}\\[^\s]{1,500}',
            'file_path_win': r'[A-Za-z]:\\(?:[^\\\/:*?"<>|\r\n]+\\)*[^\\\/:*?"<>|\r\n]*',
            'cveid': r'\bCVE-\d{4}-\d{4,7}\b'
        }
        
        self.suspicious_tlds = {
            '.tk', '.ml', '.ga', '.cf', '.gq', '.xyz', '.top', '.work'
        }
    
    def extract_all(self, content: str) -> Dict[str, List]:
        """
        Trích xuất tất cả các loại IOCs từ content
        
        Args:
            content: Nội dung file (text)
            
        Returns:
            Dict chứa các loại IOCs tìm được
        """
        iocs = {
            'ipv4': [],
            'domains': [],
            'urls': [],
            'emails': [],
            'file_hashes': {
                'md5': [],
                'sha1': [],
                'sha256': []
            },
            'crypto_wallets': {
                'bitcoin': [],
                'ethereum': []
            },
            'registry_keys': [],
            'file_paths': [],
            'cve_ids': [],
            'suspicious_indicators': []
        }
        
        # Extract IPs
        iocs['ipv4'] = self._extract_ips(content)
        
        # Extract domains
        iocs['domains'] = self._extract_domains(content)
        
        # Extract URLs
        iocs['urls'] = self._extract_urls(content)
        
        # Extract emails
        iocs['emails'] = self._extract_emails(content)
        
        # Extract file hashes
        iocs['file_hashes']['md5'] = self._extract_pattern(content, 'md5')
        iocs['file_hashes']['sha1'] = self._extract_pattern(content, 'sha1')
        iocs['file_hashes']['sha256'] = self._extract_pattern(content, 'sha256')
        
        # Extract crypto wallets
        iocs['crypto_wallets']['bitcoin'] = [
            w for w in self._extract_pattern(content, 'btc_wallet') if is_bitcoin_address(w)]
        iocs['crypto_wallets']['ethereum'] = self._extract_pattern(content, 'eth_wallet')
        
        # Extract registry keys
        iocs['registry_keys'] = self._extract_pattern(content, 'registry_key')
        
        # Extract file paths
        iocs['file_paths'] = self._extract_pattern(content, 'file_path_win')
        
        # Extract CVE IDs
        iocs['cve_ids'] = self._extract_pattern(content, 'cveid')
        
        # Analyze suspicious indicators
        iocs['suspicious_indicators'] = self._analyze_suspicious(iocs)
        
        # Add statistics
        iocs['statistics'] = self._calculate_statistics(iocs)
        
        return iocs
    
    def _extract_pattern(self, content: str, pattern_name: str) -> List[str]:
        """Extract matches cho một pattern cụ thể"""
        try:
            pattern = self.patterns.get(pattern_name)
            if not pattern:
                return []
            
            matches = re.findall(pattern, content, re.IGNORECASE | re.MULTILINE)
            # Remove duplicates và giữ thứ tự
            return list(dict.fromkeys(matches))[:MAX_PER_TYPE]
        except Exception as e:
            logger.error(f"Error extracting {pattern_name}: {str(e)}")
            return []
    
    def _extract_ips(self, content: str) -> List[Dict]:
        """Extract IP addresses với thông tin bổ sung"""
        ips = []
        matches = re.finditer(self.patterns['ipv4'], content)
        line_of, seen = line_finder(content), set()
        
        for match in matches:
            ip = match.group()
            if ip in seen or len(ips) >= MAX_PER_TYPE:
                continue
            seen.add(ip)
            
            # Filter out common false positives
            if self._is_valid_ip(ip):
                ip_info = {
                    'ip': ip,
                    'line': line_of(match.start()),
                    'is_private': self._is_private_ip(ip),
                    'is_suspicious': False  # chỉ kết luận khi có nguồn, xem engines/iocs.py
                }
                ips.append(ip_info)
        
        return ips
    
    def _extract_domains(self, content: str) -> List[Dict]:
        """Extract domain names với filtering"""
        domains = []
        matches = re.finditer(self.patterns['domain'], content)
        line_of, seen = line_finder(content), set()
        
        for match in matches:
            domain = match.group().lower()
            if domain in seen or len(domains) >= MAX_PER_TYPE:
                continue
            seen.add(domain)
            
            # Filter out common false positives
            if self._is_valid_domain(domain):
                domain_info = {
                    'domain': domain,
                    'line': line_of(match.start()),
                    'tld': self._get_tld(domain),
                    'is_suspicious': self._is_suspicious_domain(domain)
                }
                domains.append(domain_info)
        
        return domains
    
    def _extract_urls(self, content: str) -> List[Dict]:
        """Extract URLs với phân tích"""
        urls = []
        matches = re.finditer(self.patterns['url'], content)
        line_of, seen = line_finder(content), set()
        
        for match in matches:
            url = match.group()
            if url in seen or len(urls) >= MAX_PER_TYPE:
                continue
            seen.add(url)
            try:
                parsed = urlparse(url)
            except ValueError:  # ví dụ http://[ trong dữ liệu hỏng
                continue
            
            url_info = {
                'url': url,
                'line': line_of(match.start()),
                'scheme': parsed.scheme,
                'domain': parsed.netloc,
                'path': parsed.path,
                'is_suspicious': self._is_suspicious_url(url)
            }
            urls.append(url_info)
        
        return urls
    
    def _extract_emails(self, content: str) -> List[str]:
        """Extract email addresses"""
        emails = self._extract_pattern(content, 'email')
        # Filter out common false positives
        return [email.lower() for email in emails if not email.endswith('.com.com')]
    
    def _is_valid_ip(self, ip: str) -> bool:
        """Kiểm tra IP có hợp lệ không"""
        # Filter out common false positives
        false_positives = ['0.0.0.0', '255.255.255.255', '127.0.0.1']
        if ip in false_positives:
            return False
        
        # Check if looks like version number
        parts = ip.split('.')
        if all(int(p) < 10 for p in parts):
            return False
        
        return True
    
    def _is_private_ip(self, ip: str) -> bool:
        """Kiểm tra IP có phải private không"""
        parts = [int(p) for p in ip.split('.')]
        
        # Private ranges
        if parts[0] == 10:
            return True
        if parts[0] == 172 and 16 <= parts[1] <= 31:
            return True
        if parts[0] == 192 and parts[1] == 168:
            return True
        if parts[0] == 127:
            return True
        
        return False
    
    def _is_valid_domain(self, domain: str) -> bool:
        """Kiểm tra domain có hợp lệ không"""
        # Filter common false positives
        false_positives = [
            'example.com', 'localhost.localdomain', 'test.com',
            'microsoft.com', 'google.com', 'apple.com'  # Common legitimate domains
        ]
        
        if domain in false_positives:
            return False
        
        if domain.rsplit('.', 1)[-1] in FILE_SUFFIXES:
            return False
        
        # Filter too short domains
        if len(domain) < 4:
            return False
        
        # Filter domains without proper structure
        if domain.count('.') < 1:
            return False
        
        return True
    
    def _get_tld(self, domain: str) -> str:
        """Lấy TLD của domain"""
        parts = domain.split('.')
        return '.' + parts[-1] if len(parts) > 1 else ''
    
    def _is_suspicious_domain(self, domain: str) -> bool:
        """Kiểm tra domain có đáng ngờ không"""
        # Check suspicious TLDs
        for tld in self.suspicious_tlds:
            if domain.endswith(tld):
                return True
        
        # Check known malicious patterns
        suspicious_keywords = [
            'banking-secure', 'data-exfil', 'c2-server', 'malware',
            'phishing', 'fake-bank', 'trojan', 'keylog'
        ]
        
        for keyword in suspicious_keywords:
            if keyword in domain.lower():
                return True
        
        return False
    
    def _is_suspicious_url(self, url: str) -> bool:
        """Kiểm tra URL có đáng ngờ không"""
        url_lower = url.lower()
        
        # Check for suspicious patterns
        suspicious_patterns = [
            'download', 'payload', 'exploit', 'shell',
            'backdoor', 'c2', 'cnc', 'bot'
        ]
        
        for pattern in suspicious_patterns:
            if pattern in url_lower:
                return True
        
        # Check domain
        parsed = urlparse(url)
        if self._is_suspicious_domain(parsed.netloc):
            return True
        
        return False
    
    def _analyze_suspicious(self, iocs: Dict) -> List[Dict]:
        """Phân tích các indicators đáng ngờ"""
        suspicious = []
        
        # Check suspicious domains
        for domain_info in iocs['domains']:
            if domain_info['is_suspicious']:
                suspicious.append({
                    'type': 'Suspicious Domain',
                    'value': domain_info['domain'],
                    'reason': f"Suspicious TLD or pattern: {domain_info['tld']}",
                    'severity': 'High'
                })
        
        # Check suspicious URLs
        for url_info in iocs['urls']:
            if url_info['is_suspicious']:
                suspicious.append({
                    'type': 'Suspicious URL',
                    'value': url_info['url'],
                    'reason': 'Contains suspicious keywords or domain',
                    'severity': 'Medium'
                })
        
        # Check crypto wallets (always suspicious in malware context)
        if iocs['crypto_wallets']['bitcoin']:
            for wallet in iocs['crypto_wallets']['bitcoin']:
                suspicious.append({
                    'type': 'Cryptocurrency Wallet',
                    'value': wallet,
                    'reason': 'Bitcoin wallet address found - potential ransomware',
                    'severity': 'High'
                })
        
        if iocs['crypto_wallets']['ethereum']:
            for wallet in iocs['crypto_wallets']['ethereum']:
                suspicious.append({
                    'type': 'Cryptocurrency Wallet',
                    'value': wallet,
                    'reason': 'Ethereum wallet address found - potential ransomware',
                    'severity': 'High'
                })
        
        # Check registry keys (Windows persistence)
        suspicious_reg_keys = [
            'Run', 'RunOnce', 'RunServices', 'RunServicesOnce',
            'Winlogon', 'Userinit', 'Shell'
        ]
        
        for reg_key in iocs['registry_keys']:
            for sus_key in suspicious_reg_keys:
                if sus_key.lower() in reg_key.lower():
                    suspicious.append({
                        'type': 'Registry Persistence',
                        'value': reg_key,
                        'reason': 'Registry key used for persistence',
                        'severity': 'Medium'
                    })
                    break
        
        return suspicious
    
    def _calculate_statistics(self, iocs: Dict) -> Dict:
        """Tính toán thống kê IOCs"""
        return {
            'total_ips': len(iocs['ipv4']),
            'suspicious_ips': sum(1 for ip in iocs['ipv4'] if ip['is_suspicious']),
            'total_domains': len(iocs['domains']),
            'suspicious_domains': sum(1 for d in iocs['domains'] if d['is_suspicious']),
            'total_urls': len(iocs['urls']),
            'suspicious_urls': sum(1 for u in iocs['urls'] if u['is_suspicious']),
            'total_emails': len(iocs['emails']),
            'total_hashes': (
                len(iocs['file_hashes']['md5']) +
                len(iocs['file_hashes']['sha1']) +
                len(iocs['file_hashes']['sha256'])
            ),
            'total_crypto_wallets': (
                len(iocs['crypto_wallets']['bitcoin']) +
                len(iocs['crypto_wallets']['ethereum'])
            ),
            'total_registry_keys': len(iocs['registry_keys']),
            'total_file_paths': len(iocs['file_paths']),
            'total_cves': len(iocs['cve_ids']),
            'total_suspicious': len(iocs['suspicious_indicators'])
        }
    
    def get_summary(self, iocs: Dict) -> str:
        """Tạo summary text của IOCs"""
        stats = iocs.get('statistics', {})
        
        summary_parts = []
        
        if stats.get('total_ips', 0) > 0:
            summary_parts.append(f"{stats['total_ips']} IP addresses ({stats.get('suspicious_ips', 0)} suspicious)")
        
        if stats.get('total_domains', 0) > 0:
            summary_parts.append(f"{stats['total_domains']} domains ({stats.get('suspicious_domains', 0)} suspicious)")
        
        if stats.get('total_urls', 0) > 0:
            summary_parts.append(f"{stats['total_urls']} URLs")
        
        if stats.get('total_crypto_wallets', 0) > 0:
            summary_parts.append(f"{stats['total_crypto_wallets']} crypto wallets (CRITICAL)")
        
        if stats.get('total_registry_keys', 0) > 0:
            summary_parts.append(f"{stats['total_registry_keys']} registry keys")
        
        if not summary_parts:
            return "No significant IOCs found"
        
        return "Found: " + ", ".join(summary_parts)

