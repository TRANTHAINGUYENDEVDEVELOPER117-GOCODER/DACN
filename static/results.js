// Hiển thị kết quả phân tích, dùng chung cho hai cổng. Cần auth.js

const SEVERITY = {
  Critical: ['Nghiêm trọng', 'tag-danger', 0],
  High: ['Cao', 'tag-danger', 1],
  Medium: ['Trung bình', 'tag-warn', 2],
  Low: ['Thấp', '', 3]
};

// Chỉ dấu từ ioc_extractor.py có mô tả tiếng Anh dạng "lý do: giá trị"
const INDICATOR_NAMES = {
  'Suspicious IP': 'Địa chỉ IP thuộc dải độc hại',
  'Suspicious Domain': 'Tên miền đáng ngờ',
  'Suspicious URL': 'URL đáng ngờ',
  'Cryptocurrency Wallet': 'Địa chỉ ví tiền mã hóa',
  'Registry Persistence': 'Khóa registry dùng để tự khởi động'
};

function assess(score, partial) {
  if (score > 50) return ['Nguy hiểm', 'danger', 'File có nhiều dấu hiệu của mã độc. Không mở file này.'];
  if (score > 20) return ['Cần xem xét', 'warn', 'File có dấu hiệu đáng ngờ. Kiểm tra nguồn gốc trước khi mở.'];
  if (score > 0) return ['Rủi ro thấp', 'ok', 'Chỉ có vài dấu hiệu nhỏ, cũng thường gặp ở file bình thường.'];
  if (partial) return ['Chưa thấy dấu hiệu', 'unknown', 'Chưa tìm thấy mẫu mã độc nào, nhưng việc kiểm tra chưa đầy đủ nên chưa thể kết luận.'];
  return ['Không phát hiện dấu hiệu', 'ok', 'Không tìm thấy mẫu mã độc nào đã biết. Kết quả này không bảo đảm file an toàn tuyệt đối.'];
}

// Mã kỹ thuật MITRE ATT&CK, chỉ để tra cứu thêm
function attackLink(id) {
  if (!/^T\d{4}(\.\d{3})?$/.test(id || '')) return '';
  return `<a href="https://attack.mitre.org/techniques/${id.replace('.', '/')}/" target="_blank" rel="noopener noreferrer">ATT&amp;CK ${id}</a>`;
}

const ENGINE_STATUS = { ok: 'Đã chạy', error: 'Không chạy được', timeout: 'Quá thời gian', skipped: 'Không chạy' };

function renderEngines(engines) {
  return `<div class="table-wrap"><table class="data">
    <thead><tr><th>Engine</th><th>Kết quả</th><th class="num">Thời gian</th></tr></thead>
    <tbody>${engines.map(e => {
      const found = e.evidence.length;
      const style = found ? 'tag-warn' : e.status === 'ok' ? 'tag-ok' : ['error', 'timeout'].includes(e.status) ? 'tag-danger' : '';
      const label = found ? `${found} dấu hiệu` : ENGINE_STATUS[e.status] || e.status;
      const text = e.error || e.summary || (found ? '' : 'Không thấy dấu hiệu');
      const version = [e.engine_version, e.data_version].filter(Boolean).join(', ');
      return `<tr>
        <td class="name">${escapeHtml(e.label)}${version ? `<div class="muted">${escapeHtml(version)}</div>` : ''}</td>
        <td><span class="tag ${style}">${escapeHtml(label)}</span>${text ? `<div class="muted">${escapeHtml(text)}</div>` : ''}</td>
        <td class="num">${e.status === 'ok' ? `${e.duration_ms} ms` : ''}</td>
      </tr>`;
    }).join('')}</tbody></table></div>`;
}

function renderPe(pe) {
  const rows = pe.sections.slice(0, 20).map(s => `<tr><td class="mono">${escapeHtml(s.name)}</td><td class="num">${formatFileSize(s.size)}</td>
    <td class="num">${s.entropy.toFixed(2)}</td><td>${[s.write && 'Ghi', s.execute && 'Chạy'].filter(Boolean).join(', ') || 'Chỉ đọc'}</td></tr>`).join('');
  return `<dl class="facts">
      <dt>Loại</dt><dd>${escapeHtml(`${pe.kind} ${pe.machine}`)}</dd>
      <dt>Thời điểm biên dịch</dt><dd>${escapeHtml(pe.compiled.slice(0, 10))} <span class="muted">do file tự khai, có thể bị sửa</span></dd>
      <dt>Hàm import</dt><dd>${pe.imports}</dd>
      <dt>Dữ liệu nối thêm</dt><dd>${pe.overlay_size ? formatFileSize(pe.overlay_size) : 'Không có'}</dd>
      <dt>Chữ ký số</dt><dd>${pe.has_signature ? 'Có, chưa xác minh' : 'Không có trong file'}</dd>
      <dt>Imphash</dt><dd class="mono">${escapeHtml(pe.imphash || 'Không có')}</dd>
    </dl>
    <div class="table-wrap"><table class="data"><thead><tr><th>Section</th><th class="num">Dung lượng</th><th class="num">Entropy</th><th>Quyền</th></tr></thead><tbody>${rows}</tbody></table></div>`;
}

function renderFindings(threats) {
  if (!threats.length) return '<p class="muted">Không có dấu hiệu nào.</p>';
  const rows = [...threats].sort((a, b) => (SEVERITY[a.severity]?.[2] ?? 9) - (SEVERITY[b.severity]?.[2] ?? 9));
  return `<div class="table-wrap"><table class="data">
    <thead><tr><th>Mức độ</th><th>Dấu hiệu</th><th>Nội dung khớp</th><th class="num">Dòng</th></tr></thead>
    <tbody>${rows.map(t => {
      const [name, style] = SEVERITY[t.severity] || [t.severity, ''];
      const indicator = INDICATOR_NAMES[t.type];
      const match = indicator ? t.description.slice(t.description.lastIndexOf(': ') + 2) : t.pattern;
      const notes = [t.limitation && escapeHtml(t.limitation), t.engine && escapeHtml(t.type), attackLink(t.attack)].filter(Boolean);
      return `<tr>
        <td><span class="tag ${style}">${escapeHtml(name)}</span></td>
        <td class="name">${escapeHtml(indicator || t.description || t.type)}${notes.length ? `<div class="muted">${notes.join(' · ')}</div>` : ''}</td>
        <td class="mono">${escapeHtml(match || '')}</td>
        <td class="num">${escapeHtml(t.line ?? '')}</td>
      </tr>`;
    }).join('')}</tbody></table></div>`;
}

function renderIndicators(iocs, limit = 10) {
  const groups = [
    ['Địa chỉ IP', (iocs.ipv4 || []).map(x => x.ip)],
    ['Tên miền', (iocs.domains || []).map(x => x.domain)],
    ['URL', (iocs.urls || []).map(x => x.url)],
    ['Email', iocs.emails || []],
    ['Khóa registry', iocs.registry_keys || []],
    ['Địa chỉ ví', [...(iocs.crypto_wallets?.bitcoin || []), ...(iocs.crypto_wallets?.ethereum || [])]],
    ['Mã CVE', iocs.cve_ids || []]
  ].filter(([, values]) => values.length);
  if (!groups.length) return '<p class="muted">Không tìm thấy chỉ dấu nào.</p>';
  return `<dl class="facts">${groups.map(([name, values]) => {
    const rest = values.length > limit ? `<br><span class="muted">và ${values.length - limit} mục khác trong báo cáo</span>` : '';
    return `<dt>${name}</dt><dd class="mono">${values.slice(0, limit).map(escapeHtml).join('<br>')}${rest}</dd>`;
  }).join('')}</dl>`;
}

function describeVirusTotal(vt) {
  if (!vt || vt.demo_mode || vt.skipped) return 'Chưa bật, không tính vào điểm';
  if (vt.error) return 'Không tra cứu được';
  if (!vt.found) return 'Chưa có dữ liệu về file này';
  return `${vt.stats?.malicious ?? 0}/${vt.total_engines ?? 0} công cụ cảnh báo`;
}

const STATUS_NAMES = { queued: ['Đang chờ', ''], processing: ['Đang phân tích', ''], failed: ['Không phân tích được', 'danger'] };
const STATUS_NOTES = {
  queued: 'File đang chờ đến lượt phân tích. Trang này tự cập nhật khi có kết quả.',
  processing: 'Hệ thống đang phân tích file. Trang này tự cập nhật khi có kết quả.',
  failed: 'Chưa có kết luận nào về file này. Bạn có thể tải lên lại để thử lần nữa.'
};

function verdictOf(log) {
  const status = STATUS_NAMES[log.analysisResult?.status];
  if (status) return ['', ...status, ''];
  const score = log.analysisResult?.threat_level;
  const partial = log.analysisResult?.coverage?.status === 'partial';
  return typeof score === 'number' ? [Math.round(score), ...assess(score, partial)] : ['', 'Không rõ', '', ''];
}

function historyTable(logs, showUser = false) {
  const base = document.body.dataset.scope === 'all' ? '/admin/analyses' : '/history';
  return `<table class="data">
    <thead><tr><th>File</th><th>Đánh giá</th><th class="num">Điểm</th>${showUser ? '<th>Người thực hiện</th>' : ''}<th>Thời gian</th></tr></thead>
    <tbody>${logs.map(log => {
      const [score, label, level] = verdictOf(log);
      return `<tr>
        <td class="name"><a class="row-link" href="${base}/${log.id}">${escapeHtml(log.fileName)}</a></td>
        <td><span class="tag ${level && `tag-${level}`}">${label}</span></td>
        <td class="num">${score}</td>
        ${showUser ? `<td>${log.username ? escapeHtml(log.username) : '<span class="muted">Tài khoản đã xóa</span>'}</td>` : ''}
        <td class="nowrap">${formatDateTime(log.createdAt, true)}</td>
      </tr>`;
    }).join('')}</tbody></table>`;
}

function renderResult(id, name, result, canQuarantine) {
  const [score, label, level, advice] = verdictOf({ analysisResult: result });
  const details = result.details || {};
  const quarantined = Boolean(result.quarantine?.success);
  const report = result.pdf_report?.filename;
  const engines = result.engines || [];
  const pe = engines.find(e => e.engine === 'pe' && e.status === 'ok')?.facts;
  const failed = result.coverage?.failed || [];
  $('download-btn').classList.toggle('d-none', !report);
  if (report) $('download-btn').href = `/api/download-pdf/${encodeURIComponent(report)}`;
  $('quarantine-btn').classList.toggle('d-none', quarantined || !canQuarantine);
  $('quarantine-btn').onclick = () => quarantineFile(id);

  if (STATUS_NOTES[result.status]) {
    $('quarantine-btn').classList.add('d-none');
    $('download-btn').classList.add('d-none');
    $('result-body').innerHTML = `<div class="panel-body"><h2>${label}</h2><p id="job-note">${escapeHtml(result.error ? `${result.error}. ` : '')}${STATUS_NOTES[result.status]}</p>${result.status === 'failed' ? '' : '<div class="busy-bar"></div>'}</div>`;
    return;
  }
  if (score === '') {
    $('result-body').innerHTML = `<div class="panel-body"><p>Bản ghi cũ này không lưu kết quả chi tiết.</p><p class="muted">${escapeHtml(result.message)}</p></div>`;
    return;
  }
  $('result-body').innerHTML = `
    <div class="verdict">
      <div class="ring level-${level}" role="img" aria-label="${score} trên 100 điểm">
        <svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="44"/>${score ? `<circle class="ring-value" cx="50" cy="50" r="44" pathLength="100" stroke-dasharray="${score} 100"/>` : ''}</svg>
        <div>${score}<small>trên 100</small></div>
      </div>
      <div class="verdict-text"><h2 class="level-${level}">${label}</h2><p>${advice}${quarantined ? ' File đã được cách ly.' : ''}</p>${failed.length ? `<p class="muted">Kiểm tra chưa đầy đủ: ${failed.map(escapeHtml).join(', ')} không chạy được.</p>` : ''}</div>
    </div>
    <div class="panel-body">
      <div class="block"><h3>Dấu hiệu phát hiện</h3>${renderFindings(details.sandbox_analysis?.detected_threats || [])}</div>
      ${engines.length ? `<div class="block"><h3>Kết quả từng engine</h3>${renderEngines(engines)}</div>` : ''}
      ${pe ? `<div class="block"><h3>Cấu trúc file chạy</h3>${renderPe(pe)}</div>` : ''}
      <div class="block"><h3>Chỉ dấu trích xuất</h3>${renderIndicators(result.iocs || {})}</div>
      <div class="block"><h3>Thông tin file</h3>
        <dl class="facts">
          <dt>Tên file</dt><dd>${escapeHtml(name)}</dd>
          <dt>Loại file</dt><dd>${escapeHtml(details.file_type || 'Không rõ')}</dd>
          <dt>Dung lượng</dt><dd>${formatFileSize(details.file_size)}</dd>
          <dt>SHA-256</dt><dd class="mono">${escapeHtml(result.file_hashes?.sha256 || 'Không lưu')}</dd>
          <dt>VirusTotal</dt><dd>${describeVirusTotal(result.virustotal)}</dd>
        </dl>
      </div>
    </div>`;
}

// Chờ worker xử lý xong, báo đúng việc đang diễn ra. Mất mạng tạm thời thì hỏi lại
async function waitForResult(id, tell = text => { $('busy-note').textContent = text; }) {
  let errors = 0;
  for (let delay = 700; ; delay = Math.min(delay * 1.3, 4000)) {
    await new Promise(resolve => setTimeout(resolve, delay));
    let job;
    try {
      job = await requestJson(`/api/analysis/status/${id}`);
      errors = 0;
    } catch (error) {
      if (++errors > 10) throw error;
      tell('Chưa kết nối được máy chủ, đang thử lại...');
      continue;
    }
    if (job.status === 'completed' || job.status === 'failed') return job;
    if (job.status === 'processing') tell('Đang phân tích...');
    else if (job.note) tell(`${job.note}. File vẫn nằm trong hàng đợi.`);
    else tell(job.ahead ? `Còn ${job.ahead} file phía trước.` : 'Sắp đến lượt.');
  }
}

async function openAnalysis(id) {
  try {
    const { log } = await requestJson(`/api/analysis/logs/${id}`);
    if ($('file-title')) $('file-title').textContent = log.fileName;
    $('result-meta').textContent = `${log.username || 'Tài khoản đã xóa'}, ${formatDateTime(log.createdAt, true)}`;
    renderResult(log.id, log.fileName, log.analysisResult, log.sampleAvailable);
    if (['queued', 'processing'].includes(log.analysisResult.status)) {
      await waitForResult(id, text => { if ($('job-note')) $('job-note').textContent = text; });
      return openAnalysis(id);
    }
  } catch (error) {
    $('result-body').innerHTML = `<p class="empty">${escapeHtml(error.message)}</p>`;
  }
}

async function quarantineFile(id) {
  if (!await confirmDialog({
    title: 'Cách ly file',
    message: 'Bản đã tải lên máy chủ sẽ được nén kèm mật khẩu và chuyển vào khu vực cách ly. File gốc trên máy bạn không thay đổi.',
    confirmText: 'Cách ly'
  })) return;
  $('quarantine-btn').disabled = true;
  try {
    await postJson('/api/quarantine/auto', { analysis_id: id });
    showToast('Đã cách ly file');
    await openAnalysis(id);
  } catch (error) {
    showToast(error.message, 'error');
  }
  $('quarantine-btn').disabled = false;
}
