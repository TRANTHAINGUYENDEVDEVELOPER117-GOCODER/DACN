#!/bin/sh
# Nginx cần có chứng chỉ mới khởi động được, còn Let's Encrypt cần Nginx chạy mới cấp được chứng chỉ.
# Vì vậy lần đầu dùng chứng chỉ tự ký, rồi tự đổi sang chứng chỉ thật ngay khi có. Cũng tự nạp bản gia hạn.
set -eu
live="/etc/letsencrypt/live/$DOMAIN"
mkdir -p /run/certs

use_best() {
    if [ -s "$live/fullchain.pem" ] && [ -s "$live/privkey.pem" ]; then
        cat "$live/fullchain.pem" > /run/certs/fullchain.pem
        cat "$live/privkey.pem" > /run/certs/privkey.pem
    elif [ ! -s /run/certs/fullchain.pem ]; then
        openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -subj "/CN=$DOMAIN" -addext "subjectAltName=DNS:$DOMAIN" \
            -keyout /run/certs/privkey.pem -out /run/certs/fullchain.pem 2>/dev/null
    fi
    chmod 600 /run/certs/privkey.pem
}

use_best
(
    while sleep 60; do
        before=$(md5sum < /run/certs/fullchain.pem)
        use_best
        [ "$before" = "$(md5sum < /run/certs/fullchain.pem)" ] || nginx -s reload
    done
) &
