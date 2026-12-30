// Số liệu tổng quan, tính từ lịch sử phân tích thật

const VERDICTS = [
  { key: 'danger', name: 'Nguy hiểm', test: s => s > 50 },
  { key: 'warn', name: 'Cần xem xét', test: s => s > 20 },
  { key: 'low', name: 'Rủi ro thấp', test: s => s > 0 },
  { key: 'clean', name: 'Không phát hiện dấu hiệu', test: s => s === 0 },
  { key: 'unknown', name: 'Không rõ', test: () => true }
];
const MONTHS_SHOWN = 12;
const swatch = verdict => `<i style="background: var(--chart-${verdict.key})"></i>`;

let months = [];

function countVerdicts(logs) {
  const counts = VERDICTS.map(() => 0);
  for (const log of logs) counts[VERDICTS.findIndex(v => v.test(log.analysisResult?.threat_level))]++;
  return counts;
}

// Số chạy từ giá trị đang hiện đến giá trị mới
function countTo(element, target) {
  const from = Number(element.textContent) || 0;
  if (document.documentElement.dataset.motion !== 'on' || document.hidden || from === target) {
    element.textContent = target;
    return;
  }
  const start = performance.now();
  const step = now => {
    const progress = Math.min((now - start) / 900, 1);
    element.textContent = Math.round(from + (target - from) * (1 - (1 - progress) ** 3));
    if (progress < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

function renderOverview(logs) {
  const counts = countVerdicts(logs);
  const el = id => document.getElementById(id);
  el('overview').classList.remove('d-none');
  countTo(el('total-all'), logs.length);
  countTo(el('total-danger'), counts[0]);
  el('total-latest').textContent = formatDateTime(logs[0].createdAt, true).split(' ').pop();
  requestJson('/api/quarantine/statistics')
    .then(({ statistics }) => countTo(el('total-quarantined'), statistics.total_quarantined ?? 0))
    .catch(() => { el('total-quarantined').textContent = 'Không rõ'; });

  const present = VERDICTS.map((v, i) => ({ ...v, count: counts[i] })).filter(v => v.count);
  const percent = n => `${(n / logs.length * 100).toLocaleString('vi-VN', { maximumFractionDigits: 0 })}%`;
  el('breakdown').innerHTML = `
    <div class="split" aria-hidden="true">${present.map(v => `<span title="${v.name}: ${v.count}" style="flex: ${v.count}; background: var(--chart-${v.key})"></span>`).join('')}</div>
    <ul class="legend breakdown">${present.map(v => `<li>${swatch(v)}${v.name}<strong>${v.count}</strong><span>${percent(v.count)}</span></li>`).join('')}</ul>`;

  // Gộp theo tháng, giờ địa phương
  const groups = new Map();
  for (const log of logs) {
    const date = new Date(`${log.createdAt.replace(' ', 'T')}Z`);
    const key = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`;
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(log);
  }
  months = [...groups].sort(([a], [b]) => a.localeCompare(b)).slice(-MONTHS_SHOWN).map(([key, items]) => ({
    label: `${key.slice(5)}/${key.slice(0, 4)}`, total: items.length, counts: countVerdicts(items)
  }));
  el('monthly-range').textContent = 'Chỉ gồm tháng có phân tích';
  drawMonthly();
}

function niceStep(max) {
  const power = 10 ** Math.floor(Math.log10(max / 4 || 1));
  return Math.max(1, [1, 2, 5, 10].map(n => n * power).find(n => n * 4 >= max));
}

function drawMonthly() {
  const box = document.getElementById('monthly');
  if (!months.length || !box.clientWidth) return;
  const width = box.clientWidth - 40, height = 230, left = 30, bottom = 26, top = 18;
  const max = Math.max(...months.map(m => m.total));
  const step = niceStep(max);
  const scaleMax = Math.ceil(max / step) * step;
  const y = value => height - bottom - value / scaleMax * (height - bottom - top);
  const slot = (width - left) / months.length;
  const bar = Math.min(24, slot * 0.6);
  const used = VERDICTS.map((v, i) => ({ ...v, i })).filter(v => months.some(m => m.counts[v.i]));

  let svg = '';
  for (let value = 0; value <= scaleMax; value += step) {
    svg += `<line class="grid" x1="${left}" x2="${width}" y1="${y(value)}" y2="${y(value)}"/><text x="${left - 8}" y="${y(value) + 4}" text-anchor="end">${value}</text>`;
  }
  months.forEach((month, index) => {
    const center = left + slot * (index + 0.5), x = center - bar / 2;
    let sum = 0;
    const parts = used.filter(v => month.counts[v.i]);
    parts.forEach((v, n) => {
      const base = y(sum) - (n ? 2 : 0);
      sum += month.counts[v.i];
      const end = Math.min(y(sum), base - 1);
      const r = n === parts.length - 1 ? Math.min(4, base - end) : 0;
      svg += `<path fill="var(--chart-${v.key})" style="transform-origin: 0 ${y(0)}px; animation-delay: ${index * 60}ms" d="M${x} ${base}V${end + r}q0 ${-r} ${r} ${-r}h${bar - 2 * r}q${r} 0 ${r} ${r}V${base}z"/>`;
    });
    svg += `<text x="${center}" y="${y(sum) - 6}" text-anchor="middle">${month.total}</text>`;
    // Bỏ bớt nhãn khi cột quá hẹp
    if ((months.length - 1 - index) % Math.ceil(52 / slot) === 0) svg += `<text x="${center}" y="${height - 6}" text-anchor="middle">${month.label}</text>`;
    svg += `<rect class="hit" tabindex="0" role="img" aria-label="${month.label}: ${month.total} lần phân tích" data-index="${index}" x="${left + slot * index}" y="${top}" width="${slot}" height="${height - bottom - top}"/>`;
  });

  box.innerHTML = `
    <div class="key">${used.map(v => `<span>${swatch(v)} ${v.name}</span>`).join('')}</div>
    <div class="plot"><svg height="${height}" viewBox="0 0 ${width} ${height}">${svg}</svg><div class="tip d-none"></div></div>
    <details class="as-table"><summary>Xem dạng bảng</summary><div class="table-wrap"><table class="data">
      <thead><tr><th>Tháng</th>${used.map(v => `<th class="num">${v.name}</th>`).join('')}<th class="num">Tổng</th></tr></thead>
      <tbody>${months.map(m => `<tr><td>${m.label}</td>${used.map(v => `<td class="num">${m.counts[v.i]}</td>`).join('')}<td class="num">${m.total}</td></tr>`).join('')}</tbody>
    </table></div></details>`;

  const tip = box.querySelector('.tip');
  const showTip = event => {
    const index = event.target.dataset?.index;
    if (index === undefined) return;
    const month = months[index];
    tip.innerHTML = `<strong>Tháng ${month.label}</strong><ul class="legend">${used.filter(v => month.counts[v.i]).map(v => `<li>${swatch(v)}${v.name}<b>${month.counts[v.i]}</b></li>`).join('')}</ul>`;
    tip.classList.remove('d-none');
    const right = left + slot * (Number(index) + 1) + 6;
    const before = left + slot * index - tip.offsetWidth - 6;
    tip.style.left = `${right + tip.offsetWidth <= width ? right : Math.max(0, before)}px`;
  };
  const hideTip = () => tip.classList.add('d-none');
  const plot = box.querySelector('.plot');
  plot.addEventListener('pointerover', showTip);
  plot.addEventListener('focusin', showTip);
  plot.addEventListener('pointerleave', hideTip);
  plot.addEventListener('focusout', hideTip);
}

let drawnWidth = 0;
new ResizeObserver(([entry]) => {
  if (Math.abs(entry.contentRect.width - drawnWidth) < 1) return;
  drawnWidth = entry.contentRect.width;
  drawMonthly();
}).observe(document.getElementById('monthly'));
