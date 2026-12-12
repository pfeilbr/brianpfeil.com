#!/usr/bin/env python3
"""A local picker for the photos and videos on /mountain-biking/.

  make mtb-picker        # http://127.0.0.1:8791, opened in a new Chrome window

Left: every spot on the page that shows media (the top video, each place, each city, each bike, gear item and
tip) with what it shows now. Right: everything there is to choose from: every video and photo already on
/media/ (played from the site's CDN), the page's own photos (tools/mtb/src/) and the screened candidates in
tools/mtb/src/_candidates/ (candidates.json: only frames with nobody else in them). Click a spot, then click
items to add or remove them; drag to reorder. "Save" writes tools/mtb/page.yaml (reels:, photos:, hero:, and
photos: at the bottom for newly picked candidates, whose files are copied into tools/mtb/src/) and runs the
preview build, so http://localhost:1313/mountain-biking/ shows the result. Nothing is uploaded or pushed.

It only listens on 127.0.0.1 and only writes inside tools/mtb/, data/mtb.json and static/mtb-local/.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import re
import shutil
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402

SRC = HERE / "src"
CANDS = SRC / "_candidates"
PORT = 8791
PREVIEW = "http://localhost:1313/mountain-biking/"
# The sections whose entries show media, in page order, and where an entry without a name gets its title.
MEDIA_SECTIONS = (("places", "Where I ride", None), ("city", "City riding", "mtb_city_{k}"),
                  ("bikes", "Bikes", "mtb_bike_{k}_name"), ("gear", "Gear", "mtb_gear_{k}"),
                  ("tips", "Tips", "mtb_tip_{k}"))  # fmt: skip
IMAGE_TYPES = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}
SAFE_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
LOCK = threading.Lock()


# --- pure: page + picks -> page ---------------------------------------------------------------------------------

def slot_id(section: str, key: str) -> str:
    return f"{section}/{key}"


def find_entry(page: dict, sid: str):
    section, _, key = sid.partition("/")
    for e in page.get(section) or []:
        if isinstance(e, dict) and e.get("key") == key:
            return e
    return None


def split_refs(refs: list[str], reel_ids: set[str]) -> tuple[list[str], list[str]]:
    """A slot's refs in picked order -> (photos, reels), each ref once."""
    refs = list(dict.fromkeys(str(r) for r in refs))
    return [r for r in refs if r not in reel_ids], [r for r in refs if r in reel_ids]


def apply_picks(page: dict, picks: dict, reel_ids: set[str], cands: dict[str, dict]) -> tuple[dict, dict[str, str], list[str]]:
    """The page with the picked media in place. picks = {"hero": ref or None, "slots": {"places/<key>": [refs]}}.
    A ref is a reel's shortcode, a page photo id, ig:<shortcode>/<n>, or cand:<id> for a candidate, which becomes
    a page photo. Returns (page, {photo id: candidate file to copy into src/}, problems)."""
    page = json.loads(json.dumps(page))  # a deep copy, and proof it is plain data
    copies: dict[str, str] = {}
    problems: list[str] = []
    photos = page.setdefault("photos", {}) or {}
    page["photos"] = photos

    def resolve(ref: str) -> str | None:
        if not ref.startswith("cand:"):
            return ref
        cid = ref[5:]
        c = cands.get(cid)
        if c is None or not build.PHOTO_ID.match(cid):
            problems.append(f"unknown candidate {cid}")
            return None
        if cid not in photos:
            photos[cid] = {"src": f"tools/mtb/src/{cid}{Path(c['file']).suffix.lower()}"}
            copies[cid] = c["file"]
        return cid

    for sid, refs in (picks.get("slots") or {}).items():
        e = find_entry(page, sid)
        if e is None or sid.partition("/")[0] not in {s for s, _, _ in MEDIA_SECTIONS}:
            problems.append(f"unknown spot {sid}")
            continue
        got = [r for r in (resolve(str(r)) for r in refs or []) if r]
        e_photos, e_reels = split_refs(got, reel_ids)
        for field, value in (("reels", e_reels), ("photos", e_photos)):
            if value:
                e[field] = value
            else:
                e.pop(field, None)

    if "hero" in picks:
        ref = picks["hero"]
        if ref is None:
            page.pop("hero", None)
        elif str(ref) in reel_ids:
            page["hero"] = {"reel": str(ref)}
        else:
            problems.append("the top of the page takes a video")
    return page, copies, problems


def lead_index(items: list[dict]) -> int:
    """Which of a place's items (photos first, then videos, as the page orders them) is shown large: the first
    video, or photo at least 700px wide. -1 = none (the card shows a strip only)."""
    for i, m in enumerate(items):
        if m.get("video") or (m.get("w") or 0) >= 700:
            return i
    return -1


def header_comment(text: str) -> str:
    """The comment lines a page file opens with (kept when the file is rewritten)."""
    out = []
    for line in text.splitlines(keepends=True):
        if not line.startswith("#"):
            break
        out.append(line)
    return "".join(out)


# --- state for the page ------------------------------------------------------------------------------------------

def en_strings() -> dict[str, str]:
    try:
        import tomllib

        raw = tomllib.loads((REPO / "i18n" / "en.toml").read_text(encoding="utf-8"))
        return {k: v.get("other", "") for k, v in raw.items() if isinstance(v, dict)}
    except Exception:  # titles are a nicety: the keys still show
        return {}


def image_size(path: Path):
    try:
        from PIL import Image, ImageOps

        with Image.open(path) as im:
            return ImageOps.exif_transpose(im).size
    except Exception:
        return (None, None)


def load_candidates() -> dict[str, dict]:
    path = CANDS / "candidates.json"
    if not path.exists():
        return {}
    return {c["id"]: c for c in json.loads(path.read_text(encoding="utf-8")) if (CANDS / c["file"]).exists()}


def state() -> dict:
    page = build.read(build.PAGE)
    media = build.read(build.MEDIA)
    index = build.media_index(media)
    base = (media.get("base_url") or build.BASE_URL).rstrip("/") + "/"
    strings = en_strings()
    cands = load_candidates()

    slots = []
    hero = page.get("hero") or {}
    slots.append({"id": "hero", "section": "Top of the page", "title": "The video at the top", "sub": "one video",
                  "single": True, "refs": [str(hero["reel"])] if hero.get("reel") else []})  # fmt: skip
    for section, heading, title_key in MEDIA_SECTIONS:
        for e in page.get(section) or []:
            key = e.get("key")
            title = e.get("name") or (strings.get(title_key.format(k=key.replace("-", "_"))) if title_key else "") or key
            slots.append({"id": slot_id(section, key), "section": heading, "title": title,
                          "sub": e.get("where") or "", "lead": section == "places",
                          "refs": [str(r) for r in (e.get("photos") or [])] + [str(r) for r in (e.get("reels") or [])]})  # fmt: skip

    pool = []
    for code, item in index.items():
        cap = (item.get("caption") or "").strip()
        first = item["media"][0]
        if build.is_reel(item):
            pool.append({"ref": code, "type": "video", "thumb": base + (first.get("poster") or first.get("thumb") or ""),
                         "play": base + first["src"], "w": first.get("w"), "h": first.get("h"),
                         "date": str(item.get("date", "")), "text": cap, "d": round(first.get("duration") or 0),
                         "link": item.get("permalink", "")})  # fmt: skip
        for n, m in enumerate(item["media"]):
            if m.get("kind") == "video":
                continue
            grid = m.get("grid") or []
            pool.append({"ref": f"ig:{code}/{n}", "type": "ig", "thumb": base + (grid[-1] if grid else m.get("thumb") or m["src"]),
                         "full": base + m["src"], "w": m.get("w"), "h": m.get("h"), "date": str(item.get("date", "")),
                         "text": cap, "link": item.get("permalink", "")})  # fmt: skip
    for pid, spec in (page.get("photos") or {}).items():
        src = REPO / spec.get("src", "")
        if not src.exists():
            continue
        w, h = image_size(src)
        pool.append({"ref": pid, "type": "own", "thumb": f"/file/src/{src.name}", "full": f"/file/src/{src.name}",
                     "w": w, "h": h, "date": "", "text": pid.replace("-", " ")})  # fmt: skip
    for cid, c in cands.items():
        if cid in (page.get("photos") or {}):
            continue
        pool.append({"ref": f"cand:{cid}", "type": "cand", "thumb": f"/file/cand/{c['file']}", "full": f"/file/cand/{c['file']}",
                     "w": c.get("w"), "h": c.get("h"), "date": c.get("date", ""),
                     "text": " ".join(str(c.get(k) or "") for k in ("group", "note", "from", "source")).replace("-", " "),
                     "people": c.get("people", ""), "warn": c.get("warn", "")})  # fmt: skip
    return {"slots": slots, "pool": pool, "preview": PREVIEW}


def save(picks: dict) -> dict:
    """Write the picks into page.yaml, copy newly picked candidates into src/ and run the preview build."""
    import yaml

    with LOCK:
        text = build.PAGE.read_text(encoding="utf-8")
        page = yaml.safe_load(text) or {}
        index = build.media_index(build.read(build.MEDIA))
        reel_ids = {code for code, item in index.items() if build.is_reel(item)}
        new, copies, problems = apply_picks(page, picks, reel_ids, load_candidates())
        staged = {pid: CANDS / name for pid, name in copies.items()}
        problems += build.validate(new, index, exists=lambda src: (REPO / src).exists() or Path(src).stem in staged)
        if problems:
            return {"ok": False, "problems": problems}
        for pid, source in staged.items():
            shutil.copy2(source, REPO / new["photos"][pid]["src"])
        build.PAGE.write_text(header_comment(text) + yaml.safe_dump(new, sort_keys=False, allow_unicode=True, width=200), encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            try:
                code = build.main([])
            except SystemExit as e:  # argparse or an explicit exit
                code = e.code or 0
        return {"ok": code == 0, "problems": [] if code == 0 else ["the preview build failed: see the log"],
                "log": out.getvalue().strip(), "copied": sorted(copies)}  # fmt: skip


def add_candidate(name: str, body: bytes) -> dict:
    """A photo B dropped into the picker: saved beside the screened candidates, marked as his own addition."""
    import hashlib

    suffix = Path(name).suffix.lower()
    if suffix not in IMAGE_TYPES:
        return {"ok": False, "problems": [f"{name}: photos only here (jpg, png, webp). Videos on this page play from /media/."]}
    digest = hashlib.sha256(body).hexdigest()
    stem = re.sub(r"[^a-z0-9]+", "-", Path(name).stem.lower()).strip("-")[:40] or "photo"
    cid = f"added-{stem}-{digest[:6]}"
    with LOCK:
        CANDS.mkdir(parents=True, exist_ok=True)
        (CANDS / f"{cid}{suffix}").write_bytes(body)
        w, h = image_size(CANDS / f"{cid}{suffix}")
        if not w:
            (CANDS / f"{cid}{suffix}").unlink()
            return {"ok": False, "problems": [f"{name}: not a readable image"]}
        path = CANDS / "candidates.json"
        rows = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
        rows = [r for r in rows if r["id"] != cid] + [{
            "id": cid, "file": f"{cid}{suffix}", "group": "added", "date": "", "from": "photo", "people": "not screened",
            "warn": "you added this one: check nobody else is in it", "note": Path(name).name, "source": "added in the picker",
            "w": w, "h": h}]  # fmt: skip
        path.write_text(json.dumps(rows, indent=1), encoding="utf-8")
    return {"ok": True, "ref": f"cand:{cid}"}


# --- server ------------------------------------------------------------------------------------------------------

class Handler(BaseHTTPRequestHandler):
    server_version = "mtb-picker"

    def log_message(self, fmt, *args):  # quiet: one line per write only
        if self.command == "POST":
            sys.stderr.write("%s %s\n" % (self.command, self.path))

    def send(self, code: int, body: bytes, ctype: str):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, obj, code: int = 200):
        self.send(code, json.dumps(obj).encode(), "application/json")

    def local(self) -> bool:
        host = (self.headers.get("Host") or "").split(":")[0]
        return host in ("127.0.0.1", "localhost")

    def do_GET(self):
        if not self.local():
            return self.send(403, b"local only", "text/plain")
        path = self.path.split("?")[0]
        if path == "/":
            return self.send(200, PAGE_HTML.encode(), "text/html; charset=utf-8")
        if path == "/api/state":
            return self.send_json(state())
        m = re.match(r"^/file/(src|cand)/([^/]+)$", path)
        if m and SAFE_NAME.match(m.group(2)) and Path(m.group(2)).suffix.lower() in IMAGE_TYPES:
            f = (SRC if m.group(1) == "src" else CANDS) / m.group(2)
            if f.is_file():
                return self.send(200, f.read_bytes(), IMAGE_TYPES[f.suffix.lower()])
        self.send(404, b"not found", "text/plain")

    def do_POST(self):
        # The custom header keeps other web pages out: a browser will not send it cross-site without a
        # preflight, which this server never answers.
        if not self.local() or self.headers.get("X-Mtb-Picker") != "1":
            return self.send(403, b"local only", "text/plain")
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        try:
            if self.path == "/api/save":
                return self.send_json(save(json.loads(body or b"{}")))
            if self.path == "/api/add":
                return self.send_json(add_candidate(unquote(self.headers.get("X-Filename") or "photo.jpg"), body))
        except Exception as e:  # shown in the page, not swallowed
            return self.send_json({"ok": False, "problems": [f"{type(e).__name__}: {e}"]}, 500)
        self.send(404, b"not found", "text/plain")


def open_chrome(url: str) -> None:
    """A new Chrome window on the picker, brought to the front (macOS)."""
    if sys.platform != "darwin":
        print(f"open {url}")
        return
    subprocess.run(["open", "-na", "Google Chrome", "--args", "--new-window", url], check=False)
    subprocess.run(["osascript", "-e", 'tell application "Google Chrome" to activate'], check=False)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--port", type=int, default=PORT)
    ap.add_argument("--no-open", action="store_true", help="do not open a Chrome window")
    a = ap.parse_args(argv)
    try:
        import yaml  # noqa: F401
    except ImportError:
        print("error: needs pyyaml and pillow: uv run --with pillow --with pyyaml tools/mtb/picker.py", file=sys.stderr)
        return 2
    server = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    url = f"http://127.0.0.1:{a.port}/"
    print(f"mountain biking picker: {url} (ctrl-c to stop)", flush=True)
    if not a.no_open:
        threading.Timer(0.4, open_chrome, [url]).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


PAGE_HTML = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mountain biking: pick photos and videos</title>
<style>
:root { --bg:#f6f7f9; --card:#fff; --line:#dfe3e8; --text:#111827; --sub:#5b6472; --accent:#0d7ea8; --accent-bg:#e6f4f9; --warn:#b45309; --ok:#15803d; }
@media (prefers-color-scheme: dark) { :root { --bg:#0f1115; --card:#181b21; --line:#2b303a; --text:#eef0f3; --sub:#a0a8b5; --accent:#4cc3ee; --accent-bg:#11303c; --warn:#fbbf24; --ok:#4ade80; } }
* { box-sizing: border-box; }
html, body { height: 100%; margin: 0; }
body { font: 14px/1.4 -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif; background: var(--bg); color: var(--text); display: flex; flex-direction: column; }
button, input { font: inherit; color: inherit; }
header { display: flex; align-items: center; gap: .75rem; padding: .6rem 1rem; border-bottom: 1px solid var(--line); background: var(--card); flex-wrap: wrap; }
header h1 { font-size: 1rem; margin: 0; }
header .grow { flex: 1; }
#status { color: var(--sub); }
#status.dirty { color: var(--warn); font-weight: 600; }
#status.ok { color: var(--ok); font-weight: 600; }
#status.bad { color: #dc2626; font-weight: 600; }
.btn { border: 1px solid var(--line); background: var(--card); border-radius: 8px; padding: .4rem .8rem; cursor: pointer; text-decoration: none; color: var(--text); }
.btn.primary { background: var(--accent); border-color: var(--accent); color: #fff; font-weight: 600; }
.btn:disabled { opacity: .5; cursor: default; }
main { flex: 1; display: grid; grid-template-columns: minmax(360px, 44%) 1fr; min-height: 0; }
#slots, #poolwrap { overflow-y: auto; padding: .75rem 1rem 4rem; }
#slots { border-right: 1px solid var(--line); }
h2 { font-size: .75rem; letter-spacing: .06em; text-transform: uppercase; color: var(--sub); margin: 1.1rem 0 .4rem; }
h2:first-child { margin-top: 0; }
.slot { background: var(--card); border: 2px solid var(--line); border-radius: 10px; padding: .5rem .6rem; margin-bottom: .5rem; cursor: pointer; }
.slot.active { border-color: var(--accent); background: var(--accent-bg); }
.slot .t { display: flex; gap: .5rem; align-items: baseline; }
.slot .t b { font-size: .95rem; }
.slot .t span { color: var(--sub); font-size: .8rem; }
.slot .t .n { margin-left: auto; }
.row { display: flex; flex-wrap: wrap; gap: 6px; margin-top: .4rem; min-height: 8px; }
.row:empty::after { content: "nothing picked: click here, then click items on the right"; color: var(--sub); font-size: .8rem; }
.th { position: relative; width: 64px; height: 64px; border-radius: 6px; overflow: hidden; background: #0003; flex: none; }
.th img { width: 100%; height: 100%; object-fit: cover; display: block; }
.th .x { position: absolute; top: 2px; right: 2px; width: 18px; height: 18px; border-radius: 9px; border: 0; background: #000b; color: #fff; font-size: 12px; line-height: 18px; padding: 0; cursor: pointer; display: none; }
.th:hover .x { display: block; }
.th.lead { outline: 3px solid var(--accent); outline-offset: -3px; }
.th .tag { position: absolute; left: 0; bottom: 0; background: #000b; color: #fff; font-size: 9px; padding: 1px 4px; border-top-right-radius: 4px; }
.th.drag { opacity: .35; }
.th.over { outline: 3px dashed var(--warn); outline-offset: -3px; }
#tools { position: sticky; top: -0.75rem; z-index: 2; background: var(--bg); padding: .75rem 0 .5rem; display: flex; gap: .4rem; flex-wrap: wrap; align-items: center; }
.chip { border: 1px solid var(--line); background: var(--card); border-radius: 999px; padding: .25rem .7rem; cursor: pointer; }
.chip.on { background: var(--accent); border-color: var(--accent); color: #fff; }
#q { flex: 1; min-width: 160px; border: 1px solid var(--line); background: var(--card); border-radius: 8px; padding: .35rem .6rem; }
#hint { color: var(--sub); margin: 0 0 .6rem; }
#pool { display: grid; grid-template-columns: repeat(auto-fill, minmax(132px, 1fr)); gap: 10px; }
.it { position: relative; background: var(--card); border: 2px solid var(--line); border-radius: 10px; overflow: hidden; cursor: pointer; }
.it.in { border-color: var(--accent); }
.it .im { position: relative; aspect-ratio: 1; background: #0003; }
.it img { width: 100%; height: 100%; object-fit: cover; display: block; }
.it .cap { padding: .3rem .45rem .4rem; font-size: .72rem; color: var(--sub); height: 3.3em; overflow: hidden; }
.it .ck { position: absolute; top: 6px; left: 6px; width: 22px; height: 22px; border-radius: 11px; background: var(--accent); color: #fff; font-weight: 700; display: none; align-items: center; justify-content: center; }
.it.in .ck { display: flex; }
.it .used { position: absolute; top: 6px; right: 6px; background: #000b; color: #fff; font-size: 10px; border-radius: 8px; padding: 1px 6px; }
.it .kind { position: absolute; left: 6px; bottom: 6px; background: #000b; color: #fff; font-size: 10px; border-radius: 8px; padding: 1px 6px; }
.it .zoom { position: absolute; right: 6px; bottom: 6px; width: 24px; height: 24px; border-radius: 12px; border: 0; background: #000b; color: #fff; cursor: pointer; padding: 0; }
.it .warn { color: var(--warn); }
#more { margin: 1rem auto; display: block; }
#drop { border: 2px dashed var(--line); border-radius: 10px; padding: .6rem; text-align: center; color: var(--sub); margin-bottom: .75rem; }
#drop.over { border-color: var(--accent); color: var(--accent); }
#lb { position: fixed; inset: 0; background: #000d; display: none; align-items: center; justify-content: center; z-index: 10; flex-direction: column; gap: .6rem; padding: 1rem; }
#lb.on { display: flex; }
#lb img, #lb video { max-width: 92vw; max-height: 82vh; border-radius: 8px; }
#lb p { color: #fff; max-width: 70ch; text-align: center; margin: 0; white-space: pre-line; }
#log { white-space: pre-wrap; font: 12px ui-monospace, monospace; color: var(--sub); margin: .5rem 0 0; }
</style></head>
<body>
<header>
  <h1>Mountain biking: pick photos and videos</h1>
  <span id="status">loading</span>
  <span class="grow"></span>
  <a class="btn" id="preview" target="_blank" rel="noopener">Open the preview page</a>
  <button class="btn" id="undo" disabled>Undo my changes</button>
  <button class="btn primary" id="save" disabled>Save and rebuild the preview</button>
</header>
<main>
  <section id="slots"></section>
  <section id="poolwrap">
    <div id="tools">
      <button class="chip on" data-f="all">Everything</button>
      <button class="chip" data-f="video">Videos</button>
      <button class="chip" data-f="cand">New photos</button>
      <button class="chip" data-f="own">Photos on the page</button>
      <button class="chip" data-f="ig">Instagram photos</button>
      <button class="chip" id="unused">Not used yet</button>
      <input id="q" type="search" placeholder="Search captions, places, dates (e.g. perkiomen, 2026-10, stairs)">
    </div>
    <p id="hint"></p>
    <div id="drop">Drop your own photos here to add them to the choices (jpg, png, webp)</div>
    <div id="pool"></div>
    <button class="btn" id="more">Show more</button>
    <pre id="log"></pre>
  </section>
</main>
<div id="lb"><div id="lbm"></div><p id="lbt"></p></div>
<script>
(function () {
  "use strict";
  var S = null, byRef = {}, picks = {}, saved = "", active = "hero", filter = "all", unused = false, shown = 120;
  var $ = function (id) { return document.getElementById(id); };
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function post(url, body, headers) {
    return fetch(url, { method: "POST", body: body, headers: Object.assign({ "X-Mtb-Picker": "1" }, headers || {}) }).then(function (r) { return r.json(); });
  }
  function snapshot() { return JSON.stringify(picks); }
  function dirty() { return snapshot() !== saved; }
  function status(text, cls) { var s = $("status"); s.textContent = text; s.className = cls || ""; }
  function refresh() {
    var d = dirty();
    $("save").disabled = !d; $("undo").disabled = !d;
    if (d) status("Unsaved changes", "dirty");
    else if ($("status").className === "dirty") status("No changes");
  }
  function slot(id) { return S.slots.filter(function (s) { return s.id === id; })[0]; }
  function usedCount(ref) { var n = 0; Object.keys(picks).forEach(function (k) { if (picks[k].indexOf(ref) >= 0) n++; }); return n; }
  function item(ref) { return byRef[ref] || { ref: ref, type: "own", thumb: "", text: ref }; }
  function isVideo(ref) { return item(ref).type === "video"; }
  /* The page shows a spot's photos first, then its videos, each in picked order. */
  function ordered(refs) { return refs.filter(function (r) { return !isVideo(r); }).concat(refs.filter(isVideo)); }
  function leadOf(s) {
    if (!s.lead) return -1;
    var o = ordered(picks[s.id]);
    for (var i = 0; i < o.length; i++) { var m = item(o[i]); if (m.type === "video" || (m.w || 0) >= 700) return i; }
    return -1;
  }

  function drawSlots() {
    var box = $("slots"), last = "", top = box.scrollTop; box.textContent = "";
    S.slots.forEach(function (s) {
      if (s.section !== last) { box.appendChild(el("h2", null, s.section)); last = s.section; }
      var card = el("div", "slot" + (s.id === active ? " active" : "")); card.dataset.id = s.id;
      var t = el("div", "t"); t.appendChild(el("b", null, s.title)); if (s.sub) t.appendChild(el("span", null, s.sub));
      var refs = ordered(picks[s.id]);
      t.appendChild(el("span", "n", refs.length ? refs.length + (refs.length === 1 ? " item" : " items") : ""));
      card.appendChild(t);
      var row = el("div", "row"), lead = leadOf(s);
      refs.forEach(function (ref, i) {
        var m = item(ref), th = el("div", "th" + (i === lead ? " lead" : "")); th.draggable = true; th.dataset.ref = ref;
        var img = el("img"); img.src = m.thumb; img.loading = "lazy"; img.alt = ""; th.appendChild(img);
        var tag = i === lead ? "BIG" : m.type === "video" ? "▶" : (m.w && m.w < 700 ? m.w + "px" : "");
        if (tag) th.appendChild(el("span", "tag", tag));
        var x = el("button", "x", "×"); x.title = "Remove";
        x.onclick = function (ev) { ev.stopPropagation(); picks[s.id] = picks[s.id].filter(function (r) { return r !== ref; }); draw(); };
        th.appendChild(x);
        th.ondragstart = function (ev) { ev.dataTransfer.setData("text/plain", s.id + "|" + ref); th.classList.add("drag"); };
        th.ondragend = function () { th.classList.remove("drag"); };
        th.ondragover = function (ev) { ev.preventDefault(); th.classList.add("over"); };
        th.ondragleave = function () { th.classList.remove("over"); };
        th.ondrop = function (ev) {
          ev.preventDefault(); ev.stopPropagation(); th.classList.remove("over");
          var d = (ev.dataTransfer.getData("text/plain") || "").split("|");
          if (d[0] !== s.id || d[1] === ref) return;
          var list = ordered(picks[s.id]).filter(function (r) { return r !== d[1]; });
          list.splice(list.indexOf(ref), 0, d[1]); picks[s.id] = list; draw();
        };
        row.appendChild(th);
      });
      card.appendChild(row);
      card.onclick = function () { active = s.id; shown = 120; draw(); };
      box.appendChild(card);
    });
    box.scrollTop = top;
  }

  function words(text) { return (text || "").toLowerCase().split(/[^a-z0-9]+/).filter(function (w) { return w.length > 2 && ["the", "and", "park", "trail", "state", "with"].indexOf(w) < 0; }); }
  function score(m, want) { if (!want.length) return 0; var t = (m.text + " " + m.ref).toLowerCase(), n = 0; want.forEach(function (w) { if (t.indexOf(w) >= 0) n++; }); return n; }

  function drawPool() {
    var s = slot(active), q = $("q").value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    var want = s && s.id !== "hero" ? words(s.title + " " + s.id.split("/")[1]) : [];
    var mine = picks[active] || [];
    var list = S.pool.filter(function (m) {
      if (s && s.single && m.type !== "video") return false;
      if (filter !== "all" && m.type !== filter) return false;
      if (unused && usedCount(m.ref)) return false;
      var t = (m.text + " " + m.date + " " + m.ref).toLowerCase();
      return q.every(function (w) { return t.indexOf(w) >= 0; });
    });
    list.forEach(function (m) { m._s = (mine.indexOf(m.ref) >= 0 ? 100 : 0) + score(m, want) * 10 + (m.type === "cand" || m.type === "own" ? 1 : 0); });
    list.sort(function (a, b) { return b._s - a._s || (b.date || "").localeCompare(a.date || ""); });
    $("hint").textContent = (s ? "Picking for: " + s.title + (s.single ? " (one video)" : "") + ". " : "") +
      list.length + " to choose from. Click to add or remove; the magnifier opens it large (videos play)." +
      (s && s.lead ? " On a place card the first video or photo at least 700px wide is shown big; the rest sit in a strip." : "");
    var box = $("pool"); box.textContent = "";
    list.slice(0, shown).forEach(function (m) {
      var it = el("div", "it" + (mine.indexOf(m.ref) >= 0 ? " in" : "")), im = el("div", "im");
      var img = el("img"); img.src = m.thumb; img.loading = "lazy"; img.alt = ""; im.appendChild(img);
      im.appendChild(el("span", "ck", "✓"));
      var n = usedCount(m.ref); if (n) im.appendChild(el("span", "used", "on page" + (n > 1 ? " ×" + n : "")));
      im.appendChild(el("span", "kind", m.type === "video" ? "▶ " + (m.d ? Math.floor(m.d / 60) + ":" + ("0" + m.d % 60).slice(-2) : "video") : m.type === "ig" ? "Instagram" : m.type === "cand" ? "new" : "page photo"));
      var z = el("button", "zoom", "⌕"); z.title = "Look at it large";
      z.onclick = function (ev) { ev.stopPropagation(); look(m); };
      im.appendChild(z); it.appendChild(im);
      var cap = el("div", "cap");
      cap.textContent = [m.date, m.w && m.type !== "video" && m.w < 700 ? m.w + "px wide" : "", m.people, (m.text || "").split("\n")[0].slice(0, 70)].filter(Boolean).join(" · ");
      if (m.warn) { cap.appendChild(document.createElement("br")); cap.appendChild(el("span", "warn", "check: " + m.warn)); it.title = "check: " + m.warn; }
      it.appendChild(cap);
      it.onclick = function () {
        if (!s) return;
        var cur = picks[active], i = cur.indexOf(m.ref);
        if (s.single) picks[active] = i >= 0 ? [] : [m.ref];
        else if (i >= 0) cur.splice(i, 1); else cur.push(m.ref);
        draw();
      };
      box.appendChild(it);
    });
    $("more").style.display = list.length > shown ? "block" : "none";
  }

  function look(m) {
    var box = $("lbm"); box.textContent = "";
    var e;
    if (m.type === "video") { e = el("video"); e.src = m.play; e.poster = m.thumb; e.controls = true; e.autoplay = true; e.playsInline = true; }
    else { e = el("img"); e.src = m.full || m.thumb; }
    box.appendChild(e);
    $("lbt").textContent = [m.date, m.w && m.h ? m.w + "×" + m.h : "", m.people, m.warn ? "check: " + m.warn : "", m.text].filter(Boolean).join("\n").slice(0, 500);
    $("lb").classList.add("on");
  }
  $("lb").onclick = function (ev) { if (ev.target.tagName === "VIDEO") return; $("lbm").textContent = ""; $("lb").classList.remove("on"); };
  document.addEventListener("keydown", function (ev) { if (ev.key === "Escape") $("lb").onclick({ target: {} }); });

  function draw() { drawSlots(); drawPool(); refresh(); }

  function load(keep) {
    return fetch("/api/state").then(function (r) { return r.json(); }).then(function (st) {
      S = st; byRef = {}; S.pool.forEach(function (m) { byRef[m.ref] = m; });
      if (!keep) { picks = {}; S.slots.forEach(function (s) { picks[s.id] = s.refs.slice(); }); saved = snapshot(); }
      $("preview").href = S.preview;
      if (!keep) status("No changes");
      draw();
    });
  }

  Array.prototype.forEach.call(document.querySelectorAll(".chip[data-f]"), function (c) {
    c.onclick = function () {
      filter = c.dataset.f; shown = 120;
      Array.prototype.forEach.call(document.querySelectorAll(".chip[data-f]"), function (o) { o.classList.toggle("on", o === c); });
      drawPool();
    };
  });
  $("unused").onclick = function () { unused = !unused; $("unused").classList.toggle("on", unused); drawPool(); };
  $("q").oninput = function () { shown = 120; drawPool(); };
  $("more").onclick = function () { shown += 240; drawPool(); };
  $("undo").onclick = function () { picks = JSON.parse(saved); draw(); status("No changes"); };
  $("save").onclick = function () {
    var slots = {}; S.slots.forEach(function (s) { if (s.id !== "hero") slots[s.id] = ordered(picks[s.id]); });
    $("save").disabled = true; status("Saving and rebuilding…", "dirty");
    post("/api/save", JSON.stringify({ hero: picks.hero[0] || null, slots: slots }), { "Content-Type": "application/json" }).then(function (r) {
      $("log").textContent = (r.problems || []).join("\n") + (r.log ? "\n" + r.log : "");
      if (!r.ok) { status("Not saved: " + (r.problems || ["error"])[0], "bad"); $("save").disabled = false; return; }
      return load(false).then(function () { status("Saved. The preview page is rebuilt.", "ok"); });
    }).catch(function (e) { status("Not saved: " + e, "bad"); $("save").disabled = false; });
  };
  var drop = $("drop");
  ["dragenter", "dragover"].forEach(function (n) { drop.addEventListener(n, function (ev) { ev.preventDefault(); drop.classList.add("over"); }); });
  drop.addEventListener("dragleave", function () { drop.classList.remove("over"); });
  drop.addEventListener("drop", function (ev) {
    ev.preventDefault(); drop.classList.remove("over");
    var files = Array.prototype.slice.call(ev.dataTransfer.files || []), added = [];
    files.reduce(function (p, f) {
      return p.then(function () { return post("/api/add", f, { "X-Filename": encodeURIComponent(f.name) }); }).then(function (r) {
        if (r.ok) added.push(r.ref); else $("log").textContent += (r.problems || []).join("\n") + "\n";
      });
    }, Promise.resolve()).then(function () { return load(true); }).then(function () {
      filter = "cand"; Array.prototype.forEach.call(document.querySelectorAll(".chip[data-f]"), function (o) { o.classList.toggle("on", o.dataset.f === "cand"); });
      $("q").value = "added"; drawPool();
    });
  });
  window.addEventListener("beforeunload", function (ev) { if (S && dirty()) { ev.preventDefault(); ev.returnValue = ""; } });
  load(false).catch(function (e) { status("Could not load: " + e, "bad"); });
})();
</script>
</body></html>
"""

if __name__ == "__main__":
    sys.exit(main())
