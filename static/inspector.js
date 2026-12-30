// Minh họa ở trang đăng nhập và đăng ký: một đoạn file được đọc từng dòng, chỉ dấu tìm thấy sáng lên.
// Nội dung là ví dụ cố định, dùng tên miền và IP dành riêng cho tài liệu.
(() => {
  const host = document.getElementById('inspector');
  if (!host) return;

  const PARTS = [
    ['\0\x01cfg\0url='], ['http://tai-ve.example/a.bin', 'URL'],
    ['\0\0host='], ['203.0.113.24', 'Địa chỉ IP'],
    ['\0\0key='], ['HKCU\\Software\\Demo\\Run', 'Khóa registry'], ['\0\0\0end']
  ];
  const PER_ROW = 10, STEP = 380, HOLD = 4200;

  const bytes = PARTS.flatMap(([text, kind], part) => [...text].map(char => ({ char, part, hit: !!kind })));
  const rowCount = Math.ceil(bytes.length / PER_ROW);
  const make = (tag, className, text = '') => Object.assign(document.createElement(tag), { className, textContent: text });

  const dump = make('div', 'dump');
  const rows = [], marks = {};
  for (let r = 0; r < rowCount; r++) {
    const row = make('div', 'dump-row');
    const hex = make('span', 'dump-hex'), text = make('span', 'dump-text');
    for (const byte of bytes.slice(r * PER_ROW, (r + 1) * PER_ROW)) {
      const code = byte.char.charCodeAt(0);
      const pair = [make('i', '', code.toString(16).padStart(2, '0').toUpperCase()), make('i', '', code < 32 ? '.' : byte.char)];
      if (byte.hit) (marks[byte.part] ??= []).push(...pair);
      hex.append(pair[0]);
      text.append(pair[1]);
    }
    row.append(make('span', 'dump-offset', (r * PER_ROW).toString(16).padStart(4, '0').toUpperCase()), hex, text);
    rows.push(row);
    dump.append(row);
  }
  const line = make('div', 'dump-line');
  dump.append(line);

  // Mỗi chỉ dấu hiện ra khi dòng chứa byte cuối của nó đã được đọc
  const list = make('dl', 'found');
  const finds = PARTS.flatMap(([text, kind], part) => {
    if (!kind) return [];
    const item = make('div', '');
    item.append(make('dt', '', kind), make('dd', '', text));
    list.append(item);
    return [{ row: Math.floor(bytes.findLastIndex(byte => byte.part === part) / PER_ROW), nodes: [...marks[part], item] }];
  });
  host.append(dump, list);

  let position = 0, timer;
  function show(count) {
    rows.forEach((row, i) => row.classList.toggle('read', i < count));
    for (const find of finds) find.nodes.forEach(node => node.classList.toggle('hit', find.row < count));
    line.style.transform = `translateY(${rows[Math.min(count, rowCount - 1)].offsetTop}px)`;
    line.classList.toggle('done', count >= rowCount);
  }
  function step() {
    show(position);
    const finished = position >= rowCount;
    position = finished ? 0 : position + 1;
    timer = setTimeout(step, finished ? HOLD : STEP);
  }
  function restart() {
    clearTimeout(timer);
    if (document.documentElement.dataset.motion === 'on' && !document.hidden) step();
    else show(rowCount);
  }
  new MutationObserver(restart).observe(document.documentElement, { attributeFilter: ['data-motion'] });
  document.addEventListener('visibilitychange', restart);
  restart();
})();
