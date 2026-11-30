/* AI 비서실 현황판 서비스워커 — 화면은 최신 우선, 실패할 때만 캐시, data.json은 네트워크 우선 */
const VERSION = "v1-2026-11-30";
const SHELL = "./";
const SHELL_FILES = [
  "./",
  "./index.html",
  "./assets/style.css",
  "./assets/app.js",
  "./manifest.json",
  "./icons/icon.svg",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./icons/apple-touch-icon.png"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(VERSION).then((cache) => cache.addAll(SHELL_FILES)).then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== VERSION).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;

  const url = new URL(req.url);
  if (url.origin !== location.origin) return;

  // 화면 이동: 네트워크 우선(항상 최신 index.html), 실패하면 캐시
  if (req.mode === "navigate") {
    event.respondWith(
      fetch(req)
        .then((res) => {
          const copy = res.clone();
          caches.open(VERSION).then((c) => c.put(req, copy));
          return res;
        })
        .catch(() => caches.match(req).then((hit) => hit || caches.match(SHELL)))
    );
    return;
  }

  // 데이터: 네트워크 우선, 실패하면 마지막으로 받아둔 data.json
  if (url.pathname.endsWith("/data.json")) {
    event.respondWith(
      fetch(req)
        .then((res) => {
          const copy = res.clone();
          caches.open(VERSION).then((c) => c.put("./data.json", copy));
          return res;
        })
        .catch(() => caches.match("./data.json"))
    );
    return;
  }

  // 정적 파일: 캐시 우선(없으면 네트워크 → 실패 시 화면 캐시)
  event.respondWith(
    caches.match(req).then((hit) => hit || fetch(req).catch(() => caches.match(SHELL)))
  );
});
