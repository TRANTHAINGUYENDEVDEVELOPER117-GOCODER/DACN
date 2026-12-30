# Triển khai BankSecure trên VPS Ubuntu

Tài liệu đi từ một VPS trống đến khi website chạy có HTTPS, tự sao lưu và tự chạy lại sau khi máy khởi động lại. Chạy các lệnh theo thứ tự.

## 1. Kiến trúc

```mermaid
flowchart LR
    U[Người dùng] -->|443| N[nginx]
    N --> B[backend]
    B --> P[(postgres<br/>dữ liệu và hàng đợi)]
    B --> V[(valkey<br/>bộ đếm, số liệu)]
    W[worker] --> P
    W --> V
    W -->|3310, mạng nội bộ| C[clamav]
    W -->|chỉ mã băm, chỉ dấu| G[gateway]
    P -->|email chờ gửi| G
    G -->|SMTP, abuse.ch, VirusTotal| I((Internet))
    F[freshclam] -->|chữ ký mới| D[(clamav-db)]
    D --> C
    M[monitor] --> X[docker-proxy] --> K[Docker]
    M --> V
    S[backup] --> P
```

| Dịch vụ | Việc | RAM đo được | Giới hạn |
|---|---|---|---|
| nginx | HTTPS, giới hạn tần suất. Dịch vụ duy nhất mở cổng ra Internet (80, 443) | 25 MB | 96 MB |
| certbot | Xin và gia hạn chứng chỉ Let's Encrypt | chưa đo | 128 MB |
| backend | Website và API (Gunicorn) | 110 MB | 768 MB |
| worker | Lấy file trong hàng đợi và phân tích tĩnh. Không có đường ra Internet, không giữ khóa dịch vụ ngoài | 80 MB lúc rảnh | 1 GB |
| gateway | Gửi email kết quả và tra cứu bên ngoài hộ worker. Không thấy file tải lên | 35 MB | 256 MB |
| clamav | Quét chữ ký, không có đường ra Internet | 950 MB | 2 GB |
| freshclam | Tải chữ ký mới, 12 lần mỗi ngày | 6 MB | 512 MB |
| postgres | Dữ liệu và hàng đợi | 35 MB | 512 MB |
| valkey | Bộ đếm đăng nhập sai, số liệu giám sát | 5 MB | 128 MB |
| monitor | Khởi động lại dịch vụ bị treo, gửi cảnh báo | 70 MB | 384 MB |
| docker-proxy | Chỉ cho monitor xem trạng thái và khởi động lại container | 2 MB | 48 MB |
| backup | Sao lưu hằng ngày | 1 MB | 256 MB |

RAM đo trên máy thử lúc gần như không tải, tổng khoảng 1,3 GB. **VPS nên có 2 vCPU, 4 GB RAM, 40 GB SSD.** 2 GB RAM không đủ.

Hàng đợi nằm trong PostgreSQL chứ không nằm trong Valkey: file và job được lưu bền trước khi trả lời người dùng, nên Valkey hoặc worker chết cũng không mất file nào.

File tải lên chỉ được đọc như dữ liệu. Không dịch vụ nào chạy file đó.

## 2. Chuẩn bị

- VPS Ubuntu 24.04 LTS, có quyền `sudo`.
- Một tên miền có bản ghi A trỏ về IP của VPS. Nếu có bản ghi AAAA thì IPv6 cũng phải trỏ đúng, không thì xóa bản ghi đó.
- Tường lửa của nhà cung cấp cho phép cổng 22, 80, 443.

Kiểm tra tên miền trước khi cài:

```bash
dig +short ten-mien-cua-ban.vn
```

## 3. Bảo vệ máy chủ

```bash
sudo apt update && sudo apt -y full-upgrade
sudo apt -y install ca-certificates curl git ufw unattended-upgrades openssl
sudo dpkg-reconfigure -f noninteractive unattended-upgrades
sudo timedatectl set-timezone Asia/Ho_Chi_Minh
```

Tường lửa (cho phép SSH trước, để không tự khóa mình ra ngoài):

```bash
sudo ufw allow OpenSSH
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw --force enable
```

Docker tự mở cổng và **không đi qua ufw**. Vì vậy `docker-compose.prod.yml` chỉ khai báo cổng 80 và 443. Không thêm `ports:` cho clamav, postgres hay valkey.

SSH chỉ dùng khóa. Hãy mở sẵn một phiên SSH thứ hai và chắc chắn đăng nhập được bằng khóa rồi mới chạy:

```bash
printf 'PasswordAuthentication no\nPermitRootLogin prohibit-password\n' | sudo tee /etc/ssh/sshd_config.d/00-banksecure.conf
sudo sshd -t && sudo systemctl reload ssh
```

Bộ nhớ tạm 2 GB, phòng lúc ClamAV nạp chữ ký:

```bash
sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

## 4. Cài Docker

```bash
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo $VERSION_CODENAME) stable" | sudo tee /etc/apt/sources.list.d/docker.list
sudo apt update && sudo apt -y install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo systemctl enable --now docker containerd
```

Dòng cuối làm cho Docker tự chạy khi máy khởi động. Cùng với `restart: unless-stopped`, đây là thứ giúp hệ thống tự hồi phục mà không cần ai đăng nhập.

## 5. Cài BankSecure

```bash
sudo git clone ĐỊA_CHỈ_KHO_MÃ /opt/banksecure
cd /opt/banksecure
sudo sh deploy/setup.sh ten-mien-cua-ban.vn email@cua-ban.vn
```

`setup.sh` tạo:

- `.env.production`: cấu hình, không chứa mật khẩu.
- `secrets/`: khóa ngẫu nhiên, chỉ root mở được. Các file rỗng là tính năng đang tắt.

Hai thứ này không nằm trong Git. **Chép `secrets/` vào nơi cất mật khẩu của bạn.**

Bật hệ thống. Lần đầu mất vài phút để tải và dựng image:

```bash
alias bs='sudo docker compose --env-file .env.production'
bs up -d --build
bs ps
```

`alias bs` chỉ có tác dụng trong phiên này. Muốn dùng lâu dài thì thêm dòng đó vào `~/.bashrc`. Các lệnh `bs` bên dưới đều chạy trong `/opt/banksecure`.

Mọi dòng trong `bs ps` phải là `healthy`, trừ `certbot` không có kiểm tra sức khỏe. Lúc đầu website dùng chứng chỉ tự ký, sau một đến hai phút tự đổi sang chứng chỉ Let's Encrypt.

Đăng nhập tại `https://ten-mien/admin/login` với tài khoản `admin`. Xem mật khẩu:

```bash
sudo cat secrets/admin_password
```

Đổi mật khẩu ngay ở trang Tài khoản. File này chỉ dùng để tạo tài khoản lần đầu, sửa file sau đó không đổi được mật khẩu.

Production không có tài khoản mẫu `admin123`, `analyst123`, `viewer123`.

## 6. Chuyển dữ liệu từ SQLite (nếu có)

Làm ngay sau khi cài, trước khi có người dùng mới. Trên máy cũ, dừng website rồi chép `banksecure.db`, `quarantine/`, `reports/` vào `/root/cu` trên VPS. Sau đó:

```bash
sudo chmod -R a+rX /root/cu
bs stop worker gateway monitor
bs run --rm -v /root/cu:/import:ro backend python /app/tools/migrate_sqlite.py /import/banksecure.db
bs run --rm --no-deps --user 0 --cap-add CHOWN --cap-add DAC_OVERRIDE --cap-add FOWNER -v /root/cu:/import:ro backend \
  sh -c 'cp -r /import/quarantine /import/reports /data/ && chown -R app:app /data'
bs up -d
```

Công cụ giữ nguyên mã số, đếm lại từng bảng, và dừng nếu hệ thống mới đã có dữ liệu. Tài khoản nào còn dùng mật khẩu mặc định sẽ bị khóa, quản trị viên cấp lại ở trang Người dùng. Riêng `admin` được đổi sang mật khẩu trong `secrets/admin_password`.

## 7. Kiểm tra sau khi cài

```bash
curl -I http://ten-mien-cua-ban.vn            # 301 sang https
curl -I https://ten-mien-cua-ban.vn/login     # 200, có Strict-Transport-Security
bs exec worker python -c "from engines.clamav import ClamAV; print(ClamAV().info())"
sudo ss -tlnp | grep -E ':(3310|5432|6379|8000)\b' || echo 'Đúng: không mở cổng nội bộ'
```

Từ máy khác, `nc -zv IP_VPS 3310` phải thất bại.

Tải lên một file bình thường và xem kết quả. Rồi thử khởi động lại máy, **bước này bắt buộc trước khi cho khách dùng**:

```bash
sudo reboot
```

Không đăng nhập SSH. Đợi khoảng hai phút rồi mở website và trang Giám sát từ trình duyệt. Mọi dịch vụ phải ở trạng thái "Khỏe".

## 8. Tự phục hồi

| Sự cố | Ai xử lý | Giới hạn |
|---|---|---|
| Tiến trình thoát, máy khởi động lại | Docker (`unless-stopped`) | Docker tự giãn thời gian giữa các lần. Thoát 3 lần trong 10 phút thì monitor cảnh báo |
| Container còn chạy nhưng hỏng (`unhealthy`) | monitor khởi động lại | 3 lần mỗi giờ, cách nhau 2 rồi 4 phút. Hết lượt thì dừng và báo quản trị viên |
| Worker chết khi đang phân tích | Job hết hạn giữ sau 60 giây, trở lại hàng đợi | 3 lần, sau đó lượt đó báo "Không phân tích được" |
| Engine treo quá 5 phút | Worker tự thoát để chạy lại | Tính vào 3 lần ở trên |
| ClamAV chưa sẵn sàng | Job ở lại hàng đợi, người dùng thấy "Đang chờ ClamAV sẵn sàng" | 20 lần, khoảng 18 phút. Sau đó phân tích bằng các engine còn lại và ghi rõ "Kiểm tra chưa đầy đủ" |
| Máy chủ email lỗi | Email nằm lại trong database, gateway gửi lại. Việc phân tích không bị ảnh hưởng | 5 lần trong khoảng 80 phút. Sau đó monitor cảnh báo |
| Mất database | Website báo lỗi tạm thời, worker chờ rồi tiếp tục | Không giới hạn |
| Mất Valkey | Website và phân tích vẫn chạy, bộ đếm chuyển về bộ nhớ từng tiến trình | |

Dịch vụ do bạn dừng bằng `bs stop` sẽ không tự chạy lại, kể cả sau khi khởi động lại máy. Bật lại bằng `bs up -d`.

### Cảnh báo

Trang **Quản trị > Giám sát** hiện CPU, RAM, ổ đĩa, thời gian chạy, từng dịch vụ, ClamAV, worker, hàng đợi, lượt lỗi, độ trễ API và lịch sử sự kiện.

Để nhận qua email, điền `SMTP_USER` và `ALERT_EMAIL` trong `.env.production`, ghi mật khẩu ứng dụng vào `secrets/smtp_password`, rồi chạy:

```bash
bs up -d --force-recreate backend gateway monitor
```

Khi có SMTP, hệ thống cũng gửi báo cáo phân tích tới email của người tải file.

Một máy đã tắt không thể tự báo là nó tắt. Hãy dùng thêm một dịch vụ kiểm tra từ bên ngoài, trỏ vào `https://ten-mien/healthz`.

## 9. Sao lưu và khôi phục

Dịch vụ `backup` tạo một bản mỗi ngày trong `backups/`, giữ 14 ngày. Mỗi bản có database, file cách ly, báo cáo và mã kiểm tra. Mỗi bản đều được đọc thử trước khi tính là thành công. File đang chờ phân tích không nằm trong bản sao lưu.

```bash
bs exec backup sh /backup.sh now      # tạo ngay một bản
sudo ls backups                       # xem các bản
sudo sh deploy/restore.sh 20261230_020000
```

`restore.sh` kiểm tra bản sao, hỏi lại, sao lưu trạng thái hiện tại, rồi mới ghi đè. Website ngừng trong lúc khôi phục.

**Bản sao lưu nằm cùng máy sẽ mất theo máy.** Mỗi ngày kéo về một máy khác, ví dụ đặt trong cron của máy đó:

```bash
rsync -a --rsync-path='sudo rsync' nguoidung@ten-mien:/opt/banksecure/backups/ ~/banksecure-backups/
```

Bản sao chứa dữ liệu khách hàng, nên ổ đĩa ở máy nhận cần được mã hóa. Mỗi quý nên thử khôi phục một lần trên máy khác.

Dựng lại từ đầu trên máy mới: làm mục 3 đến 5, chép lại `secrets/` cũ **trước** lần `bs up` đầu tiên, chép bản sao vào `backups/`, rồi chạy `restore.sh`.

## 10. Cập nhật phiên bản

```bash
bs exec backup sh /backup.sh now
sudo git pull
sudo sed -i '/^APP_VERSION=/d' .env.production
echo "APP_VERSION=$(git rev-parse --short HEAD)" | sudo tee -a .env.production
bs up -d --build
bs ps
```

Website ngừng vài giây khi backend được tạo lại, file đang chờ vẫn ở trong hàng đợi. Quay về bản trước: `sudo git checkout MÃ_CŨ`, đặt lại `APP_VERSION=MÃ_CŨ`, rồi `bs up -d`.

Mỗi tháng cập nhật image nền:

```bash
bs pull --ignore-buildable && bs build --pull && bs up -d
sudo docker image prune -f
```

`postgres:17-alpine` chỉ nhận bản vá của phiên bản 17. Không đổi số 17 thành 18 trực tiếp, vì dữ liệu phải chuyển bằng bản sao lưu.

## 11. abuse.ch và VirusTotal

Cả hai **mặc định tắt**, không có dữ liệu nào rời máy chủ. Trước khi bật abuse.ch cần có đủ ba điều:

1. Quyền sử dụng phù hợp. Khóa miễn phí chỉ dành cho mục đích phi thương mại. Dịch vụ có thu phí cần thỏa thuận riêng với abuse.ch.
2. Chính sách quyền riêng tư nói rõ dữ liệu nào được gửi đi.
3. Đã thử trên staging. Phần này trong dự án mới được kiểm thử bằng câu trả lời giả lập, chưa gọi máy chủ thật.

Bật tra mã băm trên MalwareBazaar: ghi khóa vào `secrets/abusech_auth_key`. Gửi thêm URL, tên miền, IP tìm thấy trong file: đặt `ABUSECH_SEND_IOCS=1`. Rồi `bs up -d --force-recreate backend gateway`.

VirusTotal bản miễn phí cũng không được dùng cho sản phẩm thương mại.

## 12. Mở rộng khi có thêm khách hàng

Trang Giám sát cho biết khi nào cần. Làm theo thứ tự, mỗi bước chỉ khi bước trước không đủ:

1. File chờ lâu: tăng `WORKER_COUNT` rồi `bs up -d`. Các worker không lấy trùng file. ClamAV dùng chung nên không tốn thêm RAM cho chữ ký.
2. Độ trễ API cao: tăng `WEB_WORKERS`.
3. Hết CPU hoặc RAM: nâng cấp VPS.
4. Cần an toàn dữ liệu cao hơn: chuyển PostgreSQL sang dịch vụ quản lý sẵn, đổi `DATABASE_URL`.
5. Cần nhiều máy: chuyển `/data` sang kho lưu trữ đối tượng. Bước này phải sửa mã, vì hiện backend và worker dùng chung một thư mục.

## 13. Xử lý sự cố

| Hiện tượng | Kiểm tra |
|---|---|
| Trình duyệt báo chứng chỉ không tin cậy | `bs logs certbot`. Thường do DNS chưa trỏ đúng hoặc cổng 80 bị chặn. Sửa xong chạy `bs restart certbot`. Let's Encrypt giới hạn số lần xin, đừng thử liên tục |
| `clamav` liên tục chạy lại | `bs logs clamav`. Thiếu RAM thì tăng `CLAMAV_MEMORY` hoặc RAM của VPS |
| File chờ mãi | Trang Giám sát, rồi `bs logs --tail 50 worker` |
| Không nhận được email kết quả | `bs logs --tail 30 gateway` |
| Chữ ký quá 3 ngày | `bs logs --tail 30 freshclam` |
| Trang Giám sát báo bộ giám sát không chạy | `bs logs --tail 50 monitor docker-proxy valkey` |
| Ổ đĩa đầy | `sudo docker system df`, rồi giảm `BACKUP_KEEP_DAYS`. Nhật ký đã giới hạn 50 MB mỗi dịch vụ |

Dòng `Clamd was NOT notified` trong nhật ký của freshclam là bình thường: hai dịch vụ chạy riêng, clamd tự kiểm tra chữ ký mới mỗi 10 phút.

## 14. Môi trường phát triển và staging

| | Phát triển | Staging | Production |
|---|---|---|---|
| Chạy | `python server.py` | `docker-compose.prod.yml` cùng `docker-compose.staging.yml` | `docker-compose.prod.yml` |
| Cấu hình | `.env` | `.env.staging` | `.env.production` và `secrets/` |
| Database | SQLite | PostgreSQL | PostgreSQL |
| Phân tích | Ngay khi tải lên | Hàng đợi và worker | Hàng đợi và worker |
| ClamAV | `docker-compose.clamav.yml` | Trong mạng nội bộ | Trong mạng nội bộ |

Trên máy phát triển, đặt `ANALYSIS_MODE=queue` và chạy thêm `python worker.py` để thử hàng đợi mà không cần Docker.

Staging trên máy cá nhân nên dùng một bản sao riêng của thư mục dự án để có `secrets/` riêng. Chạy `setup.sh` ở đó, chép `.env.production` thành `.env.staging`, rồi sửa ba dòng: `COMPOSE_PROJECT_NAME=banksecure-staging`, `COMPOSE_PROFILES=` (để trống) và `COMPOSE_FILE=docker-compose.prod.yml:docker-compose.staging.yml` (trên Windows dùng dấu `;`). Website ở `https://staging.localhost:18443` nếu đặt `DOMAIN=staging.localhost`.

## 15. Đã kiểm thử những gì

Ngày 30/12/2026, trên Docker Desktop. Kết quả từng sự cố nằm trong [kế hoạch kiểm thử](docs/04-van-hanh/TEST_PLAN.md#kiểm-thử-sự-cố-trên-staging).

**Chưa kiểm thử được**, vì cần VPS và tên miền thật: xin chứng chỉ Let's Encrypt, khởi động lại một VPS thật, gửi email qua SMTP thật, các lệnh ở mục 3 và 4, chép bản sao lưu sang máy khác (mục 9), cập nhật và quay về phiên bản cũ (mục 10), và tải lớn nhiều người dùng cùng lúc.

## 16. Hạn chế đã biết

- Một VPS là một điểm hỏng duy nhất. Máy hỏng thì ngừng dịch vụ cho đến khi dựng lại từ bản sao lưu.
- Worker không ra được Internet, nhưng vẫn dùng chung tài khoản database với website. Kẻ chiếm được worker vẫn đọc và sửa được dữ liệu. Tài khoản database riêng, ít quyền hơn cho worker là việc nên làm tiếp.
- Backend vẫn ra được Internet, vì nó gửi email khi người dùng bấm gửi báo cáo và gọi PayPal.
- Khóa PayPal và mật khẩu cũ vẫn nằm trong lịch sử Git. Phải thu hồi khóa trước khi mở website.
- File mẫu và báo cáo chưa được mã hóa riêng trên ổ đĩa.
