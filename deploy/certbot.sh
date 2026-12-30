#!/bin/sh
# Xin chứng chỉ lần đầu rồi gia hạn hai lần mỗi ngày. Lỗi thì chờ 12 giờ, tránh vượt giới hạn của Let's Encrypt
trap exit TERM
sleep 20 & wait $!
while :; do
    if [ -d "/etc/letsencrypt/live/$DOMAIN" ]; then
        certbot renew --webroot -w /var/www/certbot --quiet
    else
        certbot certonly --webroot -w /var/www/certbot -d "$DOMAIN" -m "$LETSENCRYPT_EMAIL" --agree-tos --no-eff-email -n
    fi
    sleep 12h & wait $!
done
