"""Cấu hình đọc từ biến môi trường, file .env (phát triển) hoặc Docker secrets (production)."""
import os

from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env'))


def read_secret(name):
    """Đọc bí mật từ NAME, hoặc từ file mà NAME_FILE chỉ tới. Giá trị mẫu YOUR_... được coi là chưa cấu hình."""
    value = os.environ.get(name, '').strip()
    path = os.environ.get(f'{name}_FILE')
    if not value and path and os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            value = f.read().strip()
    return '' if value.startswith('YOUR_') else value


PRODUCTION = os.environ.get('BANKSECURE_ENV') == 'production'
PUBLIC_URL = (os.environ.get('PUBLIC_URL') or 'http://localhost:8000').rstrip('/')

# PostgreSQL, ví dụ postgresql://banksecure@postgres/banksecure. Để trống thì dùng SQLite.
# Mật khẩu đọc riêng từ POSTGRES_PASSWORD để không nằm trong địa chỉ
DATABASE_URL = read_secret('DATABASE_URL')

# Valkey hoặc Redis, ví dụ redis://valkey:6379/0. Để trống thì bộ đếm nằm trong bộ nhớ tiến trình
REDIS_URL = read_secret('REDIS_URL')

# queue: đưa vào hàng đợi cho worker. inline: phân tích ngay trong yêu cầu, dùng khi phát triển
QUEUE_MODE = os.environ.get('ANALYSIS_MODE', 'queue' if PRODUCTION else 'inline') == 'queue'

if PRODUCTION:
    missing = [name for name in ('SECRET_KEY', 'DATABASE_URL') if not read_secret(name)]
    if missing:
        raise SystemExit(f"Thiếu cấu hình bắt buộc khi chạy production: {', '.join(missing)}")
    if os.environ.get('BANKSECURE_DEBUG') == '1':
        raise SystemExit('Không được bật BANKSECURE_DEBUG khi chạy production')

# PayPal Sandbox API Configuration
SANDBOX_API = {
    'base_url': 'https://api-m.sandbox.paypal.com',
    'client_id': read_secret('PAYPAL_CLIENT_ID'),
    'client_secret': read_secret('PAYPAL_CLIENT_SECRET'),
    'timeout': 30,  # 30 seconds
    'endpoints': {
        'auth': '/v1/oauth2/token',
        'userinfo': '/v1/identity/oauth2/userinfo',
        'order': '/v2/checkout/orders',
        'capture': '/v2/checkout/orders/{order_id}/capture'
    },
    'webhook': {
        'id': 'YOUR_WEBHOOK_ID',  # Thay thế bằng webhook ID của bạn
        'url': f'{PUBLIC_URL}/webhook/paypal'
    },
    'return_url': f'{PUBLIC_URL}/analysis',
    'cancel_url': f'{PUBLIC_URL}/'
}
