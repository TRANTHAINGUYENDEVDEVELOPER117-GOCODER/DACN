"""Đọc cấu trúc file EXE/DLL bằng pefile. Hàm import được xét theo nhóm, không theo từng tên riêng lẻ."""
from datetime import datetime, timezone

import pefile

from .base import Engine, Unavailable, evidence
from .statistics import entropy

WRITE, EXECUTE = 0x80000000, 0x20000000
MACHINES = {0x14c: 'x86', 0x8664: 'x64', 0xaa64: 'ARM64', 0x1c4: 'ARM'}
IMPORT = pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_IMPORT']
SECURITY = pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_SECURITY']
HIGH_ENTROPY = 7.2
REMOTE_START = {'CreateRemoteThread', 'CreateRemoteThreadEx', 'NtCreateThreadEx', 'RtlCreateUserThread',
                'QueueUserAPC', 'SetThreadContext', 'NtQueueApcThread'}
DOWNLOAD = {'URLDownloadToFile', 'URLDownloadToCacheFile'}
LAUNCH = {'ShellExecute', 'ShellExecuteEx', 'WinExec', 'CreateProcess'}


def _base_name(function):
    """LoadLibraryA và LoadLibraryW là cùng một hàm."""
    return function[:-1] if function[-1:] in ('A', 'W') and function[-2:-1].islower() else function


class PeStructure(Engine):
    name, label = 'pe', 'Cấu trúc PE'

    def supports(self, sample):
        return sample.data[:2] == b'MZ'

    def info(self):
        return {'state': 'ready', 'version': f'pefile {pefile.__version__}', 'data_version': None, 'note': 'File EXE và DLL'}

    def analyze(self, sample):
        try:
            pe = pefile.PE(data=sample.data, fast_load=True)
            try:
                pe.parse_data_directories(directories=[IMPORT])
                return self._inspect(pe, sample)
            finally:
                pe.close()
        except pefile.PEFormatError:
            raise Unavailable('File có đầu MZ nhưng cấu trúc PE hỏng hoặc bị cắt') from None

    def _inspect(self, pe, sample):
        sections = [{
            'name': s.Name.rstrip(b'\0').decode('ascii', 'replace'), 'size': len(s.get_data()),
            'entropy': round(entropy(s.get_data()), 2),
            'write': bool(s.Characteristics & WRITE), 'execute': bool(s.Characteristics & EXECUTE),
        } for s in pe.sections[:96]]  # 96 là giới hạn của Windows, chặn file khai báo section khổng lồ
        functions = {_base_name(i.name.decode('ascii', 'replace'))
                     for d in getattr(pe, 'DIRECTORY_ENTRY_IMPORT', []) for i in d.imports if i.name}
        directories = pe.OPTIONAL_HEADER.DATA_DIRECTORY
        signature_size = directories[SECURITY].Size if len(directories) > SECURITY else 0
        overlay = pe.get_overlay_data_start_offset()
        overlay_size = len(sample.data) - overlay if overlay else 0
        overlay_size = max(0, overlay_size - signature_size)  # chữ ký số cũng nằm ở cuối file

        machine = MACHINES.get(pe.FILE_HEADER.Machine, hex(pe.FILE_HEADER.Machine))
        kind = 'DLL' if pe.is_dll() else 'EXE'
        return {
            'evidence': self._judge(sections, functions),
            'facts': {
                'machine': machine, 'kind': kind, 'imphash': pe.get_imphash() or None,
                'compiled': datetime.fromtimestamp(pe.FILE_HEADER.TimeDateStamp, timezone.utc).isoformat(),
                'sections': sections, 'imports': len(functions), 'overlay_size': overlay_size,
                'has_signature': bool(signature_size),
            },
            'summary': f'{kind} {machine}, {len(sections)} section, {len(functions)} hàm import, '
                       + ('có chữ ký số (chưa xác minh)' if signature_size else 'không có chữ ký số trong file'),
        }

    @staticmethod
    def _judge(sections, functions):
        found = []
        rwx = [s['name'] for s in sections if s['write'] and s['execute']]
        if rwx:
            found.append(evidence('pe_rwx_section', 'packed', 'Vùng nhớ vừa ghi vừa chạy được', 'Medium', ', '.join(rwx),
                                  attack='T1027.002', limitation='Một số trình đóng gói hợp lệ cũng tạo vùng này.'))
        packed = [s['name'] for s in sections if s['execute'] and s['size'] >= 4096 and s['entropy'] >= HIGH_ENTROPY]
        if packed and len(functions) <= 15 and {'LoadLibrary', 'GetProcAddress'} <= functions:
            found.append(evidence('pe_packed', 'packed', 'Mã bị nén hoặc mã hóa và giấu bảng hàm', 'Medium', ', '.join(packed),
                                  attack='T1027.002', limitation='Phần mềm nén bằng UPX cũng có đặc điểm này.'))
        starts = functions & REMOTE_START
        if {'VirtualAllocEx', 'WriteProcessMemory'} <= functions and starts:
            found.append(evidence('pe_injection_imports', 'remote_injection', 'Đủ bộ hàm chèn mã vào tiến trình khác', 'High',
                                  ', '.join(['VirtualAllocEx', 'WriteProcessMemory', *sorted(starts)]),
                                  attack='T1055', limitation='Trình gỡ lỗi và phần mềm bảo mật cũng dùng.'))
        if functions & DOWNLOAD and functions & LAUNCH:
            found.append(evidence('pe_download_run', 'download_and_run', 'Có hàm tải file từ mạng và hàm chạy file', 'Medium',
                                  ', '.join(sorted(functions & (DOWNLOAD | LAUNCH))),
                                  attack='T1105', limitation='Trình cài đặt và cập nhật cũng dùng.'))
        return found
