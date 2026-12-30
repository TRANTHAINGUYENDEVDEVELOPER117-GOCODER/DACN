// Danh sách lượt phân tích, dùng chung cho hai cổng. Cần auth.js và results.js

const PAGE_SIZE = 20;
const scope = () => $('scope')?.value || document.body.dataset.scope;
let logs = [], page = 0;

$('verdict').insertAdjacentHTML('beforeend',
  ['Nguy hiểm', 'Cần xem xét', 'Rủi ro thấp', 'Chưa thấy dấu hiệu', 'Không phát hiện dấu hiệu', 'Đang chờ', 'Đang phân tích', 'Không phân tích được', 'Không rõ'].map(name => `<option>${name}</option>`).join(''));

function matches(log) {
  const query = $('search').value.trim().toLowerCase();
  const text = [log.fileName, scope() === 'all' && log.username, log.analysisResult?.file_hashes?.sha256].filter(Boolean).join('\n').toLowerCase();
  const days = Number($('period').value);
  return text.includes(query)
    && (!$('verdict').value || verdictOf(log)[1] === $('verdict').value)
    && (!days || Date.now() - new Date(`${log.createdAt.replace(' ', 'T')}Z`) <= days * 864e5);
}

function render() {
  const shown = logs.filter(matches);
  const pages = Math.max(1, Math.ceil(shown.length / PAGE_SIZE));
  page = Math.min(page, pages - 1);
  $('count').textContent = `${shown.length} lượt`;
  $('history-list').innerHTML = shown.length
    ? historyTable(shown.slice(page * PAGE_SIZE, (page + 1) * PAGE_SIZE), scope() === 'all')
    : `<p class="empty">${logs.length ? 'Không có lượt nào khớp bộ lọc.' : 'Chưa có lần phân tích nào.'}</p>`;
  $('pager').classList.toggle('d-none', pages === 1);
  $('page-info').textContent = `Trang ${page + 1} / ${pages}`;
  const [back, next] = $('pager').querySelectorAll('button');
  back.disabled = !page;
  next.disabled = page === pages - 1;
}

async function load() {
  try {
    ({ logs } = await requestJson(`/api/analysis/logs?scope=${scope()}`));
    render();
  } catch (error) {
    $('history-list').innerHTML = `<p class="empty">Không tải được lịch sử: ${escapeHtml(error.message)}</p>`;
  }
}

for (const id of ['search', 'verdict', 'period']) $(id).addEventListener('input', () => { page = 0; render(); });
$('scope')?.addEventListener('change', () => { page = 0; load(); });
$('pager').addEventListener('click', event => {
  if (!event.target.dataset.step) return;
  page += Number(event.target.dataset.step);
  render();
});
load();
