/* AI 과외쌤 service worker — 비행기모드에서도 문제 풀기
   index.html 한 파일에 문항이 다 들어 있어서 캐시할 것이 적습니다. */
const VERSION = 'ai-tutor-v2';
const SHELL = [
  './',
  './index.html',
  './manifest.webmanifest',
  './icon.svg',
  './icon-192.png',
  './icon-512.png',
  './icon-maskable-512.png'
];

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(VERSION);
    // 하나가 실패해도 나머지는 캐시되도록 개별 처리
    await Promise.all(SHELL.map(async url => {
      try { await cache.add(new Request(url, {cache: 'reload'})); } catch (e) {}
    }));
    self.skipWaiting();
  })());
});

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k)));
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;

  // 페이지 이동: 네트워크 우선(새 버전 바로 반영), 실패하면 캐시(오프라인)
  if (req.mode === 'navigate') {
    event.respondWith((async () => {
      const cache = await caches.open(VERSION);
      try {
        const res = await fetch(req);
        if (res && res.ok) cache.put('./index.html', res.clone());
        return res;
      } catch (e) {
        const hit = await cache.match('./index.html');
        if (hit) return hit;
        return new Response('<h1>오프라인</h1><p>한 번은 인터넷에 연결해서 열어 주세요.</p>',
          {headers: {'Content-Type': 'text/html; charset=utf-8'}});
      }
    })());
    return;
  }

  // 그 밖의 정적 파일: 캐시 우선, 백그라운드 갱신
  event.respondWith((async () => {
    const cache = await caches.open(VERSION);
    const hit = await cache.match(req, {ignoreSearch: true});
    if (hit) {
      event.waitUntil((async () => {
        try {
          const res = await fetch(req);
          if (res && res.ok) await cache.put(req, res.clone());
        } catch (e) {}
      })());
      return hit;
    }
    try {
      const res = await fetch(req);
      if (res && res.ok && res.type === 'basic') cache.put(req, res.clone());
      return res;
    } catch (e) {
      return new Response('', {status: 504});
    }
  })());
});
