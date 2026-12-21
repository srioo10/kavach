// Runs the Python engine (kavach/*.py) in the browser with Pyodide. Nothing leaves the device.
// shortcut: hand-kept file list, add new engine modules and packs here (packs also in kavach/packs/__init__.py CODES)
const ENGINE = ["__init__", "analyze", "facts", "links", "reads", "sms", "upi", "weights",
  ...["__init__", "intl", "in", "us", "gb", "br", "es"].map((n) => `packs/${n}`)];
const HEADLINE = {
  danger: "Danger: this looks like a scam",
  caution: "Caution: be careful with this",
  info: "No warning signs found",
};
const $ = (id) => document.getElementById(id);

const ready = (async () => {
  const py = await loadPyodide();
  py.FS.mkdirTree("/engine/kavach/packs");
  await Promise.all(ENGINE.map(async (name) => {
    const res = await fetch(`kavach/${name}.py`);
    if (!res.ok) throw new Error(`kavach/${name}.py: HTTP ${res.status}`);
    py.FS.writeFile(`/engine/kavach/${name}.py`, await res.text());
  }));
  py.runPython(`
import json, sys
sys.path.insert(0, "/engine")
import kavach

def check(text, from_qr):
    v = kavach.analyze_qr_text(text) if from_qr else kavach.analyze(text)
    facts = sorted(v.facts, key=lambda f: -f.severity)
    return json.dumps({"level": str(v.level),
                       "facts": [{"id": f.id, "severity": str(f.severity), "text": f.text} for f in facts]})
`);
  return py.globals.get("check");
})();

ready.then(
  () => { $("status").textContent = "Ready. Nothing you paste leaves this device."; },
  (err) => { $("status").textContent = `The checker could not start (${err.message}). Check your connection and reload the page.`; },
);

async function run(text, fromQr = false) {
  if (!text.trim()) {
    $("status").textContent = "Paste a message, link or UPI QR text first.";
    $("input").focus();
    return;
  }
  const check = await ready.catch(() => null);
  if (!check) return; // the start-up error is already on screen
  show(JSON.parse(check(text, fromQr)));
  $("status").textContent = "";
}

function show(verdict) {
  $("result").className = verdict.level;
  $("level").textContent = HEADLINE[verdict.level];
  $("facts").replaceChildren(...verdict.facts.map((f) => {
    const li = document.createElement("li");
    li.className = f.severity;
    const tag = document.createElement("strong");
    tag.textContent = f.severity[0].toUpperCase() + f.severity.slice(1);
    li.append(tag, " ", f.text);
    return li;
  }));
  $("safe-note").hidden = verdict.level !== "info";
  $("result").hidden = false;
}

async function decodeQr(file) {
  const bitmap = await createImageBitmap(file);
  if ("BarcodeDetector" in window && (await BarcodeDetector.getSupportedFormats()).includes("qr_code")) {
    const codes = await new BarcodeDetector({ formats: ["qr_code"] }).detect(bitmap);
    if (codes.length) return codes[0].rawValue;
  }
  const scale = Math.min(1, 1200 / Math.max(bitmap.width, bitmap.height)); // big phone photos are slow in jsQR
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(bitmap.width * scale);
  canvas.height = Math.round(bitmap.height * scale);
  const ctx = canvas.getContext("2d");
  ctx.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  const code = jsQR(ctx.getImageData(0, 0, canvas.width, canvas.height).data, canvas.width, canvas.height);
  return code ? code.data : null;
}

$("form").addEventListener("submit", (e) => {
  e.preventDefault();
  run($("input").value);
});

$("image").addEventListener("change", async () => {
  const file = $("image").files[0];
  $("image").value = ""; // so picking the same file again still fires
  if (!file) return;
  $("status").textContent = "Reading the QR code…";
  let text = null;
  try { text = await decodeQr(file); } catch { /* unreadable image, reported below */ }
  if (!text) {
    $("result").hidden = true;
    $("status").textContent = "No QR code could be read from this image, so nothing was checked. Try a sharper, closer photo.";
    return;
  }
  $("input").value = text;
  run(text, true);
});

// Share target (manifest share_target, GET): text shared from another app arrives as ?title=&text=&url=
const shared = new URLSearchParams(location.search);
const sharedText = ["title", "text", "url"].map((k) => shared.get(k)).filter(Boolean).join("\n");
if (sharedText) {
  $("input").value = sharedText;
  history.replaceState(null, "", location.pathname); // keep the message out of the address bar and history
  run(sharedText);
}

if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js");
