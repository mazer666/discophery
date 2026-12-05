/**
 * @fileoverview Discophery — Service Worker (Vite-Build)
 *
 * Strategie:
 *  - HTML und Rezeptdaten: Netz zuerst, Cache als Rückfall (Daten bleiben aktuell)
 *  - Übrige Same-Origin-Dateien (Hash-Assets, Bilder): Cache zuerst, Netz als Rückfall
 *  - Externe Requests (CORS-Proxy, RSS-Feeds): immer Netz, kein Cache
 *  - Neuer SW aktiviert sich sofort (skipWaiting + clients.claim)
 *
 * Cache-Version hochzählen, wenn sich App-Shell-Dateien ändern.
 * Achtung: In der Pre-Cache-Liste dürfen nur Dateien stehen, die es ohne
 * Build-Hash gibt — die Vite-Ausgabe (assets/app-<hash>.js) wechselt bei jedem
 * Build und würde das Install fehlschlagen lassen.
 */

const CACHE = 'discophery-v17';

// Wird beim Build mit den gehashten Asset-Dateien gefuellt (siehe vite.config.ts).
const BUILD_ASSETS = /*__BUILD_ASSETS__*/ [];

const APP_SHELL = [
  './',
  './index.html',
  './assets/manifest.json',
  './assets/logo.png',
  './icon.svg',
  ...BUILD_ASSETS,
];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE)
      .then((c) => c.addAll(APP_SHELL))
      .then(() => self.skipWaiting()),
  );
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(
        keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)),
      ))
      .then(() => self.clients.claim()),
  );
});

/** Antwort aus dem Netz holen und im Cache ablegen, mit Cache als Rückfall. */
function networkFirst(request) {
  return fetch(request)
    .then((resp) => {
      if (resp && resp.status === 200 && resp.type === 'basic') {
        const clone = resp.clone();
        caches.open(CACHE).then((c) => c.put(request, clone));
      }
      return resp;
    })
    .catch(() => caches.match(request).then((cached) => cached || Response.error()));
}

/** Aus dem Cache liefern und im Hintergrund aktualisieren. */
function cacheFirst(request) {
  return caches.match(request).then((cached) => {
    if (cached) return cached;

    return fetch(request).then((resp) => {
      if (!resp || resp.status !== 200 || resp.type !== 'basic') return resp;
      const clone = resp.clone();
      caches.open(CACHE).then((c) => c.put(request, clone));
      return resp;
    });
  });
}

self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);

  if (url.origin !== self.location.origin) return;
  if (e.request.method !== 'GET') return;

  // Daten und HTML immer frisch holen, sonst bleiben alte Rezepte/Bilder hängen.
  if (e.request.mode === 'navigate' || url.pathname.endsWith('.html')) {
    e.respondWith(networkFirst(e.request));
    return;
  }
  if (url.pathname.includes('/data/')) {
    e.respondWith(networkFirst(e.request));
    return;
  }

  e.respondWith(cacheFirst(e.request));
});
