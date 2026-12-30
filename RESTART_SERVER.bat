@echo off
chcp 65001 >nul
echo ========================================
echo 🔄 KHỞI ĐỘNG LẠI SERVER
echo ========================================
echo.
echo 📌 Đang kiểm tra server cũ...
echo.

REM Kill all Python processes running server.py
for /f "tokens=2" %%a in ('tasklist ^| findstr python.exe') do (
    echo ⚠️  Đang dừng process: %%a
    taskkill /F /PID %%a >nul 2>&1
)

echo.
echo ✅ Đã dừng server cũ
echo.
echo 🚀 Đang khởi động server mới...
echo.
echo ========================================
echo.

REM Start new server
start "BankSecure Server" python server.py

timeout /t 3 >nul

echo.
echo ✅ SERVER ĐÃ KHỞI ĐỘNG!
echo.
echo 📍 Truy cập: http://localhost:8000
echo.
echo 🔒 Bây giờ mỗi lần đóng browser = phải đăng nhập lại!
echo.
echo ========================================
echo.
pause

