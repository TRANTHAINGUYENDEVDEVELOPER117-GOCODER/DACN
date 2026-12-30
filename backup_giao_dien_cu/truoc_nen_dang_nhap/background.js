// Nền chuyển động: các byte của một file đang được quét.
// Gắn vào mọi phần tử có thuộc tính data-field. Khi body có lớp "analyzing", vệt quét chạy nhanh hơn.
(() => {
  const root = document.documentElement;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const moving = () => (localStorage.getItem('motion') || (reduced.matches ? 'off' : 'on')) === 'on';
  root.dataset.motion = moving() ? 'on' : 'off';

  const CELL_W = 36, CELL_H = 28, FRAME = 1000 / 30;
  const hex = () => Math.floor(Math.random() * 256).toString(16).padStart(2, '0').toUpperCase();
  // Byte không được vẽ dưới các phần chữ này để chữ luôn dễ đọc
  const TEXT = '.page-head h1, .page-head p, .auth-aside h2, .auth-aside li, .auth-aside button, .auth-single .brand, .auth-single .auth-foot';
  const GLOWS = [
    { color: '64, 132, 214', x: 0.2, y: 0.3, size: 0.55, speed: 0.00021 },
    { color: '38, 166, 154', x: 0.75, y: 0.65, size: 0.5, speed: 0.00016 },
    { color: '92, 98, 214', x: 0.55, y: 0.1, size: 0.45, speed: 0.00027 }
  ];

  function createField(host) {
    const canvas = document.createElement('canvas');
    canvas.setAttribute('aria-hidden', 'true');
    host.prepend(canvas);
    const ctx = canvas.getContext('2d');
    const base = document.createElement('canvas');
    let width, height, cols, rows, cells = [], hidden = new Set(), scan = 0, visible = true;
    const pointer = { x: -999, y: -999 };

    function drawBaseCell(baseCtx, c, r) {
      baseCtx.clearRect(c * CELL_W, r * CELL_H, CELL_W, CELL_H);
      if (!hidden.has(r * cols + c)) baseCtx.fillText(cells[r * cols + c], c * CELL_W + 8, r * CELL_H + 19);
    }

    function findHiddenCells() {
      hidden = new Set();
      const origin = canvas.getBoundingClientRect();
      for (const element of document.querySelectorAll(TEXT)) {
        const range = document.createRange();
        range.selectNodeContents(element);
        for (const box of range.getClientRects()) {
          const left = Math.floor((box.left - origin.left - 14) / CELL_W), right = Math.floor((box.right - origin.left + 10) / CELL_W);
          const top = Math.floor((box.top - origin.top - 6) / CELL_H), bottom = Math.floor((box.bottom - origin.top + 4) / CELL_H);
          for (let r = Math.max(0, top); r <= Math.min(rows - 1, bottom); r++) {
            for (let c = Math.max(0, left); c <= Math.min(cols - 1, right); c++) hidden.add(r * cols + c);
          }
        }
      }
    }

    function resize() {
      const ratio = Math.min(devicePixelRatio || 1, 2);
      width = host.clientWidth;
      height = host.clientHeight;
      if (!width || !height) return;
      for (const target of [canvas, base]) {
        target.width = width * ratio;
        target.height = height * ratio;
        const context = target.getContext('2d');
        context.scale(ratio, ratio);
        context.font = '13px ui-monospace, "Cascadia Mono", Consolas, monospace';
      }
      cols = Math.ceil(width / CELL_W);
      rows = Math.ceil(height / CELL_H);
      if (cells.length !== cols * rows) cells = Array.from({ length: cols * rows }, hex);
      findHiddenCells();
      const baseCtx = base.getContext('2d');
      baseCtx.fillStyle = 'rgba(170, 200, 235, 0.13)';
      for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) drawBaseCell(baseCtx, c, r);
      draw(performance.now(), 0);
    }

    function draw(time, elapsed) {
      ctx.clearRect(0, 0, width, height);
      for (const glow of GLOWS) {
        const x = (glow.x + Math.sin(time * glow.speed) * 0.2) * width;
        const y = (glow.y + Math.cos(time * glow.speed * 1.3) * 0.3) * height;
        const radius = Math.max(width, height) * glow.size;
        const gradient = ctx.createRadialGradient(x, y, 0, x, y, radius);
        gradient.addColorStop(0, `rgba(${glow.color}, 0.38)`);
        gradient.addColorStop(1, `rgba(${glow.color}, 0)`);
        ctx.fillStyle = gradient;
        ctx.fillRect(0, 0, width, height);
      }

      // Vài byte đổi giá trị mỗi khung hình
      const baseCtx = base.getContext('2d');
      if (elapsed) for (let i = 0; i < 4; i++) {
        const c = Math.floor(Math.random() * cols), r = Math.floor(Math.random() * rows);
        cells[r * cols + c] = hex();
        drawBaseCell(baseCtx, c, r);
      }
      ctx.drawImage(base, 0, 0, width, height);

      // Vệt quét chéo và vùng quanh con trỏ làm byte sáng lên
      const span = width + height + 500;
      scan = (scan + elapsed * (document.body.classList.contains('analyzing') ? 0.9 : 0.2)) % span;
      const head = elapsed || moving() ? scan : span * 0.5;
      for (let r = 0; r < rows; r++) {
        for (let c = 0; c < cols; c++) {
          if (hidden.has(r * cols + c)) continue;
          const x = c * CELL_W, y = r * CELL_H;
          const behind = head - (x + y);
          let light = behind > 0 && behind < 420 ? (1 - behind / 420) * 0.75 : 0;
          const near = 1 - Math.hypot(x + 16 - pointer.x, y + 14 - pointer.y) / 150;
          light = Math.max(light, near * 0.9);
          if (light < 0.04) continue;
          ctx.fillStyle = `rgba(150, 215, 255, ${light})`;
          ctx.fillText(cells[r * cols + c], x + 8, y + 19);
        }
      }
    }

    // Nghe trên cửa sổ vì nội dung trang nằm đè lên nền
    addEventListener('pointermove', event => {
      const box = canvas.getBoundingClientRect();
      pointer.x = event.clientX - box.left;
      pointer.y = event.clientY - box.top;
    }, { passive: true });
    new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; }).observe(host);
    new ResizeObserver(resize).observe(host);
    // Đo lại khi phông chữ đã tải và hiệu ứng xuất hiện đã xong
    document.fonts.ready.then(() => setTimeout(resize, 700));
    return (time, elapsed) => { if (visible && width && height) draw(time, elapsed); };
  }

  document.addEventListener('DOMContentLoaded', () => {
    const fields = [...document.querySelectorAll('[data-field]')].map(createField);
    let last = 0, running = false;

    function frame(time) {
      if (!moving() || document.hidden) { running = false; return; }
      if (time - last >= FRAME) {
        const elapsed = Math.min(time - last, 100);
        fields.forEach(draw => draw(time, elapsed));
        last = time;
      }
      requestAnimationFrame(frame);
    }
    function start() {
      if (running || !moving() || document.hidden) return;
      running = true;
      last = performance.now();
      requestAnimationFrame(frame);
    }

    const button = document.getElementById('motion-toggle');
    function update() {
      root.dataset.motion = moving() ? 'on' : 'off';
      if (button) button.textContent = moving() ? 'Tắt chuyển động' : 'Bật chuyển động';
      start();
    }
    button?.addEventListener('click', () => {
      localStorage.setItem('motion', moving() ? 'off' : 'on');
      update();
    });
    document.addEventListener('visibilitychange', start);
    reduced.addEventListener('change', update);
    update();
  });
})();
