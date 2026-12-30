// Hàm dùng chung: gọi API, thông báo, hộp thoại và tài khoản

// Bản cũ lưu tài khoản kèm mật khẩu trong trình duyệt, xóa đi
localStorage.removeItem('users');

const $ = id => document.getElementById(id);
const ROLE_NAMES = { admin: 'Quản trị viên', analyst: 'Chuyên viên phân tích', viewer: 'Người xem' };

function escapeHtml(value) {
  const div = document.createElement('div');
  div.textContent = value ?? '';
  return div.innerHTML.replace(/"/g, '&quot;');
}

function formatFileSize(bytes) {
  if (!bytes) return '0 B';
  const units = ['B', 'KB', 'MB', 'GB'];
  const i = Math.min(Math.floor(Math.log(bytes) / Math.log(1024)), units.length - 1);
  return `${(bytes / 1024 ** i).toLocaleString('vi-VN', { maximumFractionDigits: 1 })} ${units[i]}`;
}

// Thời gian trong database là UTC, không kèm múi giờ
function formatDateTime(value, isUtc = false) {
  if (!value) return '';
  const date = new Date(isUtc ? `${value.replace(' ', 'T')}Z` : value);
  return isNaN(date) ? escapeHtml(value) : date.toLocaleString('vi-VN', { dateStyle: 'short', timeStyle: 'short' });
}

// Gọi API, trả về JSON hoặc ném lỗi có nội dung đọc được
async function requestJson(url, options) {
  const response = await fetch(url, options);
  if (response.status === 401) {
    location.href = document.body.classList.contains('admin') ? '/admin/login' : '/login';
    throw new Error('Phiên đăng nhập đã hết hạn');
  }
  const data = await response.json().catch(() => ({}));
  if (response.status === 403) throw new Error('Bạn không có quyền thực hiện thao tác này');
  if (!response.ok || data.success === false) throw new Error(data.error || 'Máy chủ gặp lỗi, vui lòng thử lại');
  return data;
}

function postJson(url, body) {
  return requestJson(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
}

function showToast(message, type = 'info') {
  let box = document.getElementById('toasts');
  if (!box) {
    box = document.createElement('div');
    box.id = 'toasts';
    box.setAttribute('role', 'status');
    // popover giúp thông báo nằm trên cả hộp thoại đang mở
    box.popover = 'manual';
    document.body.appendChild(box);
  }
  const item = document.createElement('div');
  item.className = `toast-item ${type}`;
  item.textContent = message;
  box.appendChild(item);
  if (box.showPopover) {
    if (box.matches(':popover-open')) box.hidePopover();
    box.showPopover();
  }
  setTimeout(() => {
    item.remove();
    if (!box.children.length && box.hidePopover) box.hidePopover();
  }, 6000);
}

function confirmDialog({ title, message, confirmText = 'Đồng ý', danger = false }) {
  return new Promise(resolve => {
    const dialog = document.createElement('dialog');
    dialog.innerHTML = `
      <form method="dialog">
        <div class="panel-head"><h2>${escapeHtml(title)}</h2></div>
        <div class="panel-body"><p>${escapeHtml(message)}</p></div>
        <div class="dialog-actions">
          <button class="button" value="">Hủy</button>
          <button class="button ${danger ? 'button-danger' : 'button-primary'}" value="ok">${escapeHtml(confirmText)}</button>
        </div>
      </form>`;
    dialog.addEventListener('close', () => {
      dialog.remove();
      resolve(dialog.returnValue === 'ok');
    });
    document.body.appendChild(dialog);
    dialog.showModal();
  });
}

// ----- Tài khoản -----
async function logout() {
  await fetch('/api/logout', { method: 'POST' }).catch(() => {});
  location.href = document.body.classList.contains('admin') ? '/admin/login' : '/login';
}

async function handleRegister(event) {
  event.preventDefault();
  const value = id => document.getElementById(id).value;
  const message = document.getElementById('message');
  const fail = text => {
    message.textContent = text;
    message.classList.remove('d-none');
    message.scrollIntoView({ block: 'center' });
  };
  if (value('password') !== value('confirmPassword')) {
    fail('Hai mật khẩu không khớp.');
    return;
  }
  try {
    await postJson('/api/register', {
      username: value('username'), email: value('email'),
      password: value('password'), full_name: value('fullName')
    });
    location.href = '/login?registered=1';
  } catch (error) {
    fail(error.message);
  }
}

document.getElementById('registerForm')?.addEventListener('submit', handleRegister);
document.getElementById('logout')?.addEventListener('click', logout);
