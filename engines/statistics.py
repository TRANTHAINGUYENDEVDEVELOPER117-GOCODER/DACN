"""Thống kê byte. Chỉ mô tả, không cộng điểm: file nén và ảnh bình thường cũng có entropy cao."""
import numpy as np
import scipy
from scipy.special import chdtrc

from .base import Engine


def byte_counts(data):
    return np.bincount(np.frombuffer(data, np.uint8), minlength=256)


def entropy(data):
    """Entropy Shannon, từ 0 đến 8 bit mỗi byte."""
    if not data:
        return 0.0
    counts = byte_counts(data)
    p = counts[counts > 0] / len(data)
    return abs(float((p * np.log2(p)).sum()))


class ByteStatistics(Engine):
    name, label = 'statistics', 'Thống kê byte'

    def info(self):
        return {'state': 'ready', 'version': f'NumPy {np.__version__}, SciPy {scipy.__version__}',
                'data_version': None, 'note': 'Chỉ mô tả, không tính điểm'}

    def analyze(self, sample):
        n = len(sample.data)
        facts = {'entropy': round(entropy(sample.data), 3)}
        summary = f"Entropy {facts['entropy']:.2f}/8"
        if n >= 1280:  # mỗi giá trị byte cần kỳ vọng ít nhất 5 thì kiểm định mới có nghĩa
            expected = n / 256
            chi2 = float(((byte_counts(sample.data) - expected) ** 2 / expected).sum())
            facts.update(chi2=round(chi2, 1), chi2_per_byte=round(chi2 / n, 4), p_uniform=float(chdtrc(255, chi2)))
            if facts['p_uniform'] > 0.01:
                summary += ', giống dữ liệu ngẫu nhiên hoặc đã mã hóa'
        return {'evidence': [], 'facts': facts, 'summary': f'{summary}. Không tính điểm'}
