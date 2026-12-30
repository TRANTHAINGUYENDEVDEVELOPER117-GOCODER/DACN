// Hàm dùng chung: thông báo, hộp thoại, tài khoản và quản lý người dùng

// Bản cũ lưu tài khoản kèm mật khẩu trong trình duyệt, xóa đi
localStorage.removeItem('users');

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
    location.href = '/login';
    throw new Error('Phiên đăng nhập đã hết hạn');
  }
  const data = await response.json().catch(() => ({}));
  if (response.status === 403) throw new Error('Bạn không có quyền thực hiện thao tác này');
  if (!response.ok || data.success === false) throw new Error(data.error || 'Máy chủ gặp lỗi, vui lòng thử lại');
  return data;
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
async function loadCurrentUser() {
  const user = await (await fetch('/api/check-auth')).json();
  if (!user.authenticated) {
    location.href = '/login';
    return;
  }
  document.getElementById('displayUsername').textContent = user.username;
  document.getElementById('displayRole').textContent = ROLE_NAMES[user.role] || user.role;
  document.getElementById('displayEmail').textContent = user.email || 'Chưa có email';
  document.getElementById('adminMenuContainer').classList.toggle('d-none', user.role !== 'admin');
  document.getElementById('userDropdownContainer').classList.remove('d-none');
}

async function logout() {
  await fetch('/api/logout', { method: 'POST' }).catch(() => {});
  location.href = '/login';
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
    await requestJson('/api/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        username: value('username'), email: value('email'),
        password: value('password'), full_name: value('fullName')
      })
    });
    location.href = '/login?registered=1';
  } catch (error) {
    fail(error.message);
  }
}

// ----- Quản lý người dùng (admin) -----
async function showUserManagement() {
  let dialog = document.getElementById('userManagement');
  if (!dialog) {
    dialog = document.createElement('dialog');
    dialog.id = 'userManagement';
    dialog.className = 'wide';
    dialog.innerHTML = `
      <div class="panel-head"><h2>Quản lý người dùng</h2><button type="button" class="button button-small" data-close>Đóng</button></div>
      <div class="table-wrap" data-list></div>`;
    dialog.querySelector('[data-close]').addEventListener('click', () => dialog.close());
    document.body.appendChild(dialog);
  }
  await renderUsers(dialog);
  if (!dialog.open) dialog.showModal();
}

async function renderUsers(dialog) {
  const list = dialog.querySelector('[data-list]');
  try {
    const { users } = await requestJson('/api/users');
    list.innerHTML = `<table class="data">
      <thead><tr><th>Tên đăng nhập</th><th>Họ tên</th><th>Email</th><th>Vai trò</th><th></th></tr></thead>
      <tbody>${users.map(u => `<tr>
        <td>${escapeHtml(u.username)}</td>
        <td>${escapeHtml(u.full_name)}</td>
        <td class="name">${escapeHtml(u.email)}</td>
        <td><select class="input select-small" aria-label="Vai trò của ${escapeHtml(u.username)}" data-current="${escapeHtml(u.role)}" onchange="changeUserRole(this, ${u.id})">
          ${Object.entries(ROLE_NAMES).map(([role, name]) => `<option value="${role}"${role === u.role ? ' selected' : ''}>${name}</option>`).join('')}
        </select></td>
        <td class="num"><button type="button" class="button button-small text-danger-link" data-name="${escapeHtml(u.username)}" onclick="deleteUser(this, ${u.id})">Xóa</button></td>
      </tr>`).join('')}</tbody></table>`;
  } catch (error) {
    list.innerHTML = `<p class="empty">${escapeHtml(error.message)}</p>`;
  }
}

async function changeUserRole(select, userId) {
  try {
    await requestJson(`/api/users/${userId}/role`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ role: select.value })
    });
    select.dataset.current = select.value;
    showToast('Đã cập nhật vai trò');
  } catch (error) {
    select.value = select.dataset.current;
    showToast(error.message, 'error');
  }
}

async function deleteUser(button, userId) {
  const name = button.dataset.name;
  if (!await confirmDialog({
    title: 'Xóa người dùng', message: `Xóa tài khoản "${name}"?\nKhông thể hoàn tác thao tác này.`,
    confirmText: 'Xóa tài khoản', danger: true
  })) return;
  try {
    await requestJson(`/delete_user/${userId}`, { method: 'DELETE' });
    showToast(`Đã xóa tài khoản ${name}`);
  } catch (error) {
    showToast(error.message, 'error');
  }
  renderUsers(document.getElementById('userManagement'));
}

document.addEventListener('DOMContentLoaded', () => {
  if (document.getElementById('userDropdownContainer')) loadCurrentUser();
  document.getElementById('registerForm')?.addEventListener('submit', handleRegister);
});
