/* Service worker — offline shell cache + background sync trigger */
'use strict';

const CACHE_NAME = 'plant-detective-v1';
const SHELL_URLS = [
    '/static/js/offline-sync/crdt-lww-map.js',
    '/static/js/offline-sync/offline-store.js',
    '/static/js/offline-sync/sync-client.js',
    '/static/js/offline-sync/request-queue.js',
    '/static/css/offline-sync.css',
    '/static/placeholder.png',
];

self.addEventListener('install', (event) => {
    event.waitUntil(
        caches.open(CACHE_NAME).then((cache) => cache.addAll(SHELL_URLS)).catch(() => {})
    );
    self.skipWaiting();
});

self.addEventListener('activate', (event) => {
    event.waitUntil(
        caches.keys().then((keys) =>
            Promise.all(
                keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k))
            )
        )
    );
    self.clients.claim();
});

self.addEventListener('fetch', (event) => {
    const url = new URL(event.request.url);
    if (url.pathname.startsWith('/static/js/offline-sync/') ||
        url.pathname.startsWith('/static/css/offline-sync')) {
        event.respondWith(
            caches.match(event.request).then((cached) =>
                cached || fetch(event.request).then((res) => {
                    const clone = res.clone();
                    caches.open(CACHE_NAME).then((c) => c.put(event.request, clone));
                    return res;
                })
            )
        );
    }
});

self.addEventListener('sync', (event) => {
    if (event.tag === 'crdt-sync') {
        event.waitUntil(notifyClients('SYNC_CRDT'));
    }
    if (event.tag === 'request-queue-sync') {
        event.waitUntil(notifyClients('SYNC_REQUEST_QUEUE'));
    }
});

async function notifyClients(type) {
    const clients = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
    clients.forEach((client) => client.postMessage({ type }));
}
