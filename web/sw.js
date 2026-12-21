// Offline after the first visit. App files: network first, so a new deploy shows up at once.
// Pyodide files: cache first, they never change for a pinned version.
// shortcut: text share only; sharing an image needs a POST share_target handled here, add it if people ask.
const CACHE = "kavach-v4";
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";
const SHELL = ["./", "index.html", "app.js", "style.css", "manifest.webmanifest", "vendor/jsQR.js", "icons/icon.svg",
  ...["__init__", "analyze", "facts", "links", "reads", "sms", "upi", "weights", ...["__init__", "intl", "in", "us", "gb", "br", "es"].map((n) => `packs/${n}`)]
    .map((n) => `kavach/${n}.py`), // same list as ENGINE in app.js
  ...["pyodide.js", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"].map((f) => PYODIDE + f)];

self.addEventListener("install", (e) => e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL))));
self.addEventListener("activate", (e) => e.waitUntil(
  caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))));

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;
  if (req.url.startsWith(PYODIDE)) {
    e.respondWith(caches.match(req).then((hit) => hit || fetch(req).then((res) => {
      caches.open(CACHE).then((c) => c.put(req, res.clone()));
      return res;
    })));
  } else if (new URL(req.url).origin === location.origin) {
    e.respondWith(fetch(req).then((res) => {
      // key without the query: a shared message arrives as ?text=..., and it must not be stored on the phone
      if (res.ok) caches.open(CACHE).then((c) => c.put(req.url.split("?")[0], res.clone()));
      return res;
    }).catch(() => caches.match(req, { ignoreSearch: true })));
  }
});
