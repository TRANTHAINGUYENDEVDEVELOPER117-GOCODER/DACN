"""Bộ luật regex có sẵn trong threat_scoring.py."""
import threat_scoring

from .base import Engine, evidence

# Trên file nhị phân các luật này khớp tên hàm Windows bình thường hoặc byte ngẫu nhiên.
# Phần đó do engine PE và YARA xét theo tổ hợp, không theo từng tên.
TEXT_ONLY = {'sandbox_evasion', 'kw_malware', 'kw_c2', 'kw_theft', 'system_command', 'hardcoded_secret',
             'dynamic_eval', 'remote_injection', 'process_memory_write', 'keyboard_hook', 'autorun_registry'}
ATTACK = {
    'remote_injection': 'T1055', 'process_memory_write': 'T1055', 'decode_and_eval': 'T1140',
    'delete_backups': 'T1490', 'wipe_disk': 'T1485', 'download_and_run': 'T1105', 'encoded_powershell': 'T1059.001',
    'keyboard_hook': 'T1056.001', 'autorun_registry': 'T1547.001', 'reverse_shell': 'T1059', 'ransom_note': 'T1486',
    'scheduled_task': 'T1053.005', 'registry_write': 'T1112', 'wmic_exec': 'T1047', 'account_change': 'T1136.001',
    'browser_credentials': 'T1555.003',
}


class TextRules(Engine):
    name, label = 'text_rules', 'Luật văn bản'

    def info(self):
        return {'state': 'ready', 'version': 'bản 2', 'data_version': f'{len(threat_scoring.STATIC_RULES)} luật',
                'note': 'Luật riêng của BankSecure'}

    def analyze(self, sample):
        found = threat_scoring.scan_static(sample.text)
        if not sample.is_text:
            found = [t for t in found if t['rule'] not in TEXT_ONLY]
        return {'evidence': [
            evidence(t['rule'], t['rule'], t['description'], t['severity'], t['pattern'],
                     t.get('line') if sample.is_text else None, t.get('occurrences', 1), ATTACK.get(t['rule']))
            for t in found]}
