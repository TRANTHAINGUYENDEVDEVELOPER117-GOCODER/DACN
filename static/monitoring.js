// Trang giám sát của quản trị viên. Cần auth.js

const tag = (level, text) => `<span class="tag ${level && `tag-${level}`}">${escapeHtml(text)}</span>`;
const number = value => value.toLocaleString('vi-VN', { maximumFractionDigits: 1 });
const empty = text => `<p class="empty">${text}</p>`;
const facts = rows => `<dl class="facts">${rows.map(([name, value]) => `<dt>${name}</dt><dd>${value}</dd>`).join('')}</dl>`;
const milliseconds = value => value === null ? 'Chưa có' : value >= 1000 ? `${number(value / 1000)} giây` : `${value} ms`;
// Đo theo khoảng nên con số là cận trên của khoảng
const upTo = value => value === null ? 'chưa có' : `dưới ${milliseconds(value)}`;

function duration(seconds) {
  const days = Math.floor(seconds / 86400), hours = Math.floor(seconds % 86400 / 3600), minutes = Math.floor(seconds % 3600 / 60);
  if (days) return `${days} ngày ${hours} giờ`;
  if (hours) return `${hours} giờ ${minutes} phút`;
  return minutes ? `${minutes} phút` : `${Math.max(0, Math.floor(seconds))} giây`;
}

const SERVICE_STATES = {
  healthy: ['ok', 'Khỏe'], unhealthy: ['danger', 'Không khỏe'], starting: ['warn', 'Đang khởi động'], none: ['ok', 'Đang chạy']
};
const LEVELS = { info: ['', 'Thông tin'], warning: ['warn', 'Cảnh báo'], critical: ['danger', 'Nghiêm trọng'] };

function problems(m) {
  const list = (m.monitor?.alerts || []).map(a => `${a.service}: ${a.message}`);
  if (m.clamav.state !== 'ready' && !list.some(p => p.startsWith('clamav'))) list.push(`ClamAV: ${m.clamav.note}`);
  if (m.shared === 'down') list.push('Valkey không trả lời, số liệu bên dưới có thể thiếu');
  else if (m.shared === 'off' && m.mode === 'queue') list.push('Chưa cấu hình Valkey (REDIS_URL), nên không thấy được worker và bộ giám sát');
  else if (m.mode === 'queue') {
    if (!m.workers.length) list.push('Không có worker nào hoạt động, file mới sẽ nằm chờ trong hàng đợi');
    if (!m.monitor) list.push('Bộ giám sát không chạy, dịch vụ bị treo sẽ không tự phục hồi');
  }
  return list;
}

function renderHealth(m) {
  const list = problems(m);
  $('health').className = `panel health ${list.length ? 'health-bad' : 'health-ok'}`;
  $('health').innerHTML = list.length
    ? `<h2>${list.length} vấn đề cần xem</h2><ul>${list.map(p => `<li>${escapeHtml(p)}</li>`).join('')}</ul>`
    : `<h2>${m.mode === 'queue' ? 'Mọi dịch vụ đang hoạt động' : 'Hệ thống đang hoạt động'}</h2>`;
}

function renderMeters({ host: h, queue }) {
  const meter = (name, percent, note, warn) => `<div><strong>${number(percent)}%</strong><span>${name}</span>
    <div class="meter ${percent > warn ? 'meter-bad' : ''}" role="img" aria-label="${name} ${number(percent)}%"><i style="width: ${Math.min(100, percent)}%"></i></div><small>${note}</small></div>`;
  $('meters').innerHTML = meter('CPU', h.cpu, `${h.cores} nhân`, 90)
    + meter('RAM', h.memory_used / h.memory_total * 100, `${formatFileSize(h.memory_used)} / ${formatFileSize(h.memory_total)}`, 92)
    + meter('Ổ đĩa', h.disk_used / h.disk_total * 100, `còn ${formatFileSize(h.disk_total - h.disk_used)}`, 85)
    + `<div><strong>${queue.queued}</strong><span>File đang chờ</span><small>${queue.running} đang phân tích</small></div>`
    + `<div><strong>${queue.failed_24h}</strong><span>Lượt lỗi trong 24 giờ</span><small>${queue.done_24h} lượt xong</small></div>`
    + `<div><strong class="text-value">${duration(h.uptime)}</strong><span>Máy chủ đã chạy</span></div>`;
}

function renderClamav({ clamav: c }) {
  $('clamav-state').innerHTML = c.state !== 'ready' ? tag('danger', 'Không sẵn sàng')
    : !c.data_version ? tag('danger', 'Chưa có chữ ký') : c.stale ? tag('warn', 'Chữ ký cũ') : tag('ok', 'Sẵn sàng');
  $('clamav').innerHTML = c.state !== 'ready' ? `<p>${escapeHtml(c.note)}</p>` : facts([
    ['Phiên bản engine', escapeHtml(c.version)],
    ['Phiên bản chữ ký', escapeHtml(c.data_version || 'Chưa có')],
    ['Ngày của bộ chữ ký', c.data_date ? new Date(c.data_date).toLocaleDateString('vi-VN') : 'Không rõ']
  ]);
}

function renderQueue(m) {
  const q = m.queue;
  $('queue').innerHTML = m.mode === 'inline'
    ? '<p>Đang ở chế độ phát triển: file được phân tích ngay khi tải lên, không qua hàng đợi.</p>'
    : facts([
      ['Đang chờ', q.queued], ['Trong đó chờ ClamAV', q.waiting_clamav], ['Đang phân tích', q.running],
      ['Chờ lâu nhất', q.oldest ? duration(m.now - Date.parse(`${q.oldest.replace(' ', 'T')}Z`) / 1000) : 'Không có'],
      ['Email chờ gửi', m.emails.waiting], ['Email gửi lỗi trong 24 giờ', m.emails.failed_24h]
    ]);
  $('workers').innerHTML = m.workers.length ? `<table class="data">
    <thead><tr><th>Worker</th><th>Trạng thái</th><th class="num">Xong</th><th class="num">Lỗi</th></tr></thead>
    <tbody>${m.workers.map(w => `<tr><td>${escapeHtml(w.name)}<div class="muted">Chạy được ${duration(m.now - w.started)}</div></td>
      <td>${w.job ? `${tag('ok', 'Đang phân tích')}<div class="muted">Lượt ${w.job}, ${duration(w.busy_seconds)}</div>` : tag('', 'Đang rảnh')}</td>
      <td class="num">${w.finished}</td><td class="num">${w.failed}</td></tr>`).join('')}</tbody></table>`
    : empty(m.mode === 'inline' ? 'Không dùng worker ở chế độ phát triển.' : m.shared === 'off' ? 'Cần Valkey để xem trạng thái worker.' : 'Không có worker nào hoạt động.');
}

function renderServices({ monitor, now }) {
  if (!monitor) {
    $('services').innerHTML = empty('Bộ giám sát không chạy, nên chưa có trạng thái từng dịch vụ.');
    return;
  }
  const rows = monitor.services.map(s => {
    const [level, text] = s.state === 'running' ? SERVICE_STATES[s.health] || ['', s.health] : ['danger', s.state === 'restarting' ? 'Đang chạy lại' : 'Đã dừng'];
    const started = duration(now - Date.parse(`${s.started_at}Z`) / 1000);
    const notes = [s.state === 'running' && `Chạy được ${started}`, s.restarts && `Docker chạy lại ${s.restarts} lần`,
      s.recoveries && `tự phục hồi ${s.recoveries}/${monitor.max_recoveries} lần trong giờ qua`].filter(Boolean);
    return `<tr><td>${escapeHtml(s.service)}<div class="muted">${notes.join(', ')}</div></td><td class="num">${tag(level, text)}</td></tr>`;
  });
  rows.push(`<tr><td>Sao lưu gần nhất<div class="muted">${monitor.last_backup ? `${duration(now - monitor.last_backup)} trước` : 'Chưa có bản nào'}</div></td><td class="num">${tag(monitor.last_backup && now - monitor.last_backup < 93600 ? 'ok' : 'warn', monitor.last_backup ? 'Đã có' : 'Chưa có')}</td></tr>`);
  rows.push(`<tr><td>Cảnh báo qua email<div class="muted">Cần tài khoản SMTP và ALERT_EMAIL</div></td><td class="num">${tag(monitor.email ? 'ok' : '', monitor.email ? 'Đang bật' : 'Chưa cấu hình')}</td></tr>`);
  $('services').innerHTML = `<table class="data"><tbody>${rows.join('')}</tbody></table>`;
}

function renderTables({ queue, events, mode }) {
  $('failures').innerHTML = queue.failures.length ? `<table class="data">
    <thead><tr><th>File</th><th>Người tải lên</th><th>Lý do</th><th>Thời gian</th><th></th></tr></thead>
    <tbody>${queue.failures.map(f => `<tr><td class="name"><a class="row-link" href="/admin/analyses/${f.analysis_id}">${escapeHtml(f.file_name || `Lượt ${f.analysis_id}`)}</a></td>
      <td>${escapeHtml(f.username || 'Tài khoản đã xóa')}</td><td>${escapeHtml(f.note)}</td><td class="nowrap">${formatDateTime(f.finished_at, true)}</td>
      <td class="num">${mode === 'queue' ? `<button type="button" class="button" data-retry="${f.id}">Chạy lại</button>` : ''}</td></tr>`).join('')}</tbody></table>`
    : empty('Không có lượt nào bị lỗi.');
  $('events').innerHTML = events.length ? `<table class="data">
    <thead><tr><th>Mức</th><th>Dịch vụ</th><th>Nội dung</th><th>Thời gian</th></tr></thead>
    <tbody>${events.map(e => `<tr><td>${tag(...(LEVELS[e.level] || ['', e.level]))}</td><td>${escapeHtml(e.service)}</td><td>${escapeHtml(e.message)}</td>
      <td class="nowrap">${formatDateTime(e.created_at, true)}</td></tr>`).join('')}</tbody></table>`
    : empty('Chưa có sự kiện nào.');
}

// ----- Biểu đồ độ trễ: 95% yêu cầu trong mỗi phút nhanh hơn giá trị này -----
let latency = null;
const clock = at => new Date(at * 1000).toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' });

function drawLatency() {
  const box = $('latency');
  if (!latency) return;
  const { minutes, recent } = latency;
  $('latency-now').textContent = recent.count
    ? `15 phút qua: ${recent.count} yêu cầu, một nửa ${upTo(recent.p50)}, 95% ${upTo(recent.p95)}, ${recent.failed} lỗi máy chủ` : '';
  const used = minutes.filter(m => m.count);
  if (!used.length) {
    box.innerHTML = empty('Chưa có yêu cầu nào trong 60 phút qua.');
    return;
  }
  if (!box.clientWidth || box.contains(document.activeElement) || box.querySelector('.tip:not(.d-none)')) return;
  const open = box.querySelector('details')?.open;
  const width = box.clientWidth - 40, height = 200, left = 52, bottom = 24, top = 10;
  const max = Math.max(...used.map(m => m.p95)), slot = (width - left) / minutes.length;
  const y = v => height - bottom - v / max * (height - bottom - top), x = i => left + slot * (i + 0.5);
  let svg = [0, max / 2, max].map(v => `<line class="grid" x1="${left}" x2="${width}" y1="${y(v)}" y2="${y(v)}"/><text x="${left - 8}" y="${y(v) + 4}" text-anchor="end">${v >= 1000 ? `${number(v / 1000)} s` : `${number(v)} ms`}</text>`).join('');
  // Phút không có yêu cầu thì ngắt đường, không nối qua
  let path = '';
  minutes.forEach((m, i) => { if (m.count) path += `${i && minutes[i - 1].count ? 'L' : 'M'}${x(i)} ${y(m.p95)}`; });
  svg += `<path class="line" d="${path}"/>`;
  minutes.forEach((m, i) => {
    const alone = m.count && !minutes[i - 1]?.count && !minutes[i + 1]?.count;
    if (alone) svg += `<circle class="dot" cx="${x(i)}" cy="${y(m.p95)}" r="4"/>`;
    if (i % 15 === 14) svg += `<text x="${x(i)}" y="${height - 6}" text-anchor="middle">${clock(m.at)}</text>`;
    if (m.count) svg += `<rect class="hit" role="img" aria-label="${clock(m.at)}: 95% ${upTo(m.p95)}, ${m.count} yêu cầu" data-index="${i}" x="${left + slot * i}" y="${top}" width="${slot}" height="${height - bottom - top}"/>`;
  });
  box.innerHTML = `<div class="plot"><svg height="${height}" viewBox="0 0 ${width} ${height}">${svg}</svg><div class="tip d-none"></div></div>
    <details class="as-table"${open ? ' open' : ''}><summary>Xem dạng bảng</summary><div class="table-wrap"><table class="data">
      <thead><tr><th>Phút</th><th class="num">95% yêu cầu</th><th class="num">Yêu cầu</th><th class="num">Lỗi máy chủ</th></tr></thead>
      <tbody>${used.slice().reverse().map(m => `<tr><td>${clock(m.at)}</td><td class="num">${upTo(m.p95)}</td><td class="num">${m.count}</td><td class="num">${m.failed}</td></tr>`).join('')}</tbody></table></div></details>`;
  const tip = box.querySelector('.tip'), plot = box.querySelector('.plot');
  plot.addEventListener('pointerover', event => {
    const index = event.target.dataset?.index;
    if (index === undefined) return;
    const m = minutes[index];
    tip.innerHTML = `<strong>${clock(m.at)}</strong><div>95% yêu cầu ${upTo(m.p95)}</div><div>${m.count} yêu cầu, ${m.failed} lỗi</div>`;
    tip.classList.remove('d-none');
    const right = x(Number(index)) + 10;
    tip.style.left = `${right + tip.offsetWidth <= width ? right : Math.max(0, x(Number(index)) - tip.offsetWidth - 10)}px`;
  });
  plot.addEventListener('pointerleave', () => tip.classList.add('d-none'));
}

// ----- Tải và làm mới -----
async function refresh() {
  try {
    const { monitoring: m } = await requestJson('/api/admin/monitoring');
    renderHealth(m);
    renderMeters(m);
    renderClamav(m);
    renderQueue(m);
    renderServices(m);
    if (!$('failures').contains(document.activeElement)) renderTables(m);
    latency = m.latency;
    drawLatency();
  } catch (error) {
    $('health').className = 'panel health health-bad';
    $('health').innerHTML = `<h2>Không tải được số liệu</h2><p>${escapeHtml(error.message)}. Các số bên dưới là của lần tải trước.</p>`;
  }
}

$('failures').addEventListener('click', async event => {
  const id = event.target.dataset.retry;
  if (!id) return;
  event.target.disabled = true;
  try {
    await postJson(`/api/admin/jobs/${id}/retry`, {});
    showToast('Đã đưa lại vào hàng đợi');
  } catch (error) {
    showToast(error.message, 'error');
  }
  event.target.blur();
  refresh();
});

let drawnWidth = 0;
new ResizeObserver(([entry]) => {
  if (Math.abs(entry.contentRect.width - drawnWidth) < 1) return;
  drawnWidth = entry.contentRect.width;
  drawLatency();
}).observe($('latency'));
refresh();
setInterval(() => document.hidden || refresh(), 10000);
