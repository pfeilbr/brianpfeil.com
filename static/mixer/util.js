// Small shared helpers: DOM, time formatting, file download.

export const $ = (sel, root = document) => root.querySelector(sel);

export function el(tag, attrs = {}, ...kids) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
    else if (k === "text") n.textContent = v;
    else n.setAttribute(k, v === true ? "" : v);
  }
  for (const k of kids.flat()) if (k != null) n.append(k);
  return n;
}

/** 65.25 -> "1:05.3" (tenths), or "1:05" with whole=true. */
export function fmt(s, whole = false) {
  if (s == null || !isFinite(s)) return "";
  s = Math.max(0, s);
  const m = Math.floor(s / 60);
  const r = s - m * 60;
  const sec = whole ? String(Math.floor(r)).padStart(2, "0") : r.toFixed(1).padStart(4, "0");
  return `${m}:${sec}`;
}

/** "1:05.3", "65.3", "1h2m3s", "90" -> seconds; "" -> null; garbage -> NaN. */
export function parseTime(str) {
  str = String(str ?? "").trim();
  if (!str) return null;
  const hms = str.match(/^(?:(\d+)h)?(?:(\d+)m)?(?:(\d+(?:\.\d+)?)s)?$/);
  if (hms && /[hms]/.test(str)) return (+hms[1] || 0) * 3600 + (+hms[2] || 0) * 60 + (+hms[3] || 0);
  const parts = str.split(":");
  if (parts.length > 3 || parts.some((p) => !/^\d+(\.\d+)?$/.test(p))) return NaN;
  return parts.reduce((acc, p) => acc * 60 + parseFloat(p), 0);
}

export function download(blob, name) {
  const a = el("a", { href: URL.createObjectURL(blob), download: name });
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 60_000);
}

export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
export const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
export const uid = () => (crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + Math.random().toString(16).slice(2));

/** The YouTube IFrame API, loaded once. */
let ytLoading = null;
export function loadYouTube() {
  if (window.YT?.Player) return Promise.resolve();
  return (ytLoading ||= new Promise((res, rej) => {
    const prev = window.onYouTubeIframeAPIReady;
    window.onYouTubeIframeAPIReady = () => { prev?.(); res(); };
    document.head.append(el("script", { src: "https://www.youtube.com/iframe_api", onerror: () => { ytLoading = null; rej(new Error("YouTube's player didn't load (blocked by an extension or network?)")); } }));
  }));
}
