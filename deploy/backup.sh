#!/bin/sh
# Sao lưu database và file mỗi ngày. Chạy ngay một bản: docker compose ... exec backup sh /backup.sh now
set -eu
export PGPASSWORD="$(cat /run/secrets/postgres_password)" PGHOST=postgres PGUSER=banksecure PGDATABASE=banksecure
KEEP="${BACKUP_KEEP_DAYS:-14}"
umask 077

run() {
    name="$(date -u +%Y%m%d_%H%M%S)"
    work="/backups/.tmp_$name"
    rm -rf /backups/.tmp_*
    mkdir "$work"
    # Chụp database trước: file có trong bản sao mà không có trong database thì vô hại, ngược lại thì thiếu
    pg_dump --format=custom --file="$work/database.dump"
    pg_restore --list "$work/database.dump" > /dev/null
    tar -C /data -czf "$work/files.tar.gz" --exclude='./uploads/sample_*' .
    tar -tzf "$work/files.tar.gz" > /dev/null
    (cd "$work" && sha256sum database.dump files.tar.gz > SHA256SUMS)
    mv "$work" "/backups/$name"
    date +%s > /backups/last_success.new
    chmod 644 /backups/last_success.new
    mv /backups/last_success.new /backups/last_success
    find /backups -mindepth 1 -maxdepth 1 -type d -name '20*' -mtime "+$KEEP" -exec rm -rf {} +
    echo "Đã sao lưu: $name"
}

[ "${1:-}" = now ] && { run; exit; }

trap 'exit 0' TERM INT
while :; do
    # Có bản mới hơn 23 giờ thì chờ. Nhờ vậy khởi động lại máy không tạo thêm bản, và máy tắt qua đêm vẫn được bù
    last="$(cat /backups/last_success 2>/dev/null || echo 0)"
    if [ $(( $(date +%s) - last )) -ge 82800 ]; then
        # Chạy riêng để set -e còn tác dụng bên trong
        sh /backup.sh now || echo 'Sao lưu thất bại, thử lại sau 10 phút' >&2
    fi
    sleep 600 & wait $!
done
