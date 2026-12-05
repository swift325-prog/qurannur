/* Quran Nur — offline cache.
   Text, translations, tajweed and timings are cached; audio is always taken
   from the network so the cache does not fill up with hundreds of megabytes. */
const CACHE = 'qurannur-v55';
// При установке берём только лёгкое. Крупные файлы — текст Корана, перевод,
// таджвид — страница запрашивает сама при первом открытии, и обработчик ниже
// кладёт их в тот же кэш. Раньше они стояли здесь, и браузер качал их дважды:
// один раз для показа, другой для запаса. На медленной сети это и есть то
// самое «первая загрузка была долгой».
const SHELL = [
  './',
  'index.html',
  'manifest.webmanifest',
  'icon-192.png',
  'data/surahs.json',
  'fonts/ScheherazadeNew-Regular.woff2',
  'fonts/ScheherazadeNew-Bold.woff2'
];

self.addEventListener('install', e => {
  e.waitUntil(
    caches.open(CACHE)
      .then(c => Promise.allSettled(SHELL.map(u => c.add(u))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);

  // audio and anything else from other hosts: straight to the network
  if (url.origin !== location.origin) return;

  const isPage = req.mode === 'navigate' ||
                 url.pathname === '/' || url.pathname.endsWith('/index.html') ||
                 url.pathname.endsWith('/sw.js');

  // саму страницу всегда спрашиваем у сервера: иначе у людей навсегда остаётся
  // старая версия приложения. Кэш для неё — только запас на случай без сети.
  if (isPage) {
    e.respondWith(
      fetch(req).then(res => {
        if (res && res.ok) {
          const copy = res.clone();
          caches.open(CACHE).then(c => c.put(req, copy)).catch(() => {});
        }
        return res;
      }).catch(() => caches.match(req).then(hit => hit || caches.match('index.html')))
    );
    return;
  }

  // данные, иконки и прочее меняются редко — сначала кэш
  e.respondWith(
    caches.match(req).then(hit => {
      if (hit) return hit;
      return fetch(req).then(res => {
        if (res && res.ok) {
          const copy = res.clone();
          caches.open(CACHE).then(c => c.put(req, copy)).catch(() => {});
        }
        return res;
      // Раньше здесь отдавалась index.html: страница получала HTML вместо
      // JSON и падала на разборе. Теперь честная сетевая ошибка, её
      // приложение показывает понятным сообщением.
      }).catch(() => caches.match(req));
    })
  );
});
