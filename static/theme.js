// Chạy trong <head> để trang không nháy sáng khi đang dùng giao diện tối
(() => {
  const root = document.documentElement;
  const system = matchMedia('(prefers-color-scheme: dark)');
  const current = () => localStorage.getItem('theme') || (system.matches ? 'dark' : 'light');

  function apply() {
    root.dataset.theme = root.dataset.bsTheme = current();
    const button = document.getElementById('theme-toggle');
    if (button) button.textContent = current() === 'dark' ? 'Chuyển sang nền sáng' : 'Chuyển sang nền tối';
  }

  apply();
  system.addEventListener('change', apply);
  document.addEventListener('DOMContentLoaded', () => {
    apply();
    document.getElementById('theme-toggle')?.addEventListener('click', () => {
      localStorage.setItem('theme', current() === 'dark' ? 'light' : 'dark');
      apply();
    });
  });
})();
