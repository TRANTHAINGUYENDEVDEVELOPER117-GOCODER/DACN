"""Chạy trước mọi file test: chuyển sang thư mục tạm TRƯỚC khi nạp mã, để không bao giờ mở database thật."""
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(tempfile.mkdtemp(prefix='banksecure_test_'))
