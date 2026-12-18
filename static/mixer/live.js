// Live mix: YouTube / YouTube Music links played through two IFrame players,
// with the volume of one faded into the other. Nothing is downloaded.
import { $, el, fmt, parseTime, clamp, uid } from "./util.js";

const STORE = "mixer-live";
const S = { rows: [], xf: 6 }; // row: { key, id, start, end, title }
const isIOS = /iP(hone|ad|od)/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);

let inited = false;
let P = []; // two YT.Player
let active = 0; // index into P of the audible player
let cur = null; // row playing on P[active]
let next = null; // row cued on P[1 - active]
let running = false;
let phase = "idle"; // idle | playing | waiting (for the next player to start) | fading | out
let lead = 0.6; // seconds the next player takes to start; measured each transition
let waitT0 = 0, fadeTimer = 0, tickTimer = 0;
let warm = "no"; // no | warming | ready: the next player is started at volume 0 ahead of time, then paused at its start, so it starts at once when its turn comes
const bad = new Map(); // row key -> reason

/* ───────── parsing and sharing ───────── */

export function videoId(s) {
  s = s.trim();
  if (/^[\w-]{11}$/.test(s)) return s;
  try {
    const u = new URL(s.startsWith("http") ? s : `https://${s}`);
    if (u.hostname === "youtu.be") return u.pathname.slice(1, 12) || null;
    if (!/(^|\.)youtube(-nocookie)?\.com$/.test(u.hostname)) return null;
    const v = u.searchParams.get("v");
    if (v && /^[\w-]{11}$/.test(v)) return v;
    const m = u.pathname.match(/^\/(?:shorts|embed|live|v)\/([\w-]{11})/);
    return m ? m[1] : null;
  } catch {
    return null;
  }
}

/** "https://music.youtube.com/watch?v=abc&t=45 1:05 2:30" -> { id, start, end } */
export function parseLine(line) {
  const parts = line.trim().split(/\s+/).filter(Boolean);
  if (!parts.length) return null;
  const id = videoId(parts[0]);
  if (!id) return null;
  let start = 0, end = null;
  try {
    const t = new URL(parts[0].startsWith("http") ? parts[0] : `https://${parts[0]}`).searchParams.get("t");
    if (t) start = parseTime(t) || 0;
  } catch {}
  const times = parts.slice(1).map(parseTime).filter((t) => t != null && !isNaN(t));
  if (times[0] != null) start = times[0];
  if (times[1] != null && times[1] > start) end = times[1];
  return { id, start, end };
}

const b64 = {
  enc: (s) => btoa(String.fromCharCode(...new TextEncoder().encode(s))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, ""),
  dec: (s) => new TextDecoder().decode(Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/")), (c) => c.charCodeAt(0))),
};

export function encodeMix(rows, xf) {
  return b64.enc(JSON.stringify({ x: xf, r: rows.map((r) => [r.id, r.start, r.end, (r.title || "").slice(0, 80)]) }));
}

export function decodeMix(s) {
  const o = JSON.parse(b64.dec(s));
  return {
    xf: typeof o.x === "number" ? o.x : 6,
    rows: (o.r || []).filter((r) => /^[\w-]{11}$/.test(r[0])).map(([id, start, end, title]) => ({ id, start: +start || 0, end: end == null ? null : +end, title: title || "" })),
  };
}

function persist() {
  localStorage.setItem(STORE, JSON.stringify({ xf: S.xf, rows: S.rows.map(({ id, start, end, title }) => ({ id, start, end, title })) }));
}

/* ───────── rows ───────── */

const withKey = (r) => ({ key: uid(), ...r });

function addRows(rows) {
  for (const r of rows) {
    const row = withKey(r);
    S.rows.push(row);
    if (!row.title) fetchTitle(row);
  }
  changed();
}

async function fetchTitle(row) {
  try {
    const r = await fetch(`https://www.youtube.com/oembed?format=json&url=${encodeURIComponent(`https://www.youtube.com/watch?v=${row.id}`)}`);
    if (r.ok) { row.title = (await r.json()).title || ""; changed(); }
    else if (r.status === 401 || r.status === 403) { bad.set(row.key, "embedding is turned off for this video"); changed(); }
    else if (r.status === 404 || r.status === 400) { bad.set(row.key, "video not found or private"); changed(); }
  } catch {}
}

function renderRows() {
  const body = $("#lv-rows tbody");
  body.textContent = "";
  S.rows.forEach((r, i) => {
    const time = (key) => {
      const inp = el("input", { class: "t", type: "text", placeholder: key === "end" ? "end" : "0:00" });
      inp.value = r[key] == null ? "" : fmt(r[key]);
      inp.addEventListener("change", () => {
        const t = parseTime(inp.value);
        if (t == null && key === "end") r.end = null;
        else if (t != null && !isNaN(t)) r[key] = Math.max(0, t);
        changed();
        if (running && r === next) cueNext();
      });
      return inp;
    };
    const why = bad.get(r.key);
    body.append(el("tr", { class: [r === cur && running ? "now" : "", why ? "bad" : ""].join(" ").trim() || null, title: why ? `Skipped: ${why}` : null },
      el("td", { text: String(i + 1) }),
      el("td", { class: "name" }, el("a", { href: `https://music.youtube.com/watch?v=${r.id}`, target: "_blank", rel: "noopener", text: (why ? "⚠ " : "") + (r.title || r.id) })),
      el("td", {}, time("start")),
      el("td", {}, time("end")),
      el("td", { class: "acts" },
        el("button", { class: "icon", title: "Play from here", text: "▶", disabled: !!why, onclick: () => playFrom(r) }),
        el("button", { class: "icon", title: "Move up", text: "↑", disabled: i === 0, onclick: () => move(i, -1) }),
        el("button", { class: "icon", title: "Move down", text: "↓", disabled: i === S.rows.length - 1, onclick: () => move(i, 1) }),
        el("button", { class: "icon", title: "Remove", text: "✕", onclick: () => remove(i) }))));
  });
}

function move(i, d) {
  const [r] = S.rows.splice(i, 1);
  S.rows.splice(i + d, 0, r);
  changed();
  if (running && phase === "playing") cueNext();
}

function remove(i) {
  const [r] = S.rows.splice(i, 1);
  changed();
  if (running && r === cur) fadeToNext();
  else if (running && phase === "playing") cueNext();
}

function changed() {
  const has = S.rows.length > 0;
  $("#lv-rows").hidden = !has;
  for (const id of ["#lv-play", "#lv-share"]) $(id).disabled = !has;
  renderRows();
  persist();
}

/* ───────── engine ───────── */

function loadApi() {
  return new Promise((res, rej) => {
    if (window.YT?.Player) return res();
    const prev = window.onYouTubeIframeAPIReady;
    window.onYouTubeIframeAPIReady = () => { prev?.(); res(); };
    document.head.append(el("script", { src: "https://www.youtube.com/iframe_api", onerror: () => rej(new Error("YouTube's player didn't load (blocked by an extension or network?)")) }));
  });
}

async function ensurePlayers() {
  if (P.length) return;
  await loadApi();
  const make = (elId, n) => new Promise((res) => {
    const p = new YT.Player(elId, {
      width: 356, height: 200,
      playerVars: { playsinline: 1, rel: 0 },
      events: { onReady: () => res(p), onStateChange: (e) => onState(n, e.data), onError: (e) => onError(n, e.data) },
    });
  });
  P = await Promise.all([make("yt-a", 0), make("yt-b", 1)]);
  P.forEach((p) => p.getIframe().setAttribute("title", "YouTube player"));
}

const playable = (r) => r && !bad.has(r.key);

function rowAfter(r) {
  const i = S.rows.indexOf(r);
  for (let k = i + 1; k < S.rows.length; k++) if (playable(S.rows[k])) return S.rows[k];
  return null;
}

function highlight() {
  document.querySelectorAll(".pl").forEach((d, i) => d.classList.toggle("on", running && i === active));
  renderRows();
}

function status(t) { $("#lv-status").textContent = t; }

function describe() {
  if (!cur) return "";
  const i = S.rows.indexOf(cur) + 1;
  return `Now ${i}/${S.rows.length}: ${cur.title || cur.id}${next ? ` · next: ${next.title || next.id}` : " · last track"}`;
}

async function playFrom(row) {
  if (!playable(row)) row = S.rows.find(playable);
  if (!row) return status("Nothing playable in the list.");
  try { await ensurePlayers(); } catch (e) { return status(e.message); }
  halt();
  running = true;
  phase = "playing";
  cur = row;
  P[active].setVolume(100);
  P[active].loadVideoById({ videoId: row.id, startSeconds: row.start || 0 });
  cueNext();
  for (const id of ["#lv-next", "#lv-stop"]) $(id).disabled = false;
  $("#lv-play").textContent = "↺ Restart";
  tickTimer = setInterval(tick, 100);
  highlight();
  status(describe());
}

function cueNext() {
  next = rowAfter(cur);
  warm = "no";
  const o = P[1 - active];
  if (next) o.cueVideoById({ videoId: next.id, startSeconds: next.start || 0 });
  else o.stopVideo();
  status(describe());
}

function curEnd() {
  const d = P[active].getDuration?.() || 0;
  if (cur.end != null) return d ? Math.min(cur.end, d) : cur.end;
  return d || null;
}

const xfLen = () => (isIOS ? 0 : S.xf);

function tick() {
  if (!running || !cur) return;
  const p = P[active];
  const t = p.getCurrentTime?.() || 0;
  const end = curEnd();
  if (!end) return;
  const start = cur.start || 0;
  $("#lv-prog").style.width = `${clamp((t - start) / Math.max(0.1, end - start), 0, 1) * 100}%`;
  if (phase === "playing") {
    if (next && warm === "no" && t >= end - xfLen() - 12) {
      warm = "warming";
      P[1 - active].setVolume(0);
      P[1 - active].playVideo();
    }
    if (next && t >= end - xfLen() - lead) fadeToNext();
    else if (!next && t >= end - Math.min(xfLen(), 3)) fadeOut(end - t);
  }
  // The next one is slow to start (buffering, an ad): don't let this one run on past its end.
  if (phase === "waiting" && (t >= end || performance.now() - waitT0 > 8000)) startFade();
}

function fadeToNext() {
  if (!running || phase === "waiting" || phase === "fading") return;
  if (!next) return fadeOut(Math.min(xfLen(), 3));
  phase = "waiting";
  waitT0 = performance.now();
  const o = P[1 - active];
  o.setVolume(isIOS ? 100 : 0);
  o.playVideo();
}

function onState(n, s) {
  if (!running) return;
  if (n === 1 - active && warm === "warming" && phase === "playing" && s === YT.PlayerState.PLAYING) {
    const o = P[n];
    o.pauseVideo();
    o.seekTo(next ? next.start || 0 : 0, true);
    warm = "ready";
    return;
  }
  if (n === 1 - active && phase === "waiting" && s === YT.PlayerState.PLAYING) {
    lead = clamp((performance.now() - waitT0) / 1000 + 0.1, 0.2, 3);
    startFade();
  }
  if (n === active && s === YT.PlayerState.ENDED && phase === "playing") {
    if (next) fadeToNext();
    else finish();
  }
}

function startFade() {
  if (phase === "fading") return;
  phase = "fading";
  const a = P[active], b = P[1 - active];
  const dur = xfLen() * 1000;
  const t0 = performance.now();
  clearInterval(fadeTimer);
  const step = () => {
    const x = dur ? clamp((performance.now() - t0) / dur, 0, 1) : 1;
    // equal power: the two volumes' squares always add to 100²
    a.setVolume(Math.round(100 * Math.cos((x * Math.PI) / 2)));
    b.setVolume(Math.round(100 * Math.sin((x * Math.PI) / 2)));
    if (x < 1) return;
    clearInterval(fadeTimer);
    a.pauseVideo();
    active = 1 - active;
    cur = next;
    phase = "playing";
    cueNext();
    highlight();
  };
  step();
  if (dur) fadeTimer = setInterval(step, 50);
}

function fadeOut(seconds) {
  if (phase === "out") return;
  phase = "out";
  const a = P[active];
  const dur = Math.max(0, seconds) * 1000;
  const t0 = performance.now();
  clearInterval(fadeTimer);
  fadeTimer = setInterval(() => {
    const x = dur ? clamp((performance.now() - t0) / dur, 0, 1) : 1;
    a.setVolume(Math.round(100 * Math.cos((x * Math.PI) / 2)));
    if (x >= 1) finish();
  }, 50);
  if (!dur) finish();
}

function onError(n, code) {
  const row = n === active ? cur : next;
  if (!row) return;
  const why = code === 101 || code === 150 ? "embedding is turned off for this video"
    : code === 100 ? "video not found or private"
    : code === 2 ? "bad video id" : "the player can't play it";
  bad.set(row.key, why);
  renderRows();
  if (!running) return;
  if (n === active && row === cur) {
    const after = rowAfter(cur);
    if (after) { status(`Skipped “${row.title || row.id}”: ${why}.`); P[active].loadVideoById({ videoId: after.id, startSeconds: after.start || 0 }); cur = after; P[active].setVolume(100); phase = "playing"; cueNext(); highlight(); }
    else finish();
  } else {
    if (phase === "waiting") phase = "playing";
    cueNext();
  }
}

function halt() {
  clearInterval(tickTimer);
  clearInterval(fadeTimer);
  P.forEach((p) => { p.pauseVideo(); p.setVolume(100); });
  running = false;
  phase = "idle";
}

function finish() {
  halt();
  cur = next = null;
  $("#lv-prog").style.width = "0";
  for (const id of ["#lv-next", "#lv-stop"]) $(id).disabled = true;
  $("#lv-play").textContent = "▶ Play";
  highlight();
  status("");
}

/* ───────── wiring ───────── */

export function initLive() {
  if (inited) return;
  inited = true;
  let loaded = null;
  if (location.hash.startsWith("#live=")) {
    try { loaded = decodeMix(location.hash.slice(6)); } catch { status("That share link is damaged."); }
  }
  if (!loaded) {
    try { loaded = JSON.parse(localStorage.getItem(STORE) || "null"); } catch {}
  }
  if (loaded) {
    S.xf = loaded.xf ?? S.xf;
    S.rows = (loaded.rows || []).map(withKey);
  }
  const xf = $("#lv-xf");
  xf.value = S.xf;
  xf.addEventListener("change", () => { S.xf = clamp(parseFloat(xf.value) || 0, 0, 30); xf.value = S.xf; persist(); });
  $("#lv-ios").hidden = !isIOS;

  $("#lv-add").addEventListener("click", () => {
    const lines = $("#lv-paste").value.split(/\n+/).filter((l) => l.trim());
    const rows = lines.map(parseLine);
    const ok = rows.filter(Boolean);
    $("#lv-msg").textContent = rows.length - ok.length ? `${rows.length - ok.length} line(s) weren't YouTube links.` : "";
    if (ok.length) { $("#lv-paste").value = ""; addRows(ok); }
  });
  $("#lv-play").addEventListener("click", () => playFrom(S.rows[0]));
  $("#lv-next").addEventListener("click", fadeToNext);
  $("#lv-stop").addEventListener("click", finish);
  $("#lv-share").addEventListener("click", async () => {
    const url = `${location.origin}${location.pathname}#live=${encodeMix(S.rows, S.xf)}`;
    history.replaceState(null, "", url);
    try { await navigator.clipboard.writeText(url); status("Share link copied."); } catch { status("Copy the link from the address bar."); }
  });
  changed();
  S.rows.filter((r) => !r.title).forEach(fetchTitle);
}

// state for the headless check
if (typeof window !== "undefined") window.__lv = () => P.length ? P.map((p, i) => `${i}:${p.getPlayerState()}@${(p.getCurrentTime() || 0).toFixed(1)}v${p.getVolume()}`).join(" ") + ` ${phase} ${warm}` : "";
