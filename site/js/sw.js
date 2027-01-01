/* Use without a connection. The pages and tools are kept on the first visit; sounds, as they are heard. build.py fills in the version and the list. */
const VERSION = '@VERSION', CORE = '@CORE', SHELL = 'kaisu-' + VERSION, SOUND = 'kaisu-audio-1';
self.addEventListener('install', e => e.waitUntil(caches.open(SHELL).then(async c => { const q = [...CORE]; await Promise.all([...Array(6)].map(async () => { while (q.length) { const u = q.pop(); const r = await fetch(u || './', {cache: 'no-cache'}); if (r.ok) await c.put(u || './', r); } })); await self.skipWaiting(); })));
self.addEventListener('activate', e => e.waitUntil((async () => { for (const k of await caches.keys()) if (k.startsWith('kaisu-') && k !== SHELL && k !== SOUND) await caches.delete(k); await self.clients.claim(); })()));
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url); if (r.method !== 'GET' || u.origin !== location.origin || r.headers.has('range')) return;
  const sound = /\/audio\/[^/]+\.mp3$/.test(u.pathname), page = r.mode === 'navigate';
  e.respondWith((async () => {
    /* everything of one version comes from one box, so a page never meets the code of another version */
    if (page) { const c = await caches.open(SHELL), hit = await c.match(u.pathname); if (hit) return hit; try { const n = await fetch(r); if (n.ok) c.put(u.pathname, n.clone()); return n; } catch { return await c.match('404.html') || Response.error(); } }
    const c = await caches.open(sound ? SOUND : SHELL), hit = await c.match(r, {ignoreSearch: true}); if (hit) return hit; const n = await fetch(r); if (n.ok) c.put(r, n.clone()); return n;
  })());
});
