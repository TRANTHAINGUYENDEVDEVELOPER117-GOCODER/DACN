// Danh sách file cách ly, dùng chung cho hai cổng. Cần auth.js

const list = $('quarantine-list');
const filter = $('status-filter');
const STATUS = {
  quarantined: ['Đang cách ly', 'tag-warn'],
  restored: ['Đã khôi phục', 'tag-ok'],
  deleted: ['Đã xóa', '']
};
const role = document.body.dataset.role;
const scope = () => $('scope')?.value || document.body.dataset.scope;

function rowActions(file) {
  if (file.status !== 'quarantined') return '';
  const name = escapeHtml(file.original_filename);
  const restore = role === 'admin' || role === 'analyst'
    ? `<button type="button" class="button button-small" data-action="restore" data-id="${file.id}" data-name="${name}">Khôi phục</button>` : '';
  const remove = role === 'admin'
    ? `<button type="button" class="button button-small text-danger-link" data-action="delete" data-id="${file.id}" data-name="${name}">Xóa</button>` : '';
  return `<div class="actions" style="flex-wrap: nowrap; justify-content: flex-end">${restore}${remove}</div>`;
}

async function load() {
  try {
    const [{ statistics }, { files }] = await Promise.all([
      requestJson(`/api/quarantine/statistics?scope=${scope()}`),
      requestJson(`/api/quarantine/list?status=${filter.value}&limit=1000&scope=${scope()}`)
    ]);
    $('stat-quarantined').textContent = statistics.total_quarantined ?? 0;
    $('stat-restored').textContent = statistics.total_restored ?? 0;
    $('stat-deleted').textContent = statistics.total_deleted ?? 0;
    if (!files.length) {
      list.innerHTML = '<p class="empty">Không có file nào ở trạng thái này.</p>';
      return;
    }
    list.innerHTML = `<table class="data">
      <thead><tr><th>File</th><th>Trạng thái</th><th class="num">Điểm</th><th>Người thực hiện</th><th>Thời gian</th><th></th></tr></thead>
      <tbody>${files.map(f => `<tr>
        <td class="name">${escapeHtml(f.original_filename)}
          <div class="muted">${formatFileSize(f.file_size)}</div>
          <div class="muted mono" title="${escapeHtml(f.file_hash_sha256)}">SHA-256 ${escapeHtml((f.file_hash_sha256 || '').slice(0, 16))}...</div></td>
        <td><span class="tag ${STATUS[f.status]?.[1] ?? ''}">${escapeHtml(STATUS[f.status]?.[0] ?? f.status)}</span></td>
        <td class="num">${Number(f.threat_level) || 0}</td>
        <td>${escapeHtml(f.quarantined_by_username)}</td>
        <td class="nowrap">${formatDateTime(f.created_at, true)}</td>
        <td>${rowActions(f)}</td>
      </tr>`).join('')}</tbody></table>`;
  } catch (error) {
    list.innerHTML = `<p class="empty">Không tải được danh sách: ${escapeHtml(error.message)}</p>`;
  }
}

list.addEventListener('click', async event => {
  const button = event.target.closest('button[data-action]');
  if (!button) return;
  const { action, id, name } = button.dataset;
  const restoring = action === 'restore';
  const accepted = await confirmDialog(restoring
    ? { title: 'Khôi phục file', message: `Khôi phục "${name}"?\nFile này có thể gây hại nếu được mở.`, confirmText: 'Khôi phục' }
    : { title: 'Xóa vĩnh viễn', message: `Xóa "${name}" khỏi hệ thống?\nKhông thể hoàn tác thao tác này.`, confirmText: 'Xóa vĩnh viễn', danger: true });
  if (!accepted) return;
  button.disabled = true;
  try {
    const data = await requestJson(`/api/quarantine/${action}/${id}`, { method: restoring ? 'POST' : 'DELETE' });
    showToast(restoring ? `Đã khôi phục vào ${data.restored_path}` : `Đã xóa ${name}`);
  } catch (error) {
    showToast(error.message, 'error');
  }
  load();
});

filter.addEventListener('change', load);
$('scope')?.addEventListener('change', load);
load();
