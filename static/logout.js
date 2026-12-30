fetch('/api/logout', { method: 'POST' }).finally(() => {
  localStorage.clear();
  sessionStorage.clear();
  location.href = '/login';
});
