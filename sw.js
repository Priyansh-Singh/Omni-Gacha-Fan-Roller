/* Omni Gacha Roller: works offline.
   The page and its entry lists are kept in a cache, so the app opens with no connection.
   - The page is fetched fresh whenever the network answers within a few seconds, so updates show on the next launch;
     with no network, or a very slow one, the saved copy opens instead.
   - The entry lists open from the cache straight away and are refreshed in the background, so a launch never waits
     on the 2.6 MB item list once it has been fetched.
   - The two web fonts are kept too, so the app looks the same offline.
   - Anything else, the Home Screen icon included, goes straight to the site: iOS fetches the icon itself when the app
     is added, and it must get the real file. */
const CACHE = 'omni-gacha-v4';
const CORE = ['./', 'items.json', 'curses.json', 'quests.json', 'challenges.json'];
const PAGE_WAIT = 3500;

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(ks => Promise.all(ks.filter(k => k.startsWith('omni-gacha-') && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

/* Safari won't open a page answer that came through a redirect, so hand it over as a fresh response */
const plain = res => res.redirected ? res.blob().then(b => new Response(b, { status: res.status, statusText: res.statusText, headers: res.headers })) : res;
const keep = (e, key, res) => { e.waitUntil(caches.open(CACHE).then(c => c.put(key, res))); };

function page(e) {
  /* asks the server past any stale browser copy; it answers 304 when nothing changed */
  const net = fetch(e.request.url, { cache: 'no-cache', credentials: 'same-origin' }).then(plain)
    .then(res => { if (res.ok && (res.headers.get('content-type') || '').includes('text/html')) keep(e, './', res.clone()); return res; });
  e.waitUntil(net.catch(() => {}));
  const late = new Promise(r => setTimeout(r, PAGE_WAIT, null));
  return Promise.race([net.catch(() => null), late])
    .then(res => res && res.ok ? res : caches.match('./').then(hit => hit || net));
}

function lists(e) {
  const req = e.request;
  const net = fetch(req, { cache: 'no-cache' }).then(res => { if (res.ok) keep(e, req, res.clone()); return res; });
  e.waitUntil(net.catch(() => {}));
  return caches.match(req).then(hit => hit || net);
}

function fonts(e) {
  const req = e.request;
  const get = () => fetch(req).then(res => { if (res.ok || res.type === 'opaque') keep(e, req, res.clone()); return res; });
  /* font files never change at the same address; the font list may, so refresh that one quietly */
  const css = req.url.startsWith('https://fonts.googleapis.com/');
  const net = css ? get() : null;
  if (net) e.waitUntil(net.catch(() => {}));
  return caches.match(req).then(hit => hit || net || get());
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin === self.location.origin) {
    /* only the app's own page: opening another file of the site directly must not replace the saved page */
    const scope = new URL(self.registration.scope).pathname;
    if (req.mode === 'navigate' && (url.pathname === scope || url.pathname === scope + 'index.html')) { e.respondWith(page(e)); return; }
    if (/\.json$/.test(url.pathname)) { e.respondWith(lists(e)); return; }
    return;
  }
  if (url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com') e.respondWith(fonts(e));
});
