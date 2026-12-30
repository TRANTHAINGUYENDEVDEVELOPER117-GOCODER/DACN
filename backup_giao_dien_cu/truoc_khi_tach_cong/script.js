// Trang phân tích file. Dùng các hàm chung trong auth.js

const $ = id => document.getElementById(id);
const MAX_SIZE = 10 * 1024 * 1024;
const HISTORY_LIMIT = 10;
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

let selectedFile = null;
let analysisId = null;
let reportName = null;
let quarantined = false;

// ----- Chọn file -----
function show(section) {
  $('upload-area').classList.toggle('d-none', section !== 'empty');
  $('selected-file').classList.toggle('d-none', section !== 'chosen');
  $('busy').classList.toggle('d-none', section !== 'busy');
  document.body.classList.toggle('analyzing', section === 'busy');
}

function selectFile(file) {
  if (!file) return;
  if (file.size > MAX_SIZE) {
    showToast('File vượt quá 10 MB', 'error');
    return;
  }
  selectedFile = file;
  $('file-name').textContent = file.name;
  $('file-size').textContent = formatFileSize(file.size);
  show('chosen');
}

function reset() {
  selectedFile = null;
  $('file-input').value = '';
  $('result-section').classList.add('d-none');
  show('empty');
}

$('upload-area').addEventListener('click', () => $('file-input').click());
$('file-input').addEventListener('change', event => selectFile(event.target.files[0]));
$('remove-file').addEventListener('click', reset);
$('new-scan-btn').addEventListener('click', () => { reset(); window.scrollTo({ top: 0 }); });
for (const type of ['dragover', 'dragleave', 'drop']) {
  $('upload-section').addEventListener(type, event => {
    event.preventDefault();
    $('upload-area').classList.toggle('over', type === 'dragover');
    if (type === 'drop' && $('busy').classList.contains('d-none')) selectFile(event.dataTransfer.files[0]);
  });
}

// ----- Phân tích -----
async function analyzeFile(file) {
  $('busy-name').textContent = file.name;
  $('result-section').classList.add('d-none');
  show('busy');
  const form = new FormData();
  form.append('file', file);
  try {
    const data = await requestJson('/api/create-order', { method: 'POST', body: form });
    analysisId = data.analysis_id;
    renderResult(file.name, data.analysis_result);
    loadHistory();
  } catch (error) {
    showToast(`Không phân tích được file: ${error.message}`, 'error');
  }
  show('chosen');
}

function assess(score) {
  if (score > 50) return ['Nguy hiểm', 'danger', 'File có nhiều dấu hiệu của mã độc. Không mở file này.'];
  if (score > 20) return ['Cần xem xét', 'warn', 'File có dấu hiệu đáng ngờ. Kiểm tra nguồn gốc trước khi mở.'];
  if (score > 0) return ['Rủi ro thấp', 'ok', 'Chỉ có vài dấu hiệu nhỏ, cũng thường gặp ở file bình thường.'];
  return ['Không phát hiện dấu hiệu', 'ok', 'Không tìm thấy mẫu mã độc nào đã biết. Kết quả này không bảo đảm file an toàn tuyệt đối.'];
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
      return `<tr>
        <td><span class="tag ${style}">${escapeHtml(name)}</span></td>
        <td class="name">${escapeHtml(indicator || t.description || t.type)}</td>
        <td class="mono">${escapeHtml(match || '')}</td>
        <td class="num">${escapeHtml(t.line ?? '')}</td>
      </tr>`;
    }).join('')}</tbody></table></div>`;
}

function renderIndicators(iocs) {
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
    const rest = values.length > 10 ? `<br><span class="muted">và ${values.length - 10} mục khác trong báo cáo</span>` : '';
    return `<dt>${name}</dt><dd class="mono">${values.slice(0, 10).map(escapeHtml).join('<br>')}${rest}</dd>`;
  }).join('')}</dl>`;
}

function describeVirusTotal(vt) {
  if (!vt || vt.demo_mode) return 'Chưa cấu hình API key, không tính vào điểm';
  if (vt.error) return 'Không tra cứu được';
  if (!vt.found) return 'Chưa có dữ liệu về file này';
  return `${vt.stats?.malicious ?? 0}/${vt.total_engines ?? 0} công cụ cảnh báo`;
}

function renderResult(name, result) {
  const score = Math.round(result.threat_level);
  const [label, level, advice] = assess(score);
  const details = result.details;
  reportName = result.pdf_report?.filename || null;
  $('download-btn').disabled = !reportName;
  setQuarantined(Boolean(result.quarantine?.success));
  $('result-body').innerHTML = `
    <div class="verdict">
      <div class="ring level-${level}" role="img" aria-label="${score} trên 100 điểm">
        <svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="44"/>${score ? `<circle class="ring-value" cx="50" cy="50" r="44" pathLength="100" stroke-dasharray="${score} 100"/>` : ''}</svg>
        <div>${score}<small>trên 100</small></div>
      </div>
      <div class="verdict-text"><h2 class="level-${level}">${label}</h2><p>${advice}${quarantined ? ' File đã được tự động cách ly.' : ''}</p></div>
    </div>
    <div class="panel-body">
      <div class="block"><h3>Dấu hiệu phát hiện</h3>${renderFindings(details.sandbox_analysis.detected_threats)}</div>
      <div class="block"><h3>Chỉ dấu trích xuất</h3>${renderIndicators(result.iocs || {})}</div>
      <div class="block"><h3>Thông tin file</h3>
        <dl class="facts">
          <dt>Tên file</dt><dd>${escapeHtml(name)}</dd>
          <dt>Loại file</dt><dd>${escapeHtml(details.file_type)}</dd>
          <dt>Dung lượng</dt><dd>${formatFileSize(details.file_size)}</dd>
          <dt>SHA-256</dt><dd class="mono">${escapeHtml(result.file_hashes?.sha256 || '')}</dd>
          <dt>VirusTotal</dt><dd>${describeVirusTotal(result.virustotal)}</dd>
        </dl>
      </div>
    </div>`;
  $('result-section').classList.remove('d-none');
  $('result-section').scrollIntoView({ block: 'start' });
}

// ----- Cách ly và báo cáo -----
function setQuarantined(value) {
  quarantined = value;
  $('quarantine-btn').textContent = value ? 'Xem file cách ly' : 'Cách ly file';
}

$('analyze-btn').addEventListener('click', () => selectedFile && analyzeFile(selectedFile));

$('quarantine-btn').addEventListener('click', async () => {
  if (quarantined) {
    location.href = '/quarantine.html';
    return;
  }
  if (!await confirmDialog({
    title: 'Cách ly file',
    message: 'Bản đã tải lên máy chủ sẽ được nén kèm mật khẩu và chuyển vào khu vực cách ly. File gốc trên máy bạn không thay đổi.',
    confirmText: 'Cách ly'
  })) return;
  $('quarantine-btn').disabled = true;
  try {
    await requestJson('/api/quarantine/auto', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ analysis_id: analysisId })
    });
    setQuarantined(true);
    showToast('Đã cách ly file');
  } catch (error) {
    showToast(error.message, 'error');
  }
  $('quarantine-btn').disabled = false;
});

$('download-btn').addEventListener('click', () => {
  if (reportName) location.href = `/api/download-pdf/${encodeURIComponent(reportName)}`;
});

// ----- Lịch sử -----
async function loadHistory() {
  try {
    const { logs } = await requestJson('/api/analysis/logs');
    if (!logs.length) {
      $('history-list').innerHTML = '<p class="empty">Chưa có lần phân tích nào.</p>';
      return;
    }
    renderOverview(logs);
    const scoreOf = log => log.analysisResult?.threat_level;
    $('history-summary').textContent = logs.length > HISTORY_LIMIT ? `${HISTORY_LIMIT} lần mới nhất` : '';
    $('history-list').innerHTML = `<table class="data">
      <thead><tr><th>File</th><th>Đánh giá</th><th class="num">Điểm</th><th>Người thực hiện</th><th>Thời gian</th></tr></thead>
      <tbody>${logs.slice(0, HISTORY_LIMIT).map(log => {
        const score = scoreOf(log);
        const known = typeof score === 'number';
        const [label, level] = known ? assess(score) : ['Không rõ', ''];
        return `<tr>
          <td class="name">${escapeHtml(log.fileName)}</td>
          <td><span class="tag ${level && `tag-${level}`}">${label}</span></td>
          <td class="num">${known ? Math.round(score) : ''}</td>
          <td>${escapeHtml(log.username)}</td>
          <td class="nowrap">${formatDateTime(log.createdAt, true)}</td>
        </tr>`;
      }).join('')}</tbody></table>`;
  } catch (error) {
    $('history-list').innerHTML = `<p class="empty">Không tải được lịch sử: ${escapeHtml(error.message)}</p>`;
  }
}

loadHistory();
