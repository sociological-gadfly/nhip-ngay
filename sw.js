// Keeps the last page for when there is no connection. Always asks the network first.
const BOX = "nhip";
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET" || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(fetch(e.request).then(r => {
    if (r.ok) { const c = r.clone(); e.waitUntil(caches.open(BOX).then(b => b.put(e.request, c))); }
    return r;
  }).catch(() => caches.match(e.request).then(r => r || Response.error())));
});
