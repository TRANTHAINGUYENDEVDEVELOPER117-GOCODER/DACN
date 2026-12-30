// Bảng nhật ký của cổng quản trị. Cần auth.js

const ACTION_NAMES = {
  LOGIN: 'Đăng nhập',
  LOGOUT: 'Đăng xuất',
  FILE_ANALYSIS: 'Phân tích file',
  REPORT_GENERATION: 'Tạo báo cáo',
  EMAIL_REPORT_SENT: 'Gửi báo cáo qua email',
  QUARANTINE_AUTO: 'Tự động cách ly',
  QUARANTINE_MANUAL: 'Cách ly thủ công',
  QUARANTINE_RESTORE: 'Khôi phục file',
  QUARANTINE_DELETE: 'Xóa file cách ly',
  USER_MANAGEMENT: 'Quản lý người dùng',
  USER_UPDATE_EMAIL: 'Đổi email'
};

function auditTable(logs) {
  if (!logs.length) return '<p class="empty">Không có hoạt động nào.</p>';
  return `<table class="data">
    <thead><tr><th>Thời gian</th><th>Người dùng</th><th>Hành động</th><th>Chi tiết</th><th>Địa chỉ IP</th><th>Kết quả</th></tr></thead>
    <tbody>${logs.map(log => `<tr>
      <td class="nowrap">${formatDateTime(log.created_at, true)}</td>
      <td>${escapeHtml(log.username)}</td>
      <td class="nowrap">${escapeHtml(ACTION_NAMES[log.action_type] || log.action_type)}</td>
      <td class="name muted">${escapeHtml(log.action_description)}</td>
      <td class="mono nowrap">${escapeHtml(log.ip_address)}</td>
      <td><span class="tag ${log.status === 'SUCCESS' ? 'tag-ok' : 'tag-danger'}">${log.status === 'SUCCESS' ? 'Thành công' : 'Thất bại'}</span></td>
    </tr>`).join('')}</tbody></table>`;
}
