/* ENIGMAVERSE service worker v2.
   - Offline shell: the app's look and the offline page work without a connection.
   - Private pages (account, dashboard, case files, answers, admin) are never stored in the cache.
   - Puzzle answers sent while offline are kept and sent again when the connection returns (Background Sync).
   - A daily refresh of the shell (Periodic Sync) when the browser allows it. */
const CACHE = "enigmaverse-shell-v2";
const SHELL = [
  "/offline",
  "/manifest.json",
  "/static/css/enigmaverse.css",
  "/static/css/theme.css",
  "/static/js/theme.js",
  "/static/js/enigmaverse.js",
  "/static/js/audio.js",
  "/static/js/score.js",
  "/static/js/inspector.js",
  "/static/icons/enigmaverse-icon.svg",
  "/static/icons/icon-192.png",
  "/static/icons/icon-512.png"
];
const QUEUE_DB = "enigma-offline";
const QUEUE_STORE = "submissions";
const SUBMIT_PATH = /^\/api\/challenges\/\d+\/submit$/;

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("message", (event) => {
  if (event.data === "SKIP_WAITING") self.skipWaiting();
});

// ---------- IndexedDB queue for answers sent while offline ----------
function openQueue() {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(QUEUE_DB, 1);
    req.onupgradeneeded = () => req.result.createObjectStore(QUEUE_STORE, { autoIncrement: true });
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}
function queueAdd(item) {
  return openQueue().then((db) => new Promise((resolve, reject) => {
    const tx = db.transaction(QUEUE_STORE, "readwrite");
    tx.objectStore(QUEUE_STORE).add(item);
    tx.oncomplete = () => resolve(true);
    tx.onerror = () => reject(tx.error);
  }));
}
function queueAll() {
  return openQueue().then((db) => new Promise((resolve, reject) => {
    const tx = db.transaction(QUEUE_STORE, "readonly");
    const req = tx.objectStore(QUEUE_STORE).getAll();
    const keysReq = tx.objectStore(QUEUE_STORE).getAllKeys();
    tx.oncomplete = () => resolve(req.result.map((v, i) => ({ key: keysReq.result[i], value: v })));
    tx.onerror = () => reject(tx.error);
  }));
}
function queueDelete(key) {
  return openQueue().then((db) => new Promise((resolve, reject) => {
    const tx = db.transaction(QUEUE_STORE, "readwrite");
    tx.objectStore(QUEUE_STORE).delete(key);
    tx.oncomplete = () => resolve(true);
    tx.onerror = () => reject(tx.error);
  }));
}

self.addEventListener("fetch", (event) => {
  const req = event.request;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  // Answers: if the network is down, keep the answer and tell the page it is queued.
  if (req.method === "POST" && SUBMIT_PATH.test(url.pathname)) {
    event.respondWith((async () => {
      try {
        return await fetch(req.clone());
      } catch (err) {
        const body = await req.clone().text();
        await queueAdd({ url: url.pathname, body, savedAt: Date.now() });
        if (self.registration.sync) self.registration.sync.register("enigma-submit").catch(() => {});
        return new Response(JSON.stringify({
          ok: false, queued: true,
          message: "You are offline. Your answer is saved and will be sent when the connection returns."
        }), { status: 202, headers: { "Content-Type": "application/json" } });
      }
    })());
    return;
  }
  if (req.method !== "GET") return;

  // Static files: serve from the cache, refresh it in the background.
  if (url.pathname.startsWith("/static/") || url.pathname === "/manifest.json") {
    event.respondWith((async () => {
      const cache = await caches.open(CACHE);
      const cached = await cache.match(req);
      const network = fetch(req).then((res) => { if (res.ok) cache.put(req, res.clone()); return res; }).catch(() => cached);
      return cached || network;
    })());
    return;
  }

  // Pages: the network first. Private pages are never cached, and offline users get the offline page.
  if (req.mode === "navigate") {
    event.respondWith(fetch(req).catch(async () => {
      const cache = await caches.open(CACHE);
      return (await cache.match("/offline")) || new Response("Offline", { status: 503 });
    }));
    return;
  }
});

// Background Sync: send the saved answers again, with a fresh security token.
self.addEventListener("sync", (event) => {
  if (event.tag === "enigma-submit") event.waitUntil(replayQueue());
});

async function replayQueue() {
  const items = await queueAll();
  if (!items.length) return;
  const tokenRes = await fetch("/api/csrf-token", { credentials: "same-origin" });
  if (!tokenRes.ok) throw new Error("Not signed in yet");
  const { token } = await tokenRes.json();
  for (const item of items) {
    const res = await fetch(item.value.url, {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json", "X-CSRFToken": token },
      body: item.value.body
    });
    if (res.status < 500) await queueDelete(item.key);
  }
}

// Periodic Sync: once a day, refresh the offline shell.
self.addEventListener("periodicsync", (event) => {
  if (event.tag === "enigma-refresh") {
    event.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).catch(() => {}));
  }
});

// Push: show a notification when the server sends one.
self.addEventListener("push", (event) => {
  let data = { title: "ENIGMAVERSE", body: "A new lead is waiting in the Bureau." };
  try { if (event.data) data = { ...data, ...event.data.json() }; } catch (e) {}
  event.waitUntil(self.registration.showNotification(data.title, {
    body: data.body,
    icon: "/static/icons/icon-192.png",
    badge: "/static/icons/icon-192.png",
    data: { url: data.url || "/dashboard" }
  }));
});

self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  event.waitUntil(clients.openWindow(event.notification.data.url || "/dashboard"));
});
