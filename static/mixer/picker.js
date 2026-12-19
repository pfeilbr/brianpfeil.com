// Songs from YouTube Music: pick from my playlists (/data/music_tracks.json,
// written weekly by tools/music/refresh.py) or a pasted link, play the song
// here, mark the part you want, and record it into the editor.
//
// Recording "this tab" (getDisplayMedia, preferCurrentTab) is what lets a page
// hear an embedded YouTube player: the iframe's audio can't be read directly.
import { $, el, fmt, parseTime, clamp, loadYouTube } from "./util.js";
import { recorder, addRecording, audioNow, startCapture } from "./editor.js";
import { videoId, addToLive } from "./live.js";

const PAD = 1.5; // seconds recorded either side of in/out, so the clip can be nudged afterwards
const lists = []; // { id, title, kind, by?, tracks: [{ id, title, artist, secs }] }
let player = null, ready = null;
let song = null; // track loaded in the player
let selfStream = null;
let busy = false; // recording
let blocked = false;

const status = (t) => ($("#pk-status").textContent = t);
const label = (t) => (t.artist && !t.title.toLowerCase().includes(t.artist.toLowerCase()) ? `${t.title} — ${t.artist}` : t.title);

/* ───────── track lists ───────── */

async function loadLists() {
  try {
    const r = await fetch("/data/music_tracks.json");
    if (!r.ok) throw new Error(r.status);
    const d = await r.json();
    for (const p of d.playlists || []) {
      lists.push({ ...p, tracks: p.tracks.map(([id, title, artist, secs]) => ({ id, title, artist, secs })) });
    }
  } catch {
    $("#pk-msg").textContent = "Couldn't load the playlists. Paste a song or playlist link instead.";
  }
  fillSelect();
  renderTracks();
}

function fillSelect(selectId = null) {
  const sel = $("#pk-list");
  const all = allTracks();
  sel.textContent = "";
  sel.append(el("option", { value: "*", text: `All playlists (${all.length} songs)` }));
  for (const [kind, name] of [["mine", "My playlists"], ["saved", "Saved playlists"], ["pasted", "Pasted"]]) {
    const ps = lists.filter((p) => p.kind === kind);
    if (!ps.length) continue;
    sel.append(el("optgroup", { label: name }, ps.map((p) => el("option", { value: p.id, text: `${p.title} (${p.tracks.length})` }))));
  }
  if (selectId) sel.value = selectId;
}

function allTracks() {
  const seen = new Map();
  for (const p of lists) for (const t of p.tracks) if (!seen.has(t.id)) seen.set(t.id, t);
  return [...seen.values()];
}

function renderTracks() {
  const which = $("#pk-list").value;
  const q = $("#pk-q").value.trim().toLowerCase();
  const pool = which === "*" ? allTracks() : lists.find((p) => p.id === which)?.tracks || [];
  const hits = q ? pool.filter((t) => `${t.title} ${t.artist}`.toLowerCase().includes(q)) : pool;
  const shown = hits.slice(0, 300);
  const ol = $("#pk-tracks");
  ol.textContent = "";
  for (const t of shown) {
    ol.append(el("li", { class: song && song.id === t.id ? "on" : null },
      el("button", { class: "trk", title: "Load into the player", onclick: () => loadSong(t) },
        el("b", { text: t.title || t.id }),
        el("span", { text: [t.artist, t.secs ? fmt(t.secs, true) : ""].filter(Boolean).join(" · ") })),
      el("button", { class: "icon", title: "Add to Live mix", text: "+♪", onclick: (e) => {
        addToLive([{ id: t.id, title: label(t) }]);
        e.currentTarget.textContent = "✓";
      } })));
  }
  $("#pk-count").textContent = !pool.length ? ""
    : hits.length > shown.length ? `${shown.length} of ${hits.length} shown: filter to narrow`
    : `${hits.length} song${hits.length === 1 ? "" : "s"}`;
}

/** A pasted song or playlist link. */
async function paste() {
  const v = $("#pk-url").value.trim();
  if (!v) return;
  let list = null;
  try { list = new URL(v.startsWith("http") ? v : `https://${v}`).searchParams.get("list"); } catch {}
  const id = videoId(v);
  const msg = $("#pk-msg");
  msg.textContent = "";
  if (list && !id) {
    if (lists.some((p) => p.id === list)) { $("#pk-list").value = list; $("#pk-url").value = ""; return renderTracks(); }
    msg.textContent = "Reading the playlist…";
    const ids = await playlistIds(list);
    if (!ids.length) { msg.textContent = "YouTube didn't list that playlist here (private, or it won't embed). Paste its songs one at a time instead."; return; }
    const p = { id: list, title: `Playlist ${list.slice(0, 10)}…`, kind: "pasted", tracks: ids.map((x) => ({ id: x, title: x, artist: "", secs: null })) };
    lists.push(p);
    fillSelect(list);
    renderTracks();
    msg.textContent = `${ids.length} songs. Fetching titles…`;
    await titles(p.tracks, () => renderTracks());
    msg.textContent = "";
  } else if (id) {
    let p = lists.find((x) => x.kind === "pasted" && x.id === "pasted");
    if (!p) { p = { id: "pasted", title: "Pasted songs", kind: "pasted", tracks: [] }; lists.push(p); }
    let t = allTracks().find((x) => x.id === id);
    if (!t) { t = { id, title: id, artist: "", secs: null }; p.tracks.unshift(t); await titles([t]); }
    fillSelect($("#pk-list").value);
    renderTracks();
    loadSong(t);
  } else {
    msg.textContent = "That isn't a YouTube or YouTube Music link.";
    return;
  }
  $("#pk-url").value = "";
}

/** Video ids of a playlist, through the player (no API key). Fails for playlists that won't embed. */
async function playlistIds(list) {
  await ensurePlayer();
  const helper = await new Promise((res) => {
    const host = el("div");
    $("#pk-helper").append(host);
    const p = new YT.Player(host, { width: 200, height: 200, events: { onReady: () => res(p) } });
  });
  helper.cuePlaylist({ listType: "playlist", list });
  let ids = [];
  for (let i = 0; i < 40 && !ids.length; i++) { await new Promise((r) => setTimeout(r, 200)); ids = helper.getPlaylist() || []; }
  helper.destroy();
  return ids;
}

async function titles(tracks, onEach = () => {}) {
  let i = 0;
  const worker = async () => {
    while (i < tracks.length) {
      const t = tracks[i++];
      try {
        const r = await fetch(`https://www.youtube.com/oembed?format=json&url=${encodeURIComponent(`https://www.youtube.com/watch?v=${t.id}`)}`);
        if (r.ok) { const d = await r.json(); t.title = d.title || t.title; t.artist = (d.author_name || "").replace(/\s*-\s*Topic$|VEVO$/, ""); onEach(t); }
      } catch {}
    }
  };
  await Promise.all(Array.from({ length: 6 }, worker));
}

/* ───────── player ───────── */

function ensurePlayer() {
  return (ready ||= (async () => {
    await loadYouTube();
    await new Promise((res) => {
      player = new YT.Player("yt-rec", {
        width: 356, height: 200,
        playerVars: { playsinline: 1, rel: 0 },
        events: {
          onReady: res,
          onError: (e) => { if ([2, 5, 100, 101, 150].includes(e.data)) showBlocked(e.data); },
          onStateChange: (e) => { if (e.data === YT.PlayerState.PLAYING) { blocked = false; $("#pk-blocked").hidden = true; canRecord(true); } },
        },
      });
    });
    player.getIframe().setAttribute("title", "YouTube player");
  })());
}

function canRecord(on) {
  if (busy) return;
  $("#pk-rec-range").disabled = !on;
  $("#pk-rec-free").disabled = !on;
}

function showBlocked(code) {
  blocked = true;
  canRecord(false);
  $("#pk-blocked").hidden = false;
  $("#pk-blocked-why").textContent = code === 100 ? "This video is private or gone." : "YouTube won't play this song on another site.";
  status("");
}

async function loadSong(t) {
  song = t;
  $("#pk-rec").hidden = false;
  $("#pk-now-title").textContent = t.title || t.id;
  $("#pk-now-artist").textContent = [t.artist, t.secs ? fmt(t.secs, true) : ""].filter(Boolean).join(" · ");
  $("#pk-open").href = `https://music.youtube.com/watch?v=${t.id}`;
  $("#pk-blocked").hidden = true;
  blocked = false;
  canRecord(true);
  $("#pk-in").value = fmt(0);
  $("#pk-out").value = t.secs ? fmt(Math.min(30, t.secs)) : fmt(30);
  status("");
  renderTracks();
  if (matchMedia("(max-width: 900px)").matches) $("#pk-rec").scrollIntoView({ behavior: "smooth", block: "start" });
  try { await ensurePlayer(); } catch (e) { return status(e.message); }
  player.cueVideoById({ videoId: t.id });
}

const now = () => player?.getCurrentTime?.() || 0;

/* ───────── recording this tab ───────── */

async function ensureSelfStream() {
  if (selfStream && selfStream.getAudioTracks().some((t) => t.readyState === "live")) return selfStream;
  if (!navigator.mediaDevices?.getDisplayMedia) throw new Error("This browser can't record a tab. Use Chrome or Edge on a computer.");
  let s;
  try {
    s = await navigator.mediaDevices.getDisplayMedia({
      video: { frameRate: 1, width: 320 },
      audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false, suppressLocalAudioPlayback: false },
      preferCurrentTab: true, selfBrowserSurface: "include", surfaceSwitching: "exclude", systemAudio: "exclude",
    });
  } catch {
    throw new Error("Recording needs permission to share this tab.");
  }
  if (!s.getAudioTracks().length) {
    s.getTracks().forEach((t) => t.stop());
    throw new Error("No audio was shared: choose this tab and leave “Also share tab audio” ticked.");
  }
  s.getTracks().forEach((t) => t.addEventListener("ended", () => { if (selfStream === s) selfStream = null; }));
  return (selfStream = s);
}

function setBusy(on, which = null) {
  busy = on;
  $("#pk-rec-range").disabled = on && which !== "range";
  $("#pk-rec-free").disabled = on && which !== "free";
  $("#pk-rec-range").textContent = on && which === "range" ? "■ Stop" : "● Record in → out";
  $("#pk-rec-free").textContent = on && which === "free" ? "■ Stop and keep" : "● Record from here";
  $("#pk-rec-range").classList.toggle("rec", on && which === "range");
  $("#pk-rec-free").classList.toggle("rec", on && which === "free");
}

let stopRequested = false;

/** Play in-PAD .. out+PAD and record it; the clip lands in the editor with in..out selected. */
async function recordRange() {
  if (busy) { stopRequested = true; return; }
  if (!song) return;
  const a = parseTime($("#pk-in").value), b = parseTime($("#pk-out").value);
  if (a == null || b == null || isNaN(a) || isNaN(b) || b - a < 0.5) return status("Set an in point before the out point.");
  if (blocked) return status("This song won't play here: use the YouTube Music tab below.");
  let rec, stream;
  try { stream = await ensureSelfStream(); } catch (e) { return status(e.message); }
  const t = song;
  setBusy(true, "range");
  stopRequested = false;
  player.pauseVideo();
  player.seekTo(Math.max(0, a - PAD), true);
  rec = await recorder(stream.getAudioTracks());
  player.playVideo();
  let tIn = null, tOut = null;
  const limit = performance.now() + (b - a + 2 * PAD + 20) * 1000;
  await new Promise((res) => {
    const iv = setInterval(() => {
      const p = now(), at = audioNow();
      if (tIn == null && p >= a && player.getPlayerState() === YT.PlayerState.PLAYING) tIn = at - (p - a);
      if (tIn != null && tOut == null && p >= b) tOut = at - (p - b);
      status(`Recording ${fmt(Math.max(0, p - a))} of ${fmt(b - a)}…`);
      if ((tOut != null && p >= b + PAD) || stopRequested || blocked || performance.now() > limit) { clearInterval(iv); res(); }
    }, 20);
  });
  player.pauseVideo();
  const data = await rec.stop();
  setBusy(false);
  if (blocked) return status("");
  if (tIn == null) return status("The song never reached the in point (an ad, or still buffering?). Try again.");
  if (tOut == null) tOut = audioNow() - 0.1;
  status("Saving…");
  const s = await addRecording(data, label(t), { a: tIn - data.t0, b: tOut - data.t0 });
  status(s ? `Added “${s.name}” to Sources with ${fmt(b - a)} selected: + Add clip to use it.` : "Nothing was recorded: no sound reached the recording.");
}

/** Record from wherever the player is until pressed again. */
let free = null;
async function recordFree() {
  if (free) { const f = free; free = null; return finishFree(f); }
  if (!song) return;
  if (blocked) return status("This song won't play here: use the YouTube Music tab below.");
  let stream;
  try { stream = await ensureSelfStream(); } catch (e) { return status(e.message); }
  setBusy(true, "free");
  const rec = await recorder(stream.getAudioTracks());
  player.playVideo();
  const f = { rec, song, t0: performance.now() };
  f.iv = setInterval(() => status(`Recording ${fmt((performance.now() - f.t0) / 1000, true)}… press again to stop.`), 250);
  free = f;
}

async function finishFree(f) {
  clearInterval(f.iv);
  player.pauseVideo();
  const data = await f.rec.stop();
  setBusy(false);
  status("Saving…");
  const s = await addRecording(data, label(f.song));
  status(s ? `Added “${s.name}” to Sources.` : "Nothing was recorded: no sound reached the recording.");
}

/* ───────── wiring ───────── */

export function initPicker() {
  $("#pk-list").addEventListener("change", renderTracks);
  $("#pk-q").addEventListener("input", renderTracks);
  $("#pk-go").addEventListener("click", paste);
  $("#pk-url").addEventListener("keydown", (e) => { if (e.key === "Enter") paste(); });
  $("#pk-set-in").addEventListener("click", () => { $("#pk-in").value = fmt(now()); });
  $("#pk-set-out").addEventListener("click", () => { $("#pk-out").value = fmt(now()); });
  $("#pk-play-in").addEventListener("click", () => {
    const a = parseTime($("#pk-in").value);
    if (a != null && !isNaN(a)) { player.seekTo(a, true); player.playVideo(); }
  });
  for (const id of ["#pk-in", "#pk-out"]) $(id).addEventListener("change", (e) => {
    const t = parseTime(e.target.value);
    e.target.value = t == null || isNaN(t) ? fmt(0) : fmt(clamp(t, 0, song?.secs || 1e5));
  });
  $("#pk-rec-range").addEventListener("click", recordRange);
  $("#pk-rec-free").addEventListener("click", recordFree);
  $("#pk-cap").addEventListener("click", () => startCapture(song ? label(song) : null));
  loadLists();
}
