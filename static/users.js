// Trang quản lý người dùng của cổng quản trị. Cần auth.js

const ownId = Number(document.body.dataset.user);
const roleOptions = selected => Object.entries(ROLE_NAMES)
  .map(([role, name]) => `<option value="${role}"${role === selected ? ' selected' : ''}>${name}</option>`).join('');
let users = [];

$('role').insertAdjacentHTML('beforeend', roleOptions());
$('u-role').innerHTML = roleOptions('viewer');

function render() {
  const query = $('search').value.trim().toLowerCase();
  const shown = users.filter(u => (!$('role').value || u.role === $('role').value)
    && `${u.username}\n${u.full_name}\n${u.email}`.toLowerCase().includes(query));
  $('count').textContent = `${shown.length} tài khoản`;
  if (!shown.length) {
    $('users').innerHTML = '<p class="empty">Không có tài khoản nào khớp.</p>';
    return;
  }
  $('users').innerHTML = `<table class="data">
    <thead><tr><th>Tài khoản</th><th>Vai trò</th><th class="num d-none d-lg-table-cell">Phân tích</th><th class="d-none d-lg-table-cell">Đăng nhập cuối</th><th></th></tr></thead>
    <tbody>${shown.map(u => `<tr>
      <td class="name">${escapeHtml(u.full_name)}<div class="muted">${escapeHtml(u.username)}</div><div class="muted">${escapeHtml(u.email)}</div>${u.locked ? '<span class="tag tag-warn">Chưa có mật khẩu</span>' : ''}</td>
      <td>${u.id === ownId ? ROLE_NAMES[u.role]
        : `<select class="input select-small" style="min-width: 160px" data-id="${u.id}" aria-label="Vai trò của ${escapeHtml(u.username)}">${roleOptions(u.role)}</select>`}</td>
      <td class="num d-none d-lg-table-cell">${u.analyses}</td>
      <td class="nowrap d-none d-lg-table-cell">${formatDateTime(u.last_login, true) || '<span class="muted">Chưa ghi nhận</span>'}</td>
      <td class="num">${u.id === ownId ? '<span class="muted">Bạn</span>'
        : `<div class="actions" style="gap: 0.5rem; justify-content: flex-end">
          <button type="button" class="button button-small" data-reset="${u.id}">Cấp mật khẩu</button>
          <button type="button" class="button button-small text-danger-link" data-delete="${u.id}">Xóa</button></div>`}</td>
    </tr>`).join('')}</tbody></table>`;
}

async function load() {
  try {
    ({ users } = await requestJson('/api/users'));
    render();
  } catch (error) {
    $('users').innerHTML = `<p class="empty">Không tải được danh sách: ${escapeHtml(error.message)}</p>`;
  }
}

$('users').addEventListener('change', async ({ target }) => {
  const user = users.find(u => u.id === Number(target.dataset.id));
  if (!user) return;
  const accepted = target.value !== 'admin' || await confirmDialog({
    title: 'Cấp quyền quản trị', message: `"${user.username}" sẽ quản lý được mọi tài khoản và dữ liệu.`, confirmText: 'Cấp quyền'
  });
  if (accepted) {
    try {
      await postJson(`/api/users/${user.id}/role`, { role: target.value });
      showToast(`Đã đổi vai trò của ${user.username}`);
    } catch (error) {
      showToast(error.message, 'error');
    }
  }
  load();
});

$('users').addEventListener('click', async ({ target }) => {
  const user = users.find(u => u.id === Number(target.dataset.delete));
  if (!user || !await confirmDialog({
    title: 'Xóa người dùng', message: `Xóa tài khoản "${user.username}"?\nKhông thể hoàn tác. Lịch sử phân tích của người này vẫn được giữ.`,
    confirmText: 'Xóa tài khoản', danger: true
  })) return;
  try {
    await requestJson(`/delete_user/${user.id}`, { method: 'DELETE' });
    showToast(`Đã xóa tài khoản ${user.username}`);
  } catch (error) {
    showToast(error.message, 'error');
  }
  load();
});

$('users').addEventListener('click', async ({ target }) => {
  const user = users.find(u => u.id === Number(target.dataset.reset));
  if (!user || !await confirmDialog({
    title: 'Cấp lại mật khẩu',
    message: `Tạo mật khẩu mới cho "${user.username}"? Mật khẩu cũ sẽ hết hiệu lực ngay.`, confirmText: 'Tạo mật khẩu mới'
  })) return;
  try {
    const { username, password } = await postJson(`/api/users/${user.id}/password`, {});
    $('reset-username').textContent = username;
    $('reset-password').value = password;
    $('reset-dialog').showModal();
    $('reset-password').select();
  } catch (error) {
    showToast(error.message, 'error');
  }
  load();
});
$('copy-password').addEventListener('click', async () => {
  $('reset-password').select();
  try {
    await navigator.clipboard.writeText($('reset-password').value);
    showToast('Đã sao chép mật khẩu');
  } catch {
    showToast('Trình duyệt không cho sao chép. Hãy nhấn Ctrl+C.', 'error');
  }
});
$('reset-dialog').addEventListener('close', () => { $('reset-password').value = ''; });

$('add-user').addEventListener('click', () => $('user-dialog').showModal());
$('cancel-user').addEventListener('click', () => $('user-dialog').close());
$('user-form').addEventListener('submit', async event => {
  event.preventDefault();
  try {
    await postJson('/api/register', {
      full_name: $('u-name').value, username: $('u-username').value, email: $('u-email').value,
      password: $('u-password').value, role: $('u-role').value
    });
    $('user-dialog').close();
    event.target.reset();
    showToast('Đã thêm người dùng');
    load();
  } catch (error) {
    showToast(error.message, 'error');
  }
});
for (const id of ['search', 'role']) $(id).addEventListener('input', render);
load();
