// Editor: sources (files or tab captures) -> clips -> crossfaded mix -> WAV/MP3.
// Sources and the project are kept in IndexedDB, so a reload loses nothing.
import { $, el, fmt, parseTime, download, clamp, uid } from "./util.js";
import { layout, render, rms, matchGains, peak, scale, encodeWav, encodeMp3 } from "./mix.js";

const AC = window.AudioContext || window.webkitAudioContext;
const ac = new AC();
const PEAKS = 2000;
const DEFAULTS = { xf: 4, curve: "equal", fadeIn: 0.5, fadeOut: 2, match: true, normalize: true, kbps: 192, name: "" };

const state = { sources: [], clips: [], settings: { ...DEFAULTS } };
let db;
let mixCache = null; // { key, buffer, items, total }
const rmsCache = new Map();

/* ───────── storage ───────── */

function openDB() {
  return new Promise((res, rej) => {
    const r = indexedDB.open("mixer", 1);
    r.onupgradeneeded = () => {
      r.result.createObjectStore("sources", { keyPath: "id" });
      r.result.createObjectStore("kv");
    };
    r.onsuccess = () => res(r.result);
    r.onerror = () => rej(r.error);
  });
}

function idb(store, mode, fn) {
  return new Promise((res, rej) => {
    const t = db.transaction(store, mode);
    const req = fn(t.objectStore(store));
    t.oncomplete = () => res(req && req.result);
    t.onerror = () => rej(t.error);
  });
}

let saveTimer = 0;
let loading = true; // no saves while the stored project is still being read back
function save() {
  if (loading) return;
  clearTimeout(saveTimer);
  saveTimer = setTimeout(() => {
    if (!db) return;
    const project = {
      clips: state.clips,
      settings: state.settings,
      sources: state.sources.map((s) => ({ id: s.id, name: s.name, sel: s.sel })),
    };
    idb("kv", "readwrite", (st) => st.put(project, "project")).catch(() => {});
  }, 250);
}

/* ───────── playback ───────── */

let playing = null; // { node, from, to, loop, pos, last, onTick }

/** Play buffer from..to; with loop, repeat from..to until stopped (seamless: Web Audio's own loop). */
function play(buffer, from, to, onTick, loop = false) {
  stop();
  ac.resume();
  from = clamp(from, 0, buffer.duration);
  to = clamp(to ?? buffer.duration, from, buffer.duration);
  if (to - from < 0.01) return;
  const node = ac.createBufferSource();
  node.buffer = buffer;
  node.connect(ac.destination);
  if (loop) {
    node.loop = true;
    node.loopStart = from;
    node.loopEnd = to;
    node.start(0, from);
  } else node.start(0, from, to - from);
  const p = { node, from, to, loop, pos: from, last: ac.currentTime, onTick };
  node.onended = () => { if (playing === p) stop(); };
  playing = p;
  const tick = () => {
    if (playing !== p) return;
    // Track the playhead the way the node moves it, so a loop moved mid-play stays in step.
    const now = ac.currentTime;
    p.pos += now - p.last;
    p.last = now;
    if (p.loop && p.pos >= p.to) p.pos = p.from + ((p.pos - p.to) % (p.to - p.from));
    onTick(Math.min(p.to, p.pos));
    p.raf = requestAnimationFrame(tick);
  };
  tick();
}

/** Move a playing loop to a new range without a restart (the node wraps at the new end). */
function retarget(from, to) {
  const p = playing;
  if (!p || !p.loop || to - from < 0.05) return;
  if (p.pos < from || p.pos >= to) { // the playhead is outside the new loop: jump into it
    const src = p.src;
    play(p.node.buffer, from, to, p.onTick, true);
    if (playing) playing.src = src;
    return;
  }
  p.node.loopStart = from;
  p.node.loopEnd = to;
  p.from = from;
  p.to = to;
}

function stop() {
  const p = playing;
  if (!p) return;
  playing = null;
  cancelAnimationFrame(p.raf);
  p.node.onended = null;
  try { p.node.stop(); } catch {}
  p.onTick(null);
}

/* ───────── sources ───────── */

function computePeaks(buffer) {
  const out = new Float32Array(PEAKS);
  const per = buffer.length / PEAKS;
  for (let c = 0; c < buffer.numberOfChannels; c++) {
    const d = buffer.getChannelData(c);
    for (let b = 0; b < PEAKS; b++) {
      let m = out[b];
      const a = Math.floor(b * per), e = Math.min(d.length, Math.floor((b + 1) * per));
      const step = Math.max(1, Math.floor((e - a) / 256));
      for (let i = a; i < e; i += step) { const v = Math.abs(d[i]); if (v > m) m = v; }
      out[b] = m;
    }
  }
  return out;
}

export async function addSource(blob, name, id = uid(), sel = null, persist = true) {
  let buffer;
  try {
    buffer = await ac.decodeAudioData(await blob.arrayBuffer());
  } catch {
    status(`Couldn't decode "${name}". Try MP3, M4A, WAV, OGG or FLAC.`);
    return null;
  }
  if (persist) await idb("sources", "readwrite", (st) => st.put({ id, name, blob })).catch(() => status("Not saved: browser storage is full or blocked."));
  const s = { id, name, buffer, peaks: computePeaks(buffer), sel: sel || { a: 0, b: Math.min(buffer.duration, 30) }, pos: null };
  state.sources.push(s);
  buildSource(s);
  save();
  return s;
}

function removeSource(s) {
  if (state.clips.some((c) => c.src === s.id) && !confirm(`Remove "${s.name}" and its clips?`)) return;
  stop();
  state.sources = state.sources.filter((x) => x !== s);
  state.clips = state.clips.filter((c) => c.src !== s.id);
  s.els.root.remove();
  idb("sources", "readwrite", (st) => st.delete(s.id)).catch(() => {});
  changed();
}

function buildSource(s) {
  const canvas = el("canvas", { class: "wave", title: "Drag to select · click to listen from there" });
  const start = el("input", { class: "t", type: "text", "aria-label": "Selection start" });
  const end = el("input", { class: "t", type: "text", "aria-label": "Selection end" });
  const len = el("span", { class: "muted" });
  const playBtn = el("button", { class: "btn small", text: "▶ Play selection" });
  const loopBtn = el("button", { class: "btn small", text: "⟲ Loop", title: "Loop the selection; drag its edges while it plays", "aria-pressed": "false" });
  const name = el("b", { text: s.name, title: s.name });
  const root = el("div", { class: "src" },
    el("div", { class: "src-head" }, name, el("span", { class: "muted", text: fmt(s.buffer.duration, true) }),
      el("button", { class: "icon", title: "Rename", text: "✎", onclick: () => {
        const v = prompt("Name", s.name);
        if (v && v.trim()) { s.name = v.trim(); name.textContent = s.name; name.title = s.name; changed(); }
      } }),
      el("button", { class: "icon", title: "Remove source", text: "✕", onclick: () => removeSource(s) })),
    canvas,
    el("div", { class: "src-ctl" },
      el("span", { class: "muted", text: "Selection" }), start, el("span", { text: "–" }), end, len,
      playBtn, loopBtn,
      el("button", { class: "btn small primary", text: "+ Add clip", onclick: () => addClip(s) })));
  s.els = { root, canvas, start, end, len, playBtn, loopBtn };

  const setSel = () => {
    const a = parseTime(start.value), b = parseTime(end.value);
    if (a == null || b == null || isNaN(a) || isNaN(b)) return syncSel(s);
    s.sel = { a: clamp(Math.min(a, b), 0, s.buffer.duration), b: clamp(Math.max(a, b), 0, s.buffer.duration) };
    syncSel(s); save();
    followLoop(s);
  };
  start.addEventListener("change", setSel);
  end.addEventListener("change", setSel);
  playBtn.addEventListener("click", () => {
    if (playing && playing.src === s && !playing.loop) return stop();
    play(s.buffer, s.sel.a, s.sel.b, (t) => tickSource(s, t));
    if (playing) playing.src = s;
  });
  loopBtn.addEventListener("click", () => {
    if (playing && playing.src === s && playing.loop) return stop();
    play(s.buffer, s.sel.a, s.sel.b, (t) => tickSource(s, t), true);
    if (playing) playing.src = s;
  });

  // Drag to select (or drag an edge); a click without a drag plays from that point.
  let drag = null;
  const tAt = (e) => {
    const r = canvas.getBoundingClientRect();
    return clamp((e.clientX - r.left) / r.width, 0, 1) * s.buffer.duration;
  };
  canvas.addEventListener("pointerdown", (e) => {
    const t = tAt(e);
    const r = canvas.getBoundingClientRect();
    const px = s.buffer.duration / r.width * 6;
    const mode = Math.abs(t - s.sel.a) < px ? "a" : Math.abs(t - s.sel.b) < px ? "b" : "new";
    drag = { mode, anchor: t, x: e.clientX, moved: false };
    canvas.setPointerCapture(e.pointerId);
  });
  canvas.addEventListener("pointermove", (e) => {
    if (!drag) return;
    if (Math.abs(e.clientX - drag.x) > 3) drag.moved = true;
    if (!drag.moved) return;
    const t = tAt(e);
    if (drag.mode === "new") s.sel = { a: Math.min(drag.anchor, t), b: Math.max(drag.anchor, t) };
    else {
      s.sel[drag.mode] = t;
      if (s.sel.a > s.sel.b) { s.sel = { a: s.sel.b, b: s.sel.a }; drag.mode = drag.mode === "a" ? "b" : "a"; }
    }
    syncSel(s);
    followLoop(s);
  });
  canvas.addEventListener("pointerup", (e) => {
    if (!drag) return;
    const d = drag;
    drag = null;
    if (!d.moved && d.mode === "new") {
      play(s.buffer, d.anchor, s.buffer.duration, (t) => tickSource(s, t));
      if (playing) playing.src = s;
    } else save();
  });

  $("#sources").append(root);
  syncSel(s);
}

function tickSource(s, t) {
  s.pos = t;
  const looping = t != null && playing?.loop;
  s.els.playBtn.textContent = t == null || looping ? "▶ Play selection" : "■ Stop";
  s.els.loopBtn.textContent = looping ? "■ Stop loop" : "⟲ Loop";
  s.els.loopBtn.setAttribute("aria-pressed", String(!!looping));
  s.els.loopBtn.classList.toggle("on", !!looping);
  drawWave(s);
}

/** A looping source follows its selection as it changes. */
function followLoop(s) {
  if (playing && playing.src === s && playing.loop) retarget(s.sel.a, s.sel.b);
}

function syncSel(s) {
  s.els.start.value = fmt(s.sel.a);
  s.els.end.value = fmt(s.sel.b);
  s.els.len.textContent = `(${fmt(s.sel.b - s.sel.a)})`;
  drawWave(s);
}

function fitCanvas(cv) {
  const dpr = window.devicePixelRatio || 1;
  const w = Math.round(cv.clientWidth * dpr), h = Math.round(cv.clientHeight * dpr);
  if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
  const g = cv.getContext("2d");
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  return { g, w: cv.clientWidth, h: cv.clientHeight };
}

const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();

function drawWave(s) {
  const cv = s.els.canvas;
  if (!cv.clientWidth) return;
  const { g, w, h } = fitCanvas(cv);
  const dur = s.buffer.duration;
  const X = (t) => (t / dur) * w;
  g.clearRect(0, 0, w, h);
  g.fillStyle = css("--sel");
  g.fillRect(X(s.sel.a), 0, Math.max(1, X(s.sel.b) - X(s.sel.a)), h);
  // clips already cut from this source, as a band along the bottom
  g.fillStyle = css("--accent-2");
  for (const c of state.clips) if (c.src === s.id) g.fillRect(X(c.start), h - 4, Math.max(2, X(c.end) - X(c.start)), 4);
  g.fillStyle = css("--wave");
  const mid = h / 2;
  for (let x = 0; x < w; x++) {
    const b0 = Math.floor((x / w) * PEAKS), b1 = Math.max(b0 + 1, Math.floor(((x + 1) / w) * PEAKS));
    let p = 0;
    for (let b = b0; b < b1 && b < PEAKS; b++) if (s.peaks[b] > p) p = s.peaks[b];
    const hh = Math.max(1, p * (h - 10));
    g.fillRect(x, mid - hh / 2, 1, hh);
  }
  g.fillStyle = css("--accent");
  g.fillRect(X(s.sel.a), 0, 1.5, h);
  g.fillRect(X(s.sel.b) - 1.5, 0, 1.5, h);
  if (s.pos != null) { g.fillStyle = css("--text"); g.fillRect(X(s.pos), 0, 1.5, h); }
}

/* ───────── clips ───────── */

function addClip(s) {
  if (s.sel.b - s.sel.a < 0.5) return status("Select at least half a second.");
  state.clips.push({ id: uid(), src: s.id, start: +s.sel.a.toFixed(3), end: +s.sel.b.toFixed(3), gainDb: 0, xf: null });
  changed();
}

const srcOf = (c) => state.sources.find((s) => s.id === c.src);

function clipRows() {
  const body = $("#clips tbody");
  body.textContent = "";
  const { items } = layout(state.clips.map((c) => ({ dur: c.end - c.start, xf: c.xf })), state.settings);
  state.clips.forEach((c, i) => {
    const s = srcOf(c);
    const num = (val, attrs, onchange) => {
      const inp = el("input", { type: "text", ...attrs });
      inp.value = val;
      inp.addEventListener("change", () => onchange(inp.value, inp));
      return inp;
    };
    const time = (key) => num(fmt(c[key]), { class: "t" }, (v, inp) => {
      const t = parseTime(v);
      if (t == null || isNaN(t)) { inp.value = fmt(c[key]); return; }
      c[key] = clamp(t, 0, s.buffer.duration);
      if (c.end - c.start < 0.5) c.end = Math.min(s.buffer.duration, c.start + 0.5);
      changed();
    });
    const last = i === state.clips.length - 1;
    const xfInp = last ? el("span", { class: "muted", text: "—" })
      : num(c.xf ?? "", { class: "g", placeholder: items[i] ? items[i].xf.toFixed(1) : "" }, (v) => {
        const t = v.trim() === "" ? null : parseFloat(v);
        c.xf = t == null || isNaN(t) ? null : Math.max(0, t);
        changed();
      });
    body.append(el("tr", {},
      el("td", { text: String(i + 1) }),
      el("td", { class: "name", title: s.name }, el("a", { href: "#", text: s.name, onclick: (e) => {
        e.preventDefault();
        s.sel = { a: c.start, b: c.end };
        syncSel(s);
        s.els.root.scrollIntoView({ behavior: "smooth", block: "center" });
      } })),
      el("td", {}, time("start")),
      el("td", {}, time("end")),
      el("td", { class: "muted", text: fmt(c.end - c.start) }),
      el("td", {}, num(c.gainDb, { class: "g" }, (v) => { c.gainDb = clamp(parseFloat(v) || 0, -24, 24); changed(); })),
      el("td", {}, xfInp),
      el("td", { class: "acts" },
        el("button", { class: "icon", title: "Play this clip", text: "▶", onclick: () => { play(s.buffer, c.start, c.end, (t) => tickSource(s, t)); if (playing) playing.src = s; } }),
        el("button", { class: "icon", title: "Hear the transition into the next clip", text: "⇢", disabled: last, onclick: () => previewFrom(items[i + 1].offset - 3) }),
        el("button", { class: "icon", title: "Move up", text: "↑", disabled: i === 0, onclick: () => move(i, -1) }),
        el("button", { class: "icon", title: "Move down", text: "↓", disabled: last, onclick: () => move(i, 1) }),
        el("button", { class: "icon", title: "Remove clip", text: "✕", onclick: () => { state.clips.splice(i, 1); changed(); } }))));
  });
}

function move(i, d) {
  const [c] = state.clips.splice(i, 1);
  state.clips.splice(i + d, 0, c);
  changed();
}

/* ───────── mix ───────── */

let mixPos = null;

function resolved() {
  const out = state.clips.map((c) => {
    const s = srcOf(c);
    return { buffer: s.buffer, start: c.start, dur: c.end - c.start, gainDb: c.gainDb, xf: c.xf, match: 1 };
  });
  if (state.settings.match) {
    const vals = state.clips.map((c, i) => {
      const k = `${c.src}:${c.start}:${c.end}`;
      if (!rmsCache.has(k)) rmsCache.set(k, rms(out[i].buffer, out[i].start, out[i].dur));
      return rmsCache.get(k);
    });
    matchGains(vals).forEach((g, i) => (out[i].match = g));
  }
  return out;
}

function mixKey() {
  const { kbps, name, ...s } = state.settings;
  return JSON.stringify([state.clips.map(({ src, start, end, gainDb, xf }) => [src, start, end, gainDb, xf]), s]);
}

async function getMix() {
  const key = mixKey();
  if (mixCache && mixCache.key === key) return mixCache;
  status("Rendering…");
  const out = await render(resolved(), state.settings);
  const p = peak(out.buffer);
  if (state.settings.normalize && p > 0) scale(out.buffer, 0.891 / p); // −1 dBFS
  mixCache = { key, ...out, clipped: !state.settings.normalize && p > 1 };
  status(mixCache.clipped ? "The mix peaks above 0 dBFS and will clip: turn on Normalize or lower some gains." : "");
  return mixCache;
}

async function previewFrom(t) {
  if (!state.clips.length) return;
  const m = await getMix();
  play(m.buffer, Math.max(0, t), m.total, (pos) => { mixPos = pos; drawTimeline(); $("#mix-stop").disabled = pos == null; });
}

function drawTimeline() {
  const cv = $("#timeline");
  if (cv.hidden || !cv.clientWidth) return;
  const { g, w, h } = fitCanvas(cv);
  const { items, total } = layout(state.clips.map((c) => ({ dur: c.end - c.start, xf: c.xf })), state.settings);
  g.clearRect(0, 0, w, h);
  if (!total) return;
  const X = (t) => (t / total) * (w - 2) + 1;
  const lane = (h - 20) / 2;
  items.forEach((it, i) => {
    const y = 4 + (i % 2) * lane, x0 = X(it.offset), x1 = X(it.offset + it.dur);
    g.globalAlpha = 0.85;
    g.fillStyle = i % 2 ? css("--accent-2") : css("--accent");
    g.beginPath();
    g.moveTo(x0, y + lane - 2);
    g.lineTo(X(it.offset + it.fadeIn), y);
    g.lineTo(X(it.offset + it.dur - it.fadeOut), y);
    g.lineTo(x1, y + lane - 2);
    g.closePath();
    g.fill();
    g.globalAlpha = 1;
    g.fillStyle = "#fff";
    g.font = "600 11px system-ui, sans-serif";
    const label = `${i + 1} ${srcOf(state.clips[i]).name}`;
    g.save();
    g.beginPath(); g.rect(x0 + 4, y, Math.max(0, x1 - x0 - 8), lane); g.clip();
    g.fillText(label, X(it.offset + it.fadeIn) + 2, y + lane / 2 + 4);
    g.restore();
  });
  g.fillStyle = css("--muted");
  g.font = "11px system-ui, sans-serif";
  for (let t = 0; t <= total; t += total > 600 ? 120 : total > 180 ? 60 : 15) g.fillText(fmt(t, true), Math.min(X(t), w - 28), h - 3);
  if (mixPos != null) { g.fillStyle = css("--text"); g.fillRect(X(mixPos), 0, 1.5, h - 14); }
}

/* ───────── export ───────── */

function fileName(ext) {
  const base = (state.settings.name || "mix").replace(/[\\/:*?"<>|]+/g, "-").trim() || "mix";
  return `${base}.${ext}`;
}

function channelsOf(buf) {
  const chans = [];
  for (let c = 0; c < buf.numberOfChannels; c++) chans.push(buf.getChannelData(c));
  return chans;
}

let lameLoading = null;
function loadLame() {
  if (globalThis.lamejs) return Promise.resolve();
  return (lameLoading ||= new Promise((res, rej) => {
    document.head.append(el("script", { src: "vendor/lame.min.js", onload: res, onerror: () => { lameLoading = null; rej(new Error("Couldn't load the MP3 encoder")); } }));
  }));
}

async function exportAs(kind) {
  const btns = [$("#ex-wav"), $("#ex-mp3")];
  btns.forEach((b) => (b.disabled = true));
  const st = $("#ex-status");
  try {
    const m = await getMix();
    if (kind === "wav") {
      download(encodeWav(channelsOf(m.buffer), m.buffer.sampleRate), fileName("wav"));
      st.textContent = `WAV saved (${fmt(m.total, true)}).`;
    } else {
      st.textContent = "Loading MP3 encoder…";
      await loadLame();
      const blob = await encodeMp3(channelsOf(m.buffer), m.buffer.sampleRate, state.settings.kbps,
        (p) => (st.textContent = `Encoding MP3… ${Math.round(p * 100)}%`));
      download(blob, fileName("mp3"));
      st.textContent = `MP3 saved (${fmt(m.total, true)}, ${(blob.size / 1e6).toFixed(1)} MB).`;
    }
  } catch (e) {
    st.textContent = `Export failed: ${e.message}`;
  } finally {
    btns.forEach((b) => (b.disabled = !state.clips.length));
  }
}

/* ───────── tab capture ───────── */

const WORKLET = `
class Rec extends AudioWorkletProcessor {
  constructor() {
    super();
    this.size = 8192; this.reset();
    this.port.onmessage = () => {
      this.port.postMessage({ l: this.l.slice(0, this.n), r: this.r.slice(0, this.n), pk: this.pk, flush: true });
      this.reset();
    };
  }
  reset() { this.n = 0; this.pk = 0; this.l = new Float32Array(this.size); this.r = new Float32Array(this.size); }
  process(inputs) {
    const inp = inputs[0];
    if (!inp || !inp.length) return true;
    const L = inp[0], R = inp[1] || inp[0];
    for (let i = 0; i < L.length; i++) {
      this.l[this.n] = L[i]; this.r[this.n] = R[i];
      const a = Math.abs(L[i]); if (a > this.pk) this.pk = a;
      if (++this.n === this.size) {
        this.port.postMessage({ l: this.l, r: this.r, pk: this.pk }, [this.l.buffer, this.r.buffer]);
        this.reset();
      }
    }
    return true;
  }
}
registerProcessor("rec", Rec);`;

let cap = null;
let workletReady = null;

/**
 * Record the audio tracks of a stream as raw PCM (no lossy re-encode).
 * Returns { t0 (AudioContext time it started), stop() -> { L, R, frames, sr, t0 } }.
 */
export async function recorder(tracks, onLevel = () => {}) {
  await ac.resume();
  workletReady ||= ac.audioWorklet.addModule(URL.createObjectURL(new Blob([WORKLET], { type: "text/javascript" })));
  await workletReady;
  const node = new AudioWorkletNode(ac, "rec", { numberOfInputs: 1, numberOfOutputs: 1, outputChannelCount: [2], channelCount: 2, channelCountMode: "explicit" });
  const input = ac.createMediaStreamSource(new MediaStream(tracks));
  const sink = ac.createGain();
  sink.gain.value = 0; // the tab already plays its own sound; this only keeps the recorder running
  input.connect(node).connect(sink).connect(ac.destination);
  const c = { l: [], r: [], frames: 0, t0: ac.currentTime };
  let onflush = null;
  node.port.onmessage = (e) => {
    const { l, r, pk, flush } = e.data;
    c.l.push(l); c.r.push(r); c.frames += l.length;
    onLevel(pk);
    if (flush && onflush) onflush();
  };
  return {
    t0: c.t0,
    async stop() {
      await new Promise((res) => { onflush = res; node.port.postMessage("flush"); setTimeout(res, 500); });
      input.disconnect(); node.disconnect(); sink.disconnect();
      const join = (parts) => { const o = new Float32Array(c.frames); let k = 0; for (const p of parts) { o.set(p.subarray(0, Math.min(p.length, c.frames - k)), k); k += p.length; } return o; };
      return { L: join(c.l), R: join(c.r), frames: c.frames, sr: ac.sampleRate, t0: c.t0 };
    },
  };
}

export const audioNow = () => ac.currentTime;

/**
 * Turn a recording into a source: silence trimmed off both ends, stored as WAV.
 * marks: { a, b } in seconds from the start of the recording, to preselect.
 */
export async function addRecording(rec, name, marks = null) {
  const { L, R, frames, sr } = rec;
  const loud = (i) => Math.abs(L[i]) > 0.001 || Math.abs(R[i]) > 0.001;
  let a = 0, b = frames;
  while (a < b && !loud(a)) a++;
  while (b > a && !loud(b - 1)) b--;
  a = Math.max(0, a - Math.floor(sr * 0.05));
  b = Math.min(frames, b + Math.floor(sr * 0.25));
  if (b - a < sr) return null;
  const blob = encodeWav([L.subarray(a, b), R.subarray(a, b)], sr);
  const len = (b - a) / sr, cut = a / sr;
  const sel = marks ? { a: clamp(marks.a - cut, 0, len), b: clamp(marks.b - cut, 0, len) } : null;
  const s = await addSource(blob, name, uid(), sel && sel.b - sel.a > 0.5 ? sel : null);
  if (s) { changed(); s.els.root.scrollIntoView({ behavior: "smooth", block: "center" }); }
  return s;
}

/** Record another tab (the user picks it). name: what to call the result. */
export async function startCapture(name = null) {
  if (cap) return;
  if (!navigator.mediaDevices?.getDisplayMedia) return capStatus("This browser can't capture tab audio. Use Chrome or Edge on a computer.");
  let stream;
  try {
    stream = await navigator.mediaDevices.getDisplayMedia({
      video: true,
      audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false, suppressLocalAudioPlayback: false },
      preferCurrentTab: false, selfBrowserSurface: "exclude", systemAudio: "include", surfaceSwitching: "include",
    });
  } catch {
    return capStatus("Capture cancelled.");
  }
  const tracks = stream.getAudioTracks();
  if (!tracks.length) {
    stream.getTracks().forEach((t) => t.stop());
    return capStatus("No audio came through: pick a tab and leave “Also share tab audio” ticked.");
  }
  const rec = await recorder(tracks, (pk) => ($("#cap-meter i").style.width = `${Math.min(100, pk * 100)}%`));
  const c = { stream, rec, name, t0: Date.now() };
  stream.getTracks().forEach((t) => t.addEventListener("ended", () => stopCapture()));
  cap = c;
  const btn = $("#cap-btn");
  btn.textContent = "■ Stop capture";
  btn.classList.add("rec");
  $("#cap-meter").hidden = false;
  c.timer = setInterval(() => capStatus(`Recording ${fmt((Date.now() - c.t0) / 1000, true)}… press play in the other tab.`), 250);
  $("#cap-btn").scrollIntoView({ behavior: "smooth", block: "center" });
}

async function stopCapture() {
  const c = cap;
  if (!c) return;
  cap = null;
  clearInterval(c.timer);
  const rec = await c.rec.stop();
  c.stream.getTracks().forEach((t) => t.stop());
  const btn = $("#cap-btn");
  btn.textContent = "● Capture tab audio";
  btn.classList.remove("rec");
  $("#cap-meter").hidden = true;
  const when = new Date();
  const name = c.name || `Tab capture ${when.toLocaleDateString()} ${when.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}`;
  capStatus("Saving…");
  const s = await addRecording(rec, name);
  capStatus(s ? `Captured ${fmt(s.buffer.duration, true)}.${c.name ? "" : " Rename it with ✎."}` : "Nothing was recorded: no sound reached the capture. Was the tab playing?");
}

function capStatus(t) { $("#cap-status").textContent = t; }

/* ───────── wiring ───────── */

function status(t) { $("#mix-info").textContent = t; }

function changed() {
  const has = state.clips.length > 0;
  $("#clips").hidden = !has;
  $("#timeline").hidden = !has;
  $("#clips-empty").hidden = has;
  for (const id of ["#mix-play", "#ex-wav", "#ex-mp3"]) $(id).disabled = !has;
  clipRows();
  const { total } = layout(state.clips.map((c) => ({ dur: c.end - c.start, xf: c.xf })), state.settings);
  if (has) status(`${state.clips.length} clip${state.clips.length > 1 ? "s" : ""} · ${fmt(total, true)}`);
  else status("");
  state.sources.forEach(drawWave);
  drawTimeline();
  save();
}

function bindSettings() {
  const st = state.settings;
  const bind = (id, key, get = (e) => e.value, set = (e, v) => (e.value = v)) => {
    const e = $(id);
    set(e, st[key]);
    e.addEventListener("change", () => { st[key] = get(e); changed(); });
  };
  const num = (e) => Math.max(0, parseFloat(e.value) || 0);
  bind("#s-xf", "xf", num);
  bind("#s-in", "fadeIn", num);
  bind("#s-out", "fadeOut", num);
  bind("#s-curve", "curve");
  bind("#s-match", "match", (e) => e.checked, (e, v) => (e.checked = v));
  bind("#s-norm", "normalize", (e) => e.checked, (e, v) => (e.checked = v));
  bind("#s-kbps", "kbps", (e) => parseInt(e.value, 10));
  bind("#s-name", "name", (e) => e.value.trim());
}

async function addFiles(files) {
  for (const f of files) {
    status(`Reading ${f.name}…`);
    await addSource(f, f.name.replace(/\.[^.]+$/, ""));
  }
  changed();
}

export async function initEditor() {
  try { db = await openDB(); } catch { status("Browser storage is unavailable: the project won't survive a reload."); }
  if (db) {
    const project = (await idb("kv", "readonly", (st) => st.get("project")).catch(() => null)) || {};
    const stored = (await idb("sources", "readonly", (st) => st.getAll()).catch(() => [])) || [];
    Object.assign(state.settings, project.settings || {});
    const meta = new Map((project.sources || []).map((s) => [s.id, s]));
    const order = (project.sources || []).map((s) => s.id);
    stored.sort((x, y) => (order.indexOf(x.id) + 1 || 1e9) - (order.indexOf(y.id) + 1 || 1e9));
    for (const rec of stored) {
      status(`Loading ${rec.name}…`);
      const m = meta.get(rec.id);
      await addSource(rec.blob, m?.name || rec.name, rec.id, m?.sel, false);
    }
    const ids = new Set(state.sources.map((s) => s.id));
    state.clips = (project.clips || []).filter((c) => ids.has(c.src));
  }
  loading = false;
  bindSettings();

  $("#file-in").addEventListener("change", (e) => { addFiles([...e.target.files]); e.target.value = ""; });
  const drop = $("#drop");
  for (const t of ["dragenter", "dragover"]) drop.addEventListener(t, (e) => { e.preventDefault(); drop.classList.add("over"); });
  for (const t of ["dragleave", "drop"]) drop.addEventListener(t, () => drop.classList.remove("over"));
  drop.addEventListener("drop", (e) => { e.preventDefault(); addFiles([...e.dataTransfer.files].filter((f) => /^(audio|video)\//.test(f.type) || /\.(mp3|m4a|aac|wav|ogg|oga|opus|flac|webm|mp4)$/i.test(f.name))); });
  $("#cap-btn").addEventListener("click", () => (cap ? stopCapture() : startCapture()));
  $("#mix-play").addEventListener("click", () => previewFrom(0));
  $("#mix-stop").addEventListener("click", stop);
  $("#timeline").addEventListener("click", async (e) => {
    const r = e.currentTarget.getBoundingClientRect();
    const { total } = layout(state.clips.map((c) => ({ dur: c.end - c.start, xf: c.xf })), state.settings);
    previewFrom(((e.clientX - r.left) / r.width) * total);
  });
  $("#ex-wav").addEventListener("click", () => exportAs("wav"));
  $("#ex-mp3").addEventListener("click", () => exportAs("mp3"));
  $("#proj-clear").addEventListener("click", async () => {
    if (!confirm("Remove every source and clip from this browser?")) return;
    stop();
    state.sources.forEach((s) => s.els.root.remove());
    state.sources = []; state.clips = [];
    if (db) { await idb("sources", "readwrite", (st) => st.clear()); await idb("kv", "readwrite", (st) => st.clear()); }
    changed();
  });
  new ResizeObserver(() => { state.sources.forEach(drawWave); drawTimeline(); }).observe($("#editor"));
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => { state.sources.forEach(drawWave); drawTimeline(); });
  changed();
}

// test hook for the headless check
window.__mixer = { state, getMix, addSource, layout };
