const message = document.getElementById('message');
const button = document.getElementById('loginBtn');

function showMessage(text, ok = false) {
  message.textContent = text;
  message.classList.toggle('notice-ok', ok);
  message.classList.remove('d-none');
}

if (new URLSearchParams(location.search).has('registered')) {
  showMessage('Đã tạo tài khoản. Bạn có thể đăng nhập.', true);
}

document.getElementById('loginForm').addEventListener('submit', async event => {
  event.preventDefault();
  message.classList.add('d-none');
  button.disabled = true;
  button.textContent = 'Đang đăng nhập...';
  try {
    const response = await fetch('/api/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        username: document.getElementById('username').value,
        password: document.getElementById('password').value
      })
    });
    const data = await response.json();
    if (response.ok && data.success) {
      location.href = '/';
      return;
    }
    showMessage(data.message || 'Đăng nhập không thành công.');
  } catch (error) {
    showMessage('Không kết nối được máy chủ. Vui lòng thử lại.');
  }
  button.disabled = false;
  button.textContent = 'Đăng nhập';
});
