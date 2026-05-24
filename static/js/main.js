// LexPlus — Main JavaScript
// Alpine.js и HTMX обрабатываются через CDN

// Инициализация при загрузке документа
document.addEventListener('DOMContentLoaded', () => {

  // Автоматическое скрытие flash-сообщений через 4 секунды
  const messages = document.querySelectorAll('#messages > div');
  messages.forEach(msg => {
    setTimeout(() => {
      msg.style.transition = 'opacity .3s, transform .3s';
      msg.style.opacity = '0';
      msg.style.transform = 'translateX(16px)';
      setTimeout(() => msg.remove(), 300);
    }, 4000);
  });

  // Обработка HTMX ошибок
  document.body.addEventListener('htmx:responseError', (event) => {
    console.error('HTMX error:', event.detail);
  });

  // Подключение Service Worker для PWA
  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('/static/pwa/sw.js')
      .then(reg => console.log('SW зарегистрирован:', reg.scope))
      .catch(err => console.error('SW ошибка:', err));
  }
});
