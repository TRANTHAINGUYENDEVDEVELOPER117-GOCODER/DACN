import requests
import logging
import sys
import json
import os
import base64
import time
from config import SANDBOX_API
from datetime import datetime

logger = logging.getLogger('PayPalAPI')

class PayPalAPI:
    def __init__(self):
        self.base_url = SANDBOX_API['base_url']
        self.client_id = SANDBOX_API['client_id']
        self.client_secret = SANDBOX_API['client_secret']
        self.timeout = SANDBOX_API['timeout']
        self.endpoints = SANDBOX_API['endpoints']
        if not self.client_id or not self.client_secret:
            raise ValueError('Chưa cấu hình PAYPAL_CLIENT_ID và PAYPAL_CLIENT_SECRET trong .env')
        self.access_token = None
        self._get_access_token()
        self.api_calls = []  # Lưu lịch sử API calls
        
    def _get_access_token(self):
        """Lấy access token từ PayPal Sandbox API"""
        try:
            url = f"{self.base_url}{self.endpoints['auth']}"
            
            # Tạo Basic Authentication header
            auth_string = f"{self.client_id}:{self.client_secret}"
            auth_bytes = auth_string.encode('ascii')
            base64_auth = base64.b64encode(auth_bytes).decode('ascii')
            
            headers = {
                'Authorization': f'Basic {base64_auth}',
                'Content-Type': 'application/x-www-form-urlencoded',
                'Accept': 'application/json'
            }
            
            data = {
                'grant_type': 'client_credentials'
            }
            
            logger.info(f"Requesting access token from {url}")
            
            response = requests.post(url, headers=headers, data=data, timeout=self.timeout)
            
            if response.status_code == 401:
                logger.error("Authentication failed. Please check your client_id and client_secret")
                logger.debug(f"Response: {response.text}")
                raise Exception("Invalid PayPal credentials")
                
            response.raise_for_status()
            
            result = response.json()
            self.access_token = result.get('access_token')
            logger.info("Successfully obtained access token")
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error getting access token: {str(e)}")
            raise
            
    def check_connection(self):
        """Kiểm tra kết nối đến PayPal Sandbox"""
        try:
            url = f"{self.base_url}{self.endpoints['userinfo']}"
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Accept': 'application/json'
            }
            
            logger.info(f"Checking connection to {url}")
            response = requests.get(url, headers=headers, timeout=self.timeout)
            
            if response.status_code == 401:
                logger.info("Token expired, refreshing...")
                self._get_access_token()
                return self.check_connection()
                
            response.raise_for_status()
            logger.info("Successfully connected to PayPal Sandbox")
            return True
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error checking connection: {str(e)}")
            return False
            
    def log_api_call(self, method, endpoint, request_data=None, response_data=None):
        """Ghi log API call"""
        self.api_calls.append({
            'timestamp': datetime.now().isoformat(),
            'method': method,
            'endpoint': endpoint,
            'request': request_data,
            'response': response_data
        })

    def create_order(self, amount=0.01, currency='USD'):
        """Tạo đơn hàng mới"""
        try:
            # Ghi log API call
            self.log_api_call('POST', f"{self.base_url}{self.endpoints['order']}", {
                'intent': 'CAPTURE',
                'purchase_units': [{
                    'amount': {
                        'currency_code': currency,
                        'value': str(amount)
                    },
                    'description': 'Security File Analysis'
                }],
                'application_context': {
                    'return_url': SANDBOX_API['return_url'],
                    'cancel_url': SANDBOX_API['cancel_url']
                }
            })

            url = f"{self.base_url}{self.endpoints['order']}"
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            }
            data = {
                'intent': 'CAPTURE',
                'purchase_units': [{
                    'amount': {
                        'currency_code': currency,
                        'value': str(amount)
                    },
                    'description': 'Security File Analysis'
                }],
                'application_context': {
                    'return_url': SANDBOX_API['return_url'],
                    'cancel_url': SANDBOX_API['cancel_url']
                }
            }
            
            logger.info(f"Creating order with amount {amount} {currency}")
            logger.debug(f"Request data: {json.dumps(data, indent=2)}")
            
            response = requests.post(url, headers=headers, json=data, timeout=self.timeout)
            response.raise_for_status()
            
            result = response.json()
            logger.info(f"Order created successfully: {result.get('id')}")
            logger.debug(f"Response data: {json.dumps(result, indent=2)}")
            
            # Ghi log response
            self.log_api_call('POST', f"{self.base_url}{self.endpoints['order']}", response_data=result)

            return {
                'success': True,
                'order_id': result.get('id'),
                'status': result.get('status'),
                'api_calls': self.api_calls
            }
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error creating order: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'api_calls': self.api_calls
            }
            
    def capture_payment(self, order_id):
        """Xác nhận thanh toán"""
        try:
            # Ghi log API call
            self.log_api_call('POST', f"{self.base_url}{self.endpoints['capture'].format(order_id=order_id)}")

            url = f"{self.base_url}{self.endpoints['capture'].format(order_id=order_id)}"
            headers = {
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            }
            
            logger.info(f"Capturing payment for order {order_id}")
            response = requests.post(url, headers=headers, timeout=self.timeout)
            response.raise_for_status()
            
            result = response.json()
            logger.info(f"Payment captured successfully: {result.get('id')}")
            logger.debug(f"Response data: {json.dumps(result, indent=2)}")
            
            # Ghi log response
            self.log_api_call('POST', f"{self.base_url}{self.endpoints['capture'].format(order_id=order_id)}", response_data=result)

            return {
                'success': True,
                'status': result.get('status'),
                'api_calls': self.api_calls
            }
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error capturing payment: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'api_calls': self.api_calls
            }

    def get_access_token(self):
        """Lấy access token"""
        try:
            # Ghi log API call
            self.log_api_call('POST', '/v1/oauth2/token', {
                'grant_type': 'client_credentials'
            })

            response = requests.post(
                'https://api-m.paypal.com/v1/oauth2/token',
                auth=(self.client_id, self.client_secret),
                data={'grant_type': 'client_credentials'}
            )

            # Ghi log response
            self.log_api_call('POST', '/v1/oauth2/token', response_data=response.json())

            if response.status_code == 200:
                return response.json()['access_token']
            else:
                raise Exception(f"Failed to get access token: {response.json()}")

        except Exception as e:
            logger.error(f"Error getting PayPal access token: {str(e)}")
            raise e

    def get_analysis_status(self, analysis_id):
        """Lấy trạng thái phân tích"""
        try:
            # Ghi log API call
            self.log_api_call('GET', f'/v1/analysis/{analysis_id}')

            response = requests.get(
                f'https://api-m.paypal.com/v1/analysis/{analysis_id}',
                headers={
                    'Authorization': f'Bearer {self.get_access_token()}'
                }
            )

            # Ghi log response
            self.log_api_call('GET', f'/v1/analysis/{analysis_id}', response_data=response.json())

            if response.status_code == 200:
                return {
                    'success': True,
                    'status': response.json()['status'],
                    'api_calls': self.api_calls
                }
            else:
                return {
                    'success': False,
                    'error': response.json(),
                    'api_calls': self.api_calls
                }

        except Exception as e:
            logger.error(f"Error getting analysis status: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'api_calls': self.api_calls
            }
