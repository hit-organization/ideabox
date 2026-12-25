// IDEA BOX のサービスワーカー（ホーム画面から起動するため）
// いつも最新を取りに行き（ネット優先）、つながらないときだけ前に見た画面を出す。
// 部員のデータ（保存・合言葉・Firebase）には触らない。
const CACHE = 'ideabox-shell-v2';
const SHELL = ['./', './index.html', './manifest.webmanifest', './icons/icon-192.png', './icons/icon-512.png'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).catch(() => {}));
  self.skipWaiting();
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const u = new URL(r.url);
  if (u.origin !== location.origin) return;            // Firebase・フォントなどほかのサイトはそのまま
  if (!u.pathname.startsWith(new URL('./', self.registration.scope).pathname)) return;
  // 知王伝の絵と音：名前が中身で決まる（同じ名前なら必ず同じ中身）ので、絵は一度読んだら使い回し、音と動画はブラウザに任せる
  if (/\/games\/chioden\/a\//.test(u.pathname)) {
    if (/\.(png|webp|jpg|svg)$/.test(u.pathname)) e.respondWith(caches.match(r).then(hit => hit || fetch(r).then(res => { if (res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(r, copy)).catch(() => {}); } return res; })));
    return;
  }
  e.respondWith(
    fetch(r, { cache: 'no-cache' }).then(res => {
      if (res && res.ok && (r.mode === 'navigate' || /\.(html|js|webmanifest|png|webp|css)$/.test(u.pathname))) {
        const copy = res.clone(); caches.open(CACHE).then(c => c.put(r, copy)).catch(() => {});
      }
      return res;
    }).catch(() => caches.match(r).then(hit => hit || (r.mode === 'navigate' ? caches.match('./index.html') : Response.error())))
  );
});
