/* 黃仁勳 全訪談 · Service Worker（最小版）
   - assets/ 與圖示：先用快取，背景更新
   - HTML 頁面：網路優先，斷網時回退快取 */
const VERSION = 'jh-v5';
const ASSETS = VERSION + '-assets', PAGES = VERSION + '-pages';
self.addEventListener('install', (e) => { self.skipWaiting(); });
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => !k.startsWith(VERSION)).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (req.mode === 'navigate' || /\.html$/.test(url.pathname)) {
    e.respondWith(fetch(req).then((res) => { if (res.ok) { const c = res.clone(); caches.open(PAGES).then((x) => x.put(req, c)); } return res; })
      .catch(() => caches.match(req, { ignoreSearch: true }).then((hit) => hit || caches.match('./index.html'))));
    return;
  }
  if (/\/assets\//.test(url.pathname) || /\.(webmanifest|png|ico|svg)$/.test(url.pathname)) {
    e.respondWith(caches.open(ASSETS).then(async (c) => {
      // 2026-12-16：改成網路優先，避免改版後仍先顯示舊的 CSS/JS（舊版快取會讓新頁面跑版）
      try { const res = await fetch(req, { cache: 'no-cache' }); if (res && res.ok) c.put(req, res.clone()); if (res) return res; } catch (err) {}
      const hit = await c.match(req);
      return hit || Response.error();
    }));
  }
});
