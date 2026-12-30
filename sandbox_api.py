import requests
import os
from config import SANDBOX_API
import logging
import hashlib
import time
from typing import Dict
import json
import sys
import re
import base64

# Cấu hình logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('sandbox.log', mode='w', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

class SandboxAPI:
    def __init__(self):
        self.base_url = SANDBOX_API['base_url']
        self.client_id = SANDBOX_API['client_id']
        self.client_secret = SANDBOX_API['client_secret']
        self.timeout = SANDBOX_API['timeout']
        self.max_file_size = SANDBOX_API['max_file_size']
        self.allowed_extensions = SANDBOX_API['allowed_extensions']
        self.endpoints = SANDBOX_API['endpoints']
        self.sandbox_config = SANDBOX_API['sandbox_config']
        self.access_token = None
        
        logger.info("Khởi tạo SandboxAPI với config:")
        logger.info(f"Base URL: {self.base_url}")
        logger.info(f"Client ID: {self.client_id}")
        logger.info(f"Endpoints: {self.endpoints}")
        
        # Lấy access token khi khởi tạo
        self._get_access_token()

    def _get_access_token(self):
        """Lấy access token từ PayPal Sandbox API"""
        try:
            url = f"{self.base_url}{self.endpoints['auth']}"
            
            # Tạo Basic Auth header
            auth_string = f"{self.client_id}:{self.client_secret}"
            auth_bytes = auth_string.encode('ascii')
            base64_auth = base64.b64encode(auth_bytes).decode('ascii')
            
            headers = {
                'Authorization': f'Basic {base64_auth}',
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            
            data = {
                'grant_type': 'client_credentials'
            }
            
            logger.info("Đang lấy access token...")
            response = requests.post(url, headers=headers, data=data, timeout=self.timeout)
            
            if response.status_code == 200:
                result = response.json()
                self.access_token = result.get('access_token')
                logger.info("Đã lấy access token thành công")
            else:
                error_msg = f"Lỗi khi lấy access token: {response.status_code} - {response.text}"
                logger.error(error_msg)
                raise Exception(error_msg)
                
        except Exception as e:
            logger.error(f"Lỗi khi lấy access token: {str(e)}", exc_info=True)
            raise

    def _validate_file(self, file_path):
        """Kiểm tra tính hợp lệ của file"""
        if not os.path.exists(file_path):
            raise ValueError("File không tồn tại")
            
        file_size = os.path.getsize(file_path)
        if file_size > self.max_file_size:
            raise ValueError(f"File quá lớn. Kích thước tối đa: {self.max_file_size/1024/1024}MB")
            
        file_ext = os.path.splitext(file_path)[1].lower()
        if file_ext not in self.allowed_extensions:
            raise ValueError(f"Loại file không được hỗ trợ. Các loại được hỗ trợ: {', '.join(self.allowed_extensions)}")

    def _calculate_file_hash(self, file_path):
        """Tính toán hash của file"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()

    def analyze_file(self, file_path):
        """Gửi file đến sandbox để phân tích"""
        try:
            logger.info("="*50)
            logger.info("BẮT ĐẦU PHÂN TÍCH FILE MỚI")
            logger.info("="*50)
            
            # Kiểm tra file
            self._validate_file(file_path)
            file_hash = self._calculate_file_hash(file_path)
            
            logger.info(f"File: {file_path}")
            logger.info(f"Hash: {file_hash}")
            logger.info(f"Kích thước: {os.path.getsize(file_path)} bytes")
            
            # Chuẩn bị dữ liệu gửi đến API
            url = f"{self.base_url}{self.endpoints['upload']}"
            
            # Đọc file dưới dạng binary
            with open(file_path, 'rb') as f:
                file_content = f.read()
            
            # Chuẩn bị multipart form data
            files = {
                'file': (os.path.basename(file_path), file_content, 'application/octet-stream')
            }
            
            # Chuẩn bị headers cho request
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'PayPal-Client-Id': self.client_id,
                'Accept': 'application/json'
            }
            
            # Chuẩn bị data cho request
            data = {
                'sandbox_config': json.dumps(self.sandbox_config),
                'file_hash': file_hash,
                'file_name': os.path.basename(file_path),
                'file_size': os.path.getsize(file_path),
                'analysis_type': 'full'
            }
            
            logger.info(f"Gửi request đến: {url}")
            logger.info(f"Headers: {headers}")
            logger.info(f"Data: {json.dumps(data, indent=2)}")
            
            # Gửi file để phân tích
            response = requests.post(
                url,
                headers=headers,
                files=files,
                data=data,
                timeout=self.timeout
            )
            
            logger.info(f"Response status: {response.status_code}")
            logger.info(f"Response headers: {dict(response.headers)}")
            logger.info(f"Response content: {response.text}")
            
            if response.status_code == 200:
                result = response.json()
                analysis_id = result.get('id')
                logger.info(f"Analysis ID: {analysis_id}")
                
                if not analysis_id:
                    raise Exception("Không nhận được Analysis ID từ API")
                    
                return self._wait_for_analysis(analysis_id)
            elif response.status_code == 401:
                # Thử lấy access token mới và gửi lại request
                self._get_access_token()
                return self.analyze_file(file_path)
            elif response.status_code == 403:
                raise Exception("Không có quyền truy cập API")
            else:
                error_msg = f"Lỗi khi gửi file: {response.status_code} - {response.text}"
                logger.error(error_msg)
                raise Exception(error_msg)
                
        except Exception as e:
            logger.error(f"Lỗi khi phân tích file: {str(e)}", exc_info=True)
            raise

    def _wait_for_analysis(self, analysis_id):
        """Đợi kết quả phân tích"""
        try:
            url = f"{self.base_url}{self.endpoints['status']}/{analysis_id}"
            logger.info(f"Kiểm tra trạng thái phân tích: {url}")
            
            # Chuẩn bị headers cho request
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'PayPal-Client-Id': self.client_id,
                'Accept': 'application/json'
            }
            
            max_retries = 30
            retry_interval = 10
            
            for attempt in range(max_retries):
                response = requests.get(url, headers=headers, timeout=self.timeout)
                logger.info(f"Status response (attempt {attempt + 1}/{max_retries}):")
                logger.info(f"Status code: {response.status_code}")
                logger.info(f"Response: {response.text}")
                
                if response.status_code == 200:
                    status = response.json()
                    if status.get('status') == 'completed':
                        return self._get_analysis_result(analysis_id)
                    elif status.get('status') == 'failed':
                        raise Exception(f"Phân tích thất bại: {status.get('error')}")
                    elif status.get('status') == 'in_progress':
                        logger.info(f"Phân tích đang thực hiện... (attempt {attempt + 1}/{max_retries})")
                    else:
                        logger.warning(f"Trạng thái không xác định: {status.get('status')}")
                elif response.status_code == 401:
                    # Thử lấy access token mới và gửi lại request
                    self._get_access_token()
                    continue
                elif response.status_code == 403:
                    raise Exception("Không có quyền truy cập API")
                
                time.sleep(retry_interval)
                
            raise Exception("Hết thời gian chờ kết quả phân tích")
            
        except Exception as e:
            logger.error(f"Lỗi khi đợi kết quả: {str(e)}", exc_info=True)
            raise

    def _get_analysis_result(self, analysis_id):
        """Lấy kết quả phân tích"""
        try:
            url = f"{self.base_url}{self.endpoints['result']}/{analysis_id}"
            logger.info(f"Lấy kết quả phân tích: {url}")
            
            # Chuẩn bị headers cho request
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'PayPal-Client-Id': self.client_id,
                'Accept': 'application/json'
            }
            
            response = requests.get(url, headers=headers, timeout=self.timeout)
            logger.info(f"Result response: {response.status_code} - {response.text}")
            
            if response.status_code == 200:
                result = response.json()
                logger.info("Kết quả thô từ API:")
                logger.info(json.dumps(result, indent=2))
                return self._process_analysis_result(result)
            elif response.status_code == 401:
                # Thử lấy access token mới và gửi lại request
                self._get_access_token()
                return self._get_analysis_result(analysis_id)
            else:
                raise Exception(f"Lỗi khi lấy kết quả: {response.status_code} - {response.text}")
                
        except Exception as e:
            logger.error(f"Lỗi khi lấy kết quả: {str(e)}", exc_info=True)
            raise

    def _process_analysis_result(self, result):
        """Xử lý kết quả phân tích"""
        try:
            logger.info("Bắt đầu xử lý kết quả phân tích")
            logger.info(f"Raw data: {json.dumps(result, indent=2)}")
            
            # Xử lý kết quả từ PayPal Sandbox
            analysis_result = {
                'threat_level': 0,
                'status': 'safe',
                'details': {
                    'sandbox_analysis': result.get('sandbox_analysis', {}),
                    'static_analysis': result.get('static_analysis', {}),
                    'behavior_analysis': result.get('behavior_analysis', {})
                }
            }
            
            # Tính toán mức độ đe dọa dựa trên kết quả phân tích
            sandbox_analysis = result.get('sandbox_analysis', {})
            static_analysis = result.get('static_analysis', {})
            behavior_analysis = result.get('behavior_analysis', {})
            
            # Kiểm tra các chỉ số độc hại
            if sandbox_analysis.get('malicious'):
                analysis_result['threat_level'] = 100
                analysis_result['status'] = 'malicious'
            elif sandbox_analysis.get('suspicious'):
                analysis_result['threat_level'] = 75
                analysis_result['status'] = 'suspicious'
            elif static_analysis.get('suspicious_patterns'):
                analysis_result['threat_level'] = 50
                analysis_result['status'] = 'suspicious'
            elif behavior_analysis.get('suspicious_behavior'):
                analysis_result['threat_level'] = 25
                analysis_result['status'] = 'suspicious'
            
            logger.info(f"Kết quả phân tích cuối cùng: {json.dumps(analysis_result, indent=2)}")
            return analysis_result
            
        except Exception as e:
            logger.error(f"Lỗi khi xử lý kết quả: {str(e)}", exc_info=True)
            raise

    def get_analysis_status(self, analysis_id):
        """Kiểm tra trạng thái phân tích"""
        try:
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'PayPal-Client-Id': self.client_id,
                'Accept': 'application/json'
            }
            
            response = requests.get(
                f"{self.base_url}{self.endpoints['status']}/{analysis_id}",
                headers=headers,
                timeout=self.timeout
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Lỗi API: {response.status_code} - {response.text}")
                raise Exception(f"Lỗi khi kiểm tra trạng thái: {response.text}")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Lỗi kết nối: {str(e)}")
            raise Exception(f"Lỗi kết nối đến sandbox API: {str(e)}")
        except Exception as e:
            logger.error(f"Lỗi không xác định: {str(e)}")
            raise 