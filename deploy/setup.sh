#!/bin/sh
# Tạo .env.production và các khóa ngẫu nhiên. Chạy lại không ghi đè thứ đã có.
# Cách dùng: sudo sh deploy/setup.sh ten-mien.vn email@cua-ban.vn
set -eu
cd "$(dirname "$0")/.."
umask 077
[ $# -eq 2 ] || { echo "Cách dùng: sudo sh deploy/setup.sh TÊN_MIỀN EMAIL"; exit 1; }

if [ ! -f .env.production ]; then
    sed -e "s|^DOMAIN=.*|DOMAIN=$1|" -e "s|^LETSENCRYPT_EMAIL=.*|LETSENCRYPT_EMAIL=$2|" -e "s|^ALERT_EMAIL=.*|ALERT_EMAIL=$2|" \
        .env.production.example > .env.production
    echo "Đã tạo .env.production"
fi

mkdir -p secrets backups
for name in secret_key postgres_password valkey_password admin_password; do
    [ -s "secrets/$name" ] || openssl rand -hex 24 | tr -d '\r\n' > "secrets/$name"
done
for name in smtp_password paypal_client_id paypal_client_secret abusech_auth_key virustotal_api_key; do
    [ -e "secrets/$name" ] || : > "secrets/$name"
done
# Thư mục chỉ root vào được. Bản thân file để đọc được vì tiến trình trong container không chạy bằng root
chmod 700 secrets
chmod 711 backups  # monitor đọc được giờ sao lưu gần nhất, nhưng không xem được các bản sao lưu
chmod 644 secrets/*
echo "Đã có đủ khóa trong secrets/. Mật khẩu quản trị viên đầu tiên: sudo cat secrets/admin_password"
