/* UtiliWatt service worker, cache 4578af3e6696 */
'use strict';
var CACHE = 'uw-599216d99b3f';
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (ev) {
  ev.waitUntil(caches.keys().then(function (ks) { return Promise.all(ks.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); })); }).then(function () { return self.clients.claim(); }));
});
self.addEventListener('fetch', function (ev) {
  var r = ev.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== self.location.origin || u.search || /\/(api|fixtures)\//.test(u.pathname)) return;
  ev.respondWith(fetch(r).then(function (res) {
    if (res.ok && res.type === 'basic') { var c = res.clone(); caches.open(CACHE).then(function (k) { k.put(r, c); }); }
    return res;
  }, function () {
    return caches.match(r).then(function (hit) { return hit || (r.mode === 'navigate' ? caches.match(new URL('./', self.registration.scope).href) : Response.error()); });
  }));
});
