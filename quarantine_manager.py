import os
import shutil
import tempfile
import logging
import json
import hashlib
import base64
import subprocess
import secrets
import string
from datetime import datetime
from typing import Dict, List, Optional
import re

import dbapi

# Thử import py7zr (7-Zip library)
try:
    import py7zr
    HAS_PY7ZR = True
except ImportError:
    HAS_PY7ZR = False

# Thử import pyzipper (ZIP với mật khẩu AES)
try:
    import pyzipper
    HAS_PYZIPPER = True
except ImportError:
    HAS_PYZIPPER = False

logger = logging.getLogger(__name__)

class QuarantineManager:
    """
    Quản lý cách ly mã độc
    - Tự động cách ly file nguy hiểm
    - NÉN FILE THÀNH 7Z/ZIP VỚI MẬT KHẨU MẠNH
    - Quản lý danh sách quarantine
    - Restore hoặc xóa file
    """
    
    # Đường dẫn mặc định của các chương trình nén
    SEVEN_ZIP_PATHS = [
        r"C:\Program Files\7-Zip\7z.exe",
        r"C:\Program Files (x86)\7-Zip\7z.exe",
        r"7z",  # Nếu có trong PATH
    ]
    
    WINRAR_PATHS = [
        r"C:\Program Files\WinRAR\WinRAR.exe",
        r"C:\Program Files (x86)\WinRAR\WinRAR.exe",
        r"C:\Program Files\WinRAR\Rar.exe",
        r"C:\Program Files (x86)\WinRAR\Rar.exe",
    ]
    
    def __init__(self, quarantine_dir: str = "quarantine", db_file: str = "banksecure.db",
                 restore_dir: str = "uploads"):
        self.quarantine_dir = os.path.abspath(quarantine_dir)
        self.restore_dir = os.path.abspath(restore_dir)  # Nơi duy nhất được ghi file khôi phục
        self.db_file = db_file
        
        # Tạo thư mục quarantine nếu chưa tồn tại
        if not os.path.exists(quarantine_dir):
            os.makedirs(quarantine_dir)
            logger.info(f"Created quarantine directory: {quarantine_dir}")
        
        # Tìm chương trình nén có sẵn
        self.compression_tool = self._find_compression_tool()
        logger.info(f"Compression tool: {self.compression_tool}")
        
        # Khởi tạo database table
        self._init_quarantine_table()
    
    def _find_compression_tool(self) -> str:
        """Tìm công cụ nén có sẵn trên hệ thống"""
        # Ưu tiên 1: py7zr (Python library)
        if HAS_PY7ZR:
            return "py7zr"
        
        # Ưu tiên 2: pyzipper (Python ZIP với AES)
        if HAS_PYZIPPER:
            return "pyzipper"
        
        # Ưu tiên 3: 7-Zip
        for path in self.SEVEN_ZIP_PATHS:
            if os.path.exists(path):
                return f"7z:{path}"
            # Kiểm tra nếu 7z có trong PATH
            if path == "7z":
                try:
                    result = subprocess.run(["7z"], capture_output=True, timeout=5)
                    return "7z:7z"
                except:
                    pass
        
        # Ưu tiên 4: WinRAR
        for path in self.WINRAR_PATHS:
            if os.path.exists(path):
                return f"winrar:{path}"
        
        # Fallback: Dùng XOR encryption nếu không có công cụ nén
        return "xor"
    
    def _generate_password(self, length: int = 24) -> str:
        """Tạo mật khẩu ngẫu nhiên mạnh"""
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
        password = ''.join(secrets.choice(alphabet) for _ in range(length))
        return password
    
    def _init_quarantine_table(self):
        """Khởi tạo bảng quarantine trong database"""
        try:
            conn = dbapi.connect(self.db_file)
            cursor = conn.cursor()
            
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS quarantine_files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_path TEXT NOT NULL,
                original_filename TEXT NOT NULL,
                quarantine_filename TEXT NOT NULL,
                file_size INTEGER,
                file_hash_sha256 TEXT,
                threat_level INTEGER,
                threat_details TEXT,
                quarantined_by_user_id INTEGER,
                quarantined_by_username TEXT,
                quarantine_reason TEXT,
                status TEXT DEFAULT 'quarantined',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                restored_at TIMESTAMP,
                deleted_at TIMESTAMP,
                archive_password TEXT,
                compression_method TEXT DEFAULT 'xor',
                FOREIGN KEY (quarantined_by_user_id) REFERENCES users (id)
            )
            ''')
            
            # Thêm cột mới nếu chưa có (cho database cũ)
            existing = dbapi.columns(conn, 'quarantine_files')
            for name, kind in (('archive_password', 'TEXT'), ('compression_method', "TEXT DEFAULT 'xor'")):
                if name not in existing:
                    cursor.execute(f'ALTER TABLE quarantine_files ADD COLUMN {name} {kind}')
            
            # Create index
            cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_quarantine_status 
            ON quarantine_files (status)
            ''')
            
            cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_quarantine_created 
            ON quarantine_files (created_at)
            ''')
            
            conn.commit()
            conn.close()
            
            logger.info("Quarantine table initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing quarantine table: {str(e)}")
    
    def quarantine_file(
        self,
        file_path: str,
        threat_level: int,
        threat_details: Dict,
        user_id: int,
        username: str,
        reason: str = "Malicious file detected",
        delete_original: bool = True,
        compress_in_place: bool = True,
        original_filename: Optional[str] = None
    ) -> Dict:
        """
        Cách ly file nguy hiểm bằng cách NÉN VỚI MẬT KHẨU
        
        Args:
            file_path: Đường dẫn file cần cách ly
            threat_level: Mức độ đe dọa (0-100)
            threat_details: Chi tiết phân tích
            user_id: ID người thực hiện
            username: Tên người thực hiện
            reason: Lý do cách ly
            delete_original: Xóa file gốc sau khi nén (default: True)
            compress_in_place: Nén file tại vị trí gốc (default: True)
            original_filename: Tên file gốc, nếu khác tên trên đĩa
            
        Returns:
            Dict chứa thông tin quarantine
        """
        try:
            # Kiểm tra file tồn tại
            if not os.path.exists(file_path):
                return {
                    'success': False,
                    'error': 'File not found'
                }
            
            # Lấy thông tin file
            original_filename = original_filename or os.path.basename(file_path)
            original_dir = os.path.dirname(file_path)
            file_size = os.path.getsize(file_path)
            
            # Tính hash
            file_hash = self._calculate_sha256(file_path)
            
            # Tạo mật khẩu ngẫu nhiên mạnh
            archive_password = self._generate_password(24)
            
            # Tạo tên file trong quarantine (timestamp + hash)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            # Xác định extension dựa trên công cụ nén
            if self.compression_tool.startswith("7z:") or self.compression_tool == "py7zr":
                ext = ".7z"
            elif self.compression_tool.startswith("winrar:"):
                ext = ".rar"
            elif self.compression_tool == "pyzipper":
                ext = ".zip"
            else:
                ext = ".qtn"
            
            # Tên file nén - dựa trên tên file gốc
            base_name = os.path.splitext(original_filename)[0]
            quarantine_filename = f"QUARANTINE_{base_name[:80]}_{timestamp}_{secrets.token_hex(4)}{ext}"  # Tên duy nhất
            
            # Quyết định vị trí nén: tại chỗ hoặc trong thư mục quarantine
            if compress_in_place and original_dir:
                # NÉN TẠI VỊ TRÍ GỐC CỦA FILE
                quarantine_path = os.path.join(original_dir, quarantine_filename)
            else:
                # Nén vào thư mục quarantine
                quarantine_path = os.path.join(self.quarantine_dir, quarantine_filename)
            
            # Nén file với mật khẩu hoặc fallback XOR
            compression_method = self._compress_with_password(file_path, quarantine_path, archive_password)
            
            if not os.path.exists(quarantine_path):
                raise RuntimeError('Không tạo được file cách ly, file gốc được giữ nguyên')
            
            # File trong thư mục quarantine chỉ lưu tên, để di chuyển dự án không làm mất liên kết
            in_quarantine_dir = os.path.dirname(os.path.abspath(quarantine_path)) == self.quarantine_dir
            stored_path = quarantine_filename if in_quarantine_dir else os.path.abspath(quarantine_path)
            
            # Lưu thông tin vào database
            conn = dbapi.connect(self.db_file)
            cursor = conn.cursor()
            
            cursor.execute('''
            INSERT INTO quarantine_files (
                original_path, original_filename, quarantine_filename,
                file_size, file_hash_sha256, threat_level, threat_details,
                quarantined_by_user_id, quarantined_by_username, quarantine_reason,
                status, archive_password, compression_method
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                file_path, original_filename, stored_path,
                file_size, file_hash, threat_level, json.dumps(threat_details),
                user_id, username, reason,
                'quarantined', archive_password, compression_method
            ))
            
            quarantine_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            # Xóa file gốc sau khi nén thành công
            if delete_original and os.path.exists(quarantine_path):
                try:
                    os.remove(file_path)
                    logger.info(f"✅ Original file deleted: {file_path}")
                except Exception as e:
                    logger.warning(f"Could not delete original file: {e}")
            
            logger.info(f"✅ File quarantined successfully!")
            logger.info(f"   Original: {file_path}")
            logger.info(f"   Archive:  {quarantine_path}")
            logger.info(f"   Method:   {compression_method.upper()}")
            logger.info(f"   Password: (saved in database)")
            
            return {
                'success': True,
                'quarantine_id': quarantine_id,
                'quarantine_filename': quarantine_filename,
                'quarantine_path': quarantine_path,
                'original_filename': original_filename,
                'file_hash': file_hash,
                'compression_method': compression_method,
                'password_protected': True,
                'original_deleted': delete_original,
                'compressed_in_place': compress_in_place,
                'message': f'File đã được nén thành {ext.upper()} với mật khẩu tại: {quarantine_path}'
            }
            
        except Exception as e:
            logger.error(f"Error quarantining file: {str(e)}")
            return {
                'success': False,
                'error': 'Không xử lý được file cách ly'
            }
    
    def _compress_with_password(self, source_path: str, dest_path: str, password: str) -> str:
        """
        Nén file với mật khẩu sử dụng công cụ có sẵn
        
        Returns:
            Phương thức nén đã sử dụng
        """
        original_filename = os.path.basename(source_path)
        
        # Thử py7zr (Python 7-Zip library)
        if self.compression_tool == "py7zr" and HAS_PY7ZR:
            try:
                dest_7z = dest_path.replace('.qtn', '.7z')
                with py7zr.SevenZipFile(dest_7z, 'w', password=password) as archive:
                    archive.write(source_path, original_filename)
                logger.info(f"Compressed with py7zr: {dest_7z}")
                return "7z"
            except Exception as e:
                logger.warning(f"py7zr failed: {e}, trying alternative...")
        
        # Thử pyzipper (ZIP với AES encryption)
        if self.compression_tool == "pyzipper" and HAS_PYZIPPER:
            try:
                dest_zip = dest_path.replace('.qtn', '.zip').replace('.7z', '.zip')
                with pyzipper.AESZipFile(dest_zip, 'w', 
                                          compression=pyzipper.ZIP_LZMA,
                                          encryption=pyzipper.WZ_AES) as zf:
                    zf.setpassword(password.encode())
                    zf.write(source_path, original_filename)
                logger.info(f"Compressed with pyzipper (AES): {dest_zip}")
                return "zip-aes"
            except Exception as e:
                logger.warning(f"pyzipper failed: {e}, trying alternative...")
        
        # Thử 7-Zip command line
        if self.compression_tool.startswith("7z:"):
            try:
                seven_zip_path = self.compression_tool.split(":", 1)[1]
                dest_7z = dest_path.replace('.qtn', '.7z').replace('.rar', '.7z').replace('.zip', '.7z')
                
                # 7z a -p"password" -mhe=on archive.7z file
                # -mhe=on: Mã hóa cả tên file
                cmd = [
                    seven_zip_path,
                    'a',           # Add
                    f'-p{password}',  # Password
                    '-mhe=on',     # Encrypt header (tên file)
                    '-mx=9',       # Maximum compression
                    dest_7z,
                    source_path
                ]
                
                result = subprocess.run(cmd, capture_output=True, timeout=300)
                if result.returncode == 0:
                    logger.info(f"Compressed with 7-Zip: {dest_7z}")
                    return "7z"
                else:
                    logger.warning(f"7-Zip failed: {result.stderr.decode()}")
            except Exception as e:
                logger.warning(f"7-Zip failed: {e}")
        
        # Thử WinRAR command line
        if self.compression_tool.startswith("winrar:"):
            try:
                winrar_path = self.compression_tool.split(":", 1)[1]
                dest_rar = dest_path.replace('.qtn', '.rar').replace('.7z', '.rar').replace('.zip', '.rar')
                
                # WinRAR a -hp"password" archive.rar file
                # -hp: Password protects both files and headers
                cmd = [
                    winrar_path,
                    'a',           # Add
                    f'-hp{password}',  # Password (cả header)
                    '-m5',         # Best compression
                    dest_rar,
                    source_path
                ]
                
                result = subprocess.run(cmd, capture_output=True, timeout=300)
                if result.returncode == 0:
                    logger.info(f"Compressed with WinRAR: {dest_rar}")
                    return "rar"
                else:
                    logger.warning(f"WinRAR failed: {result.stderr.decode()}")
            except Exception as e:
                logger.warning(f"WinRAR failed: {e}")
        
        # Fallback: XOR encryption
        logger.info("Using XOR encryption (no compression tool found)")
        self._encrypt_and_copy(source_path, dest_path)
        return "xor"
    
    def _encrypt_and_copy(self, source_path: str, dest_path: str):
        """
        Mã hóa đơn giản và copy file
        (XOR với key để không thể execute trực tiếp)
        """
        try:
            # Key mã hóa đơn giản (XOR)
            key = b'QUARANTINE_KEY_2024'
            
            with open(source_path, 'rb') as src:
                data = src.read()
            
            # XOR encryption
            encrypted = bytearray()
            for i, byte in enumerate(data):
                encrypted.append(byte ^ key[i % len(key)])
            
            # Thêm header để identify quarantined files
            header = b'QTNFILE_V1_'
            
            with open(dest_path, 'wb') as dst:
                dst.write(header + bytes(encrypted))
            
            logger.info(f"File encrypted and copied to: {dest_path}")
            
        except Exception as e:
            logger.error(f"Error encrypting file: {str(e)}")
            raise
    
    def _decrypt_file(self, quarantine_path: str, output_path: str):
        """Giải mã file từ quarantine"""
        try:
            key = b'QUARANTINE_KEY_2024'
            
            with open(quarantine_path, 'rb') as src:
                data = src.read()
            
            # Remove header
            header_len = len(b'QTNFILE_V1_')
            if data[:header_len] != b'QTNFILE_V1_':
                raise ValueError("Invalid quarantine file format")
            
            encrypted_data = data[header_len:]
            
            # XOR decryption
            decrypted = bytearray()
            for i, byte in enumerate(encrypted_data):
                decrypted.append(byte ^ key[i % len(key)])
            
            with open(output_path, 'wb') as dst:
                dst.write(bytes(decrypted))
            
            logger.info(f"File decrypted to: {output_path}")
            
        except Exception as e:
            logger.error(f"Error decrypting file: {str(e)}")
            raise
    
    def _calculate_sha256(self, file_path: str) -> str:
        """Tính SHA256 hash của file"""
        sha256_hash = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    def get_quarantined_files(
        self,
        status: str = 'quarantined',
        limit: int = 100,
        offset: int = 0,
        user_id: Optional[int] = None
    ) -> List[Dict]:
        """
        Lấy danh sách file đã cách ly
        
        Args:
            status: quarantined, restored, deleted, all
            limit: Số lượng records
            offset: Offset cho pagination
            user_id: Chỉ lấy file do người này cách ly
            
        Returns:
            Danh sách file quarantine
        """
        try:
            conn = dbapi.connect(self.db_file)
            cursor = conn.cursor()
            
            where, params = ['1=1'], []
            if status != 'all':
                where.append('status = ?')
                params.append(status)
            if user_id is not None:
                where.append('quarantined_by_user_id = ?')
                params.append(user_id)
            cursor.execute(
                f"SELECT * FROM quarantine_files WHERE {' AND '.join(where)} ORDER BY created_at DESC LIMIT ? OFFSET ?",
                (*params, limit, offset))
            
            rows = cursor.fetchall()
            
            files = []
            for row in rows:
                file_info = dict(row)
                # Parse JSON threat_details
                if file_info.get('threat_details'):
                    try:
                        file_info['threat_details'] = json.loads(file_info['threat_details'])
                    except:
                        pass
                files.append(file_info)
            
            conn.close()
            return files
            
        except Exception as e:
            logger.error(f"Error getting quarantined files: {str(e)}")
            return []
    
    def restore_file(
        self,
        quarantine_id: int
    ) -> Dict:
        """
        Khôi phục file từ quarantine (giải nén với mật khẩu) vào thư mục restore_dir
        
        Args:
            quarantine_id: ID của file trong quarantine
            
        Returns:
            Dict chứa kết quả
        """
        try:
            conn = dbapi.connect(self.db_file)
            cursor = conn.cursor()
            
            # Lấy thông tin file
            cursor.execute('SELECT * FROM quarantine_files WHERE id = ?', (quarantine_id,))
            file_info = cursor.fetchone()
            
            if not file_info:
                return {
                    'success': False,
                    'error': 'File not found in quarantine'
                }
            
            if file_info['status'] != 'quarantined':
                return {
                    'success': False,
                    'error': f"File is not in quarantined status (current: {file_info['status']})"
                }
            
            # Đường dẫn file trong quarantine
            quarantine_path = os.path.join(self.quarantine_dir, file_info['quarantine_filename'])
            
            if not os.path.exists(quarantine_path):
                return {
                    'success': False,
                    'error': 'Quarantine file not found on disk'
                }
            
            # Xác định đường dẫn khôi phục
            os.makedirs(self.restore_dir, exist_ok=True)
            name = re.split(r'[\\/:]', file_info['original_filename'])[-1].strip(' .') or 'unknown_file'
            restore_path = os.path.join(self.restore_dir, name)
            
            # Kiểm tra file đích đã tồn tại chưa
            if os.path.exists(restore_path):
                # Thêm suffix để tránh ghi đè
                base, ext = os.path.splitext(restore_path)
                restore_path = f"{base}_restored_{datetime.now().strftime('%Y%m%d_%H%M%S')}{ext}"
            
            # Lấy mật khẩu và phương thức nén
            archive_password = file_info['archive_password'] if 'archive_password' in file_info.keys() else None
            compression_method = file_info['compression_method'] if 'compression_method' in file_info.keys() else 'xor'
            
            # Giải nén hoặc giải mã file
            if compression_method in ['7z', 'rar', 'zip-aes']:
                self._extract_with_password(quarantine_path, restore_path, archive_password, compression_method)
            else:
                # Fallback XOR decryption
                self._decrypt_file(quarantine_path, restore_path)
            
            # Cập nhật database
            cursor.execute('''
            UPDATE quarantine_files 
            SET status = 'restored', restored_at = CURRENT_TIMESTAMP
            WHERE id = ?
            ''', (quarantine_id,))
            
            conn.commit()
            conn.close()
            
            logger.info(f"File restored successfully: {file_info['original_filename']} -> {restore_path}")
            
            return {
                'success': True,
                'restored_path': restore_path,
                'message': 'File has been restored successfully'
            }
            
        except Exception as e:
            logger.error(f"Error restoring file: {str(e)}")
            return {
                'success': False,
                'error': 'Không xử lý được file cách ly'
            }
    
    def _extract_with_password(self, archive_path: str, output_path: str, password: str, method: str):
        """
        Giải nén file với mật khẩu
        """
        # Giải nén vào thư mục tạm riêng để không ghi đè file nào ở thư mục đích
        output_dir = tempfile.mkdtemp(prefix='restore_')
        try:
            if method == "7z":
                if HAS_PY7ZR:
                    with py7zr.SevenZipFile(archive_path, 'r', password=password) as archive:
                        archive.extractall(output_dir)
                else:
                    for path in self.SEVEN_ZIP_PATHS:
                        if os.path.exists(path) or path == "7z":
                            cmd = [path, 'x', f'-p{password}', '-y', f'-o{output_dir}', archive_path]
                            subprocess.run(cmd, capture_output=True, timeout=300)
                            break
            
            elif method == "zip-aes" and HAS_PYZIPPER:
                with pyzipper.AESZipFile(archive_path, 'r') as zf:
                    zf.setpassword(password.encode())
                    zf.extractall(output_dir)
            
            elif method == "rar":
                for path in self.WINRAR_PATHS:
                    if os.path.exists(path):
                        cmd = [path, 'x', f'-p{password}', '-y', archive_path, output_dir + os.sep]
                        subprocess.run(cmd, capture_output=True, timeout=300)
                        break
            
            extracted = [os.path.join(root, name) for root, _, names in os.walk(output_dir) for name in names]
            if len(extracted) != 1:
                raise RuntimeError('Không giải nén được file cách ly')
            shutil.move(extracted[0], output_path)
        finally:
            shutil.rmtree(output_dir, ignore_errors=True)
        
        logger.info(f"Extracted {method} archive: {archive_path} -> {output_path}")
    
    def delete_permanently(self, quarantine_id: int) -> Dict:
        """
        Xóa vĩnh viễn file từ quarantine
        
        Args:
            quarantine_id: ID của file trong quarantine
            
        Returns:
            Dict chứa kết quả
        """
        try:
            conn = dbapi.connect(self.db_file)
            cursor = conn.cursor()
            
            # Lấy thông tin file
            cursor.execute('SELECT * FROM quarantine_files WHERE id = ?', (quarantine_id,))
            file_info = cursor.fetchone()
            
            if not file_info:
                return {
                    'success': False,
                    'error': 'File not found in quarantine'
                }
            
            # Đường dẫn file trong quarantine
            quarantine_path = os.path.join(self.quarantine_dir, file_info['quarantine_filename'])
            
            # Xóa file
            if os.path.exists(quarantine_path):
                os.remove(quarantine_path)
                logger.info(f"Quarantine file deleted: {quarantine_path}")
            
            # Cập nhật database
            cursor.execute('''
            UPDATE quarantine_files 
            SET status = 'deleted', deleted_at = CURRENT_TIMESTAMP
            WHERE id = ?
            ''', (quarantine_id,))
            
            conn.commit()
            conn.close()
            
            logger.info(f"File permanently deleted: {file_info['original_filename']}")
            
            return {
                'success': True,
                'message': 'File has been permanently deleted'
            }
            
        except Exception as e:
            logger.error(f"Error deleting file: {str(e)}")
            return {
                'success': False,
                'error': 'Không xử lý được file cách ly'
            }
    
    def get_archive_password(self, quarantine_id: int, admin_user_id: int) -> Dict:
        """
        Lấy mật khẩu của file nén (chỉ admin)
        
        Args:
            quarantine_id: ID của file trong quarantine
            admin_user_id: ID của admin yêu cầu
            
        Returns:
            Dict chứa mật khẩu hoặc lỗi
        """
        try:
            conn = dbapi.connect(self.db_file)
            cursor = conn.cursor()
            
            # Kiểm tra quyền admin
            cursor.execute("SELECT role FROM users WHERE id = ?", (admin_user_id,))
            user = cursor.fetchone()
            if not user or user['role'] != 'admin':
                return {
                    'success': False,
                    'error': 'Only admin can view archive passwords'
                }
            
            # Lấy thông tin file
            cursor.execute('SELECT archive_password, compression_method, original_filename FROM quarantine_files WHERE id = ?', (quarantine_id,))
            file_info = cursor.fetchone()
            
            if not file_info:
                return {
                    'success': False,
                    'error': 'File not found in quarantine'
                }
            
            conn.close()
            
            return {
                'success': True,
                'password': file_info['archive_password'],
                'compression_method': file_info['compression_method'],
                'filename': file_info['original_filename']
            }
            
        except Exception as e:
            logger.error(f"Error getting archive password: {str(e)}")
            return {
                'success': False,
                'error': 'Không xử lý được file cách ly'
            }
    
    def get_statistics(self, user_id: Optional[int] = None) -> Dict:
        """Lấy thống kê quarantine, của một người nếu có user_id"""
        try:
            conn = dbapi.connect(self.db_file)
            cursor = conn.cursor()
            own = '' if user_id is None else f' AND quarantined_by_user_id = {int(user_id)}'
            
            # Total quarantined
            cursor.execute("SELECT COUNT(*) FROM quarantine_files WHERE status = 'quarantined'" + own)
            total_quarantined = cursor.fetchone()[0]
            
            # Total restored
            cursor.execute("SELECT COUNT(*) FROM quarantine_files WHERE status = 'restored'" + own)
            total_restored = cursor.fetchone()[0]
            
            # Total deleted
            cursor.execute("SELECT COUNT(*) FROM quarantine_files WHERE status = 'deleted'" + own)
            total_deleted = cursor.fetchone()[0]
            
            # Total size in quarantine
            cursor.execute("SELECT SUM(file_size) FROM quarantine_files WHERE status = 'quarantined'" + own)
            total_size = cursor.fetchone()[0] or 0
            
            # Average threat level
            cursor.execute("SELECT AVG(threat_level) FROM quarantine_files WHERE status = 'quarantined'" + own)
            avg_threat_level = cursor.fetchone()[0] or 0
            
            # Recent quarantines (last 7 days)
            cursor.execute("""
            SELECT COUNT(*) FROM quarantine_files 
            WHERE status = 'quarantined' 
            AND created_at >= ?
            """ + own, (dbapi.utc(days=7),))
            recent_quarantines = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'total_quarantined': total_quarantined,
                'total_restored': total_restored,
                'total_deleted': total_deleted,
                'total_size_bytes': total_size,
                'total_size_mb': round(total_size / (1024 * 1024), 2),
                'average_threat_level': round(avg_threat_level, 2),
                'recent_quarantines_7days': recent_quarantines
            }
            
        except Exception as e:
            logger.error(f"Error getting quarantine statistics: {str(e)}")
            return {}
    
    def auto_quarantine_if_dangerous(
        self,
        file_path: str,
        analysis_result: Dict,
        user_id: int,
        username: str,
        threat_threshold: int = 70,
        **options
    ) -> Dict:
        """
        Tự động cách ly nếu file nguy hiểm
        
        Args:
            file_path: Đường dẫn file
            analysis_result: Kết quả phân tích
            user_id: ID người dùng
            username: Tên người dùng
            threat_threshold: Ngưỡng threat level để tự động cách ly
            options: Tham số khác của quarantine_file, như original_filename
            
        Returns:
            Dict chứa kết quả
        """
        threat_level = analysis_result.get('threat_level', 0)
        is_malicious = analysis_result.get('is_malicious', False)
        
        # Chỉ cách ly nếu threat level >= threshold
        if threat_level >= threat_threshold and is_malicious:
            reason = f"Auto-quarantine: Threat level {threat_level}/100"
            
            result = self.quarantine_file(
                file_path=file_path,
                threat_level=threat_level,
                threat_details=analysis_result,
                user_id=user_id,
                username=username,
                reason=reason,
                compress_in_place=False,  # File tải lên nằm ở thư mục tạm, sẽ bị xóa sau phân tích
                **options
            )
            
            if result['success']:
                result['auto_quarantined'] = True
                logger.warning(f"File auto-quarantined: {file_path} (Threat: {threat_level})")
            
            return result
        else:
            return {
                'success': False,
                'auto_quarantined': False,
                'reason': f"Threat level ({threat_level}) below threshold ({threat_threshold})"
            }
    
    def cleanup_old_deleted(self, days: int = 30) -> int:
        """
        Dọn dẹp các file đã xóa quá lâu trong database
        
        Args:
            days: Xóa records cũ hơn N ngày
            
        Returns:
            Số lượng records đã xóa
        """
        try:
            conn = dbapi.connect(self.db_file)
            cursor = conn.cursor()
            
            cursor.execute('''
            DELETE FROM quarantine_files 
            WHERE status = 'deleted' 
            AND deleted_at < ?
            ''', (dbapi.utc(days=days),))
            
            deleted_count = cursor.rowcount
            conn.commit()
            conn.close()
            
            logger.info(f"Cleaned up {deleted_count} old deleted quarantine records")
            return deleted_count
            
        except Exception as e:
            logger.error(f"Error cleaning up old records: {str(e)}")
            return 0

