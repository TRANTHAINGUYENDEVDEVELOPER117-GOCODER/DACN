#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test script de cach ly file ma doc tai vi tri goc
Nen file thanh 7z/ZIP voi mat khau
"""

import os
import sys

# Them duong dan project
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from quarantine_manager import QuarantineManager

def test_quarantine_in_place():
    """Test cach ly file tai vi tri goc"""
    
    # Khoi tao QuarantineManager
    qm = QuarantineManager()
    print(f"Compression tool: {qm.compression_tool}")
    
    # Tao file test trong thu muc uploads
    test_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
    os.makedirs(test_dir, exist_ok=True)
    
    test_file = os.path.join(test_dir, 'test_malware.exe')
    
    # Tao file test neu chua co
    if not os.path.exists(test_file):
        with open(test_file, 'wb') as f:
            f.write(b'FAKE MALWARE CONTENT - TEST FILE\n' * 100)
        print(f"Created test file: {test_file}")
    
    print(f"\nFile goc: {test_file}")
    print(f"   Size: {os.path.getsize(test_file)} bytes")
    
    # Cach ly file - NEN TAI VI TRI GOC
    result = qm.quarantine_file(
        file_path=test_file,
        threat_level=100,
        threat_details={'test': True, 'type': 'worm'},
        user_id=1,
        username='admin',
        reason='Test quarantine - Worm detected',
        compress_in_place=True  # NEN TAI CHO!
    )
    
    print("\nKET QUA CACH LY:")
    print("=" * 50)
    
    if result['success']:
        print(f"Thanh cong!")
        print(f"   ID: {result['quarantine_id']}")
        print(f"   File nen: {result['quarantine_path']}")
        print(f"   Phuong thuc: {result['compression_method']}")
        print(f"   Co mat khau: {result['password_protected']}")
        print(f"   File goc da xoa: {result['original_deleted']}")
        print(f"   Nen tai cho: {result['compressed_in_place']}")
        
        # Kiem tra file nen da tao chua
        if os.path.exists(result['quarantine_path']):
            print(f"\nFile nen da tao tai: {result['quarantine_path']}")
            print(f"   Size: {os.path.getsize(result['quarantine_path'])} bytes")
        
        # Kiem tra file goc da xoa chua
        if not os.path.exists(test_file):
            print(f"File goc da bi xoa!")
        else:
            print(f"File goc van con (co the do quyen truy cap)")
    else:
        print(f"That bai: {result.get('error')}")

if __name__ == "__main__":
    test_quarantine_in_place()

