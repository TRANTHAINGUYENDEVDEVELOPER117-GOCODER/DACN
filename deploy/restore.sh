#!/bin/sh
# Khôi phục từ một bản sao lưu. Ghi đè database và file hiện tại, nên phải gõ lại tên bản để xác nhận.
# Cách dùng: sudo sh deploy/restore.sh 20261230_020000
set -eu
cd "$(dirname "$0")/.."
name="${1:-}"
compose="${COMPOSE:-docker compose --env-file .env.production}"
if [ -z "$name" ]; then echo "Các bản hiện có:"; $compose exec -T backup sh -c 'ls -1 /backups | grep ^20'; exit 1; fi

$compose exec -T backup sh -c "cd /backups/$name && sha256sum -c SHA256SUMS"
if [ "${CONFIRM:-}" != "$name" ]; then
    printf 'Dữ liệu hiện tại sẽ bị thay bằng bản %s. Gõ lại tên bản để tiếp tục: ' "$name"
    read -r answer
    [ "$answer" = "$name" ] || { echo 'Đã hủy'; exit 1; }
fi

echo '1/5 Sao lưu trạng thái hiện tại để có thể quay lại'
$compose exec -T backup sh /backup.sh now
echo '2/5 Dừng website, worker, gateway và monitor'
$compose stop nginx backend worker gateway monitor
echo '3/5 Khôi phục database'
$compose exec -T backup sh -c "PGPASSWORD=\$(cat /run/secrets/postgres_password) pg_restore -h postgres -U banksecure -d banksecure --clean --if-exists --no-owner --single-transaction /backups/$name/database.dump"
echo '4/5 Khôi phục file'
$compose run --rm --no-deps -T --user 0 --cap-add DAC_OVERRIDE --cap-add CHOWN --cap-add FOWNER -v "${BACKUP_PATH:-$(pwd)/backups}:/backups:ro" --entrypoint sh backend \
    -c "find /data -mindepth 1 -delete && tar -xzf /backups/$name/files.tar.gz -C /data && chown -R app:app /data"
echo '5/5 Chạy lại dịch vụ'
$compose up -d
echo 'Xong. Kiểm tra trang quản trị rồi thử tải lên một file.'
