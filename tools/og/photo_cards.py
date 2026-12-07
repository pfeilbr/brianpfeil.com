#!/usr/bin/env python3
"""Write assets/og/base-<page>.jpg: the share-card backdrop for /media/,
/food/ and /movies/, with four real photos from that page on the right.

A link to one of those pages in a chat or a feed is the whole pitch, and a
text-only card says little about a photo page. The Hugo build may not fetch
from the network (config.yaml `security.http`), so the photos are picked and
composed here, ahead of time, and committed; partials/og-image.html draws the
label, title and name on the left half as on every other card.

Picks: the four newest Instagram items, the first dish of each /food/
section (then the next ones), the first four films on /movies/. Each output
is rewritten only when its bytes change, so a run with nothing new leaves
git clean. Run after the data changes: `make og-photos` (food-combine and
`make refresh` call it).

    uv run --with pillow tools/og/photo_cards.py
"""
import io
import json
import pathlib
import re
import sys
import urllib.request

from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "og"
BASE = OUT / "base.png"
W, H = 1200, 630
PANEL_X = 640           # photos fill x >= PANEL_X; the text column is left of it
COLS, ROWS = 2, 2
GAP = 6
FADE = 90               # px of soft blend from the backdrop into the photos


def media_picks():
    text = (ROOT / "data" / "media.yaml").read_text()
    base = re.search(r"^base_url:\s*(\S+)", text, re.M).group(1)
    # Every item's first media file is listed before the next item's; the
    # grid's first size (or the video thumb) is a square/portrait JPEG.
    picks = []
    for block in re.split(r"^- id: ", text.split("\nitems:\n", 1)[1], flags=re.M)[1:]:
        m = re.search(r"^\s+grid:\s*\n\s+- (\S+)", block, re.M) or re.search(r"^\s+thumb:\s*(\S+)", block, re.M)
        if m:
            picks.append(base + m.group(1))
        if len(picks) == 4:
            break
    return picks


def food_picks():
    data = json.loads((ROOT / "data" / "food.json").read_text())
    sections = [s["items"] for c in data["collections"] for s in c["sections"] if s["items"]]
    picks, i = [], 0
    while len(picks) < 4 and any(i < len(s) for s in sections):
        for s in sections:
            if i < len(s) and len(picks) < 4:
                picks.append(data["base_url"] + s[i]["g"][-1])
        i += 1
    return picks


def movie_picks():
    movies = json.loads((ROOT / "data" / "movies.json").read_text())["movies"]
    return [ROOT / "static" / m["poster"].lstrip("/") for m in movies if m.get("poster")][:4]


def load(src):
    if isinstance(src, pathlib.Path):
        return Image.open(src).convert("RGB")
    req = urllib.request.Request(src, headers={"User-Agent": "brianpfeil.com og-cards"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return Image.open(io.BytesIO(r.read())).convert("RGB")


def cover(img, w, h):
    s = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 3   # keep faces/plates nearer the top
    return img.crop((x, y, x + w, y + h))


def compose(srcs):
    card = Image.open(BASE).convert("RGB")
    pw = W - PANEL_X
    tw, th = (pw - GAP * (COLS - 1)) // COLS, (H - GAP * (ROWS - 1)) // ROWS
    panel = Image.new("RGB", (pw, H), (15, 17, 21))
    for i, src in enumerate(srcs[: COLS * ROWS]):
        x, y = (i % COLS) * (tw + GAP), (i // COLS) * (th + GAP)
        panel.paste(cover(load(src), tw, th), (x, y))
    # Fade the panel's left edge into the backdrop so the seam is soft.
    mask = Image.new("L", (pw, H), 255)
    d = ImageDraw.Draw(mask)
    for x in range(FADE):
        d.line([(x, 0), (x, H)], fill=round(255 * (x / FADE) ** 1.5))
    card.paste(panel, (PANEL_X, 0), mask)
    buf = io.BytesIO()
    card.save(buf, "JPEG", quality=86, optimize=True)
    return buf.getvalue()


def main():
    jobs = {"media": media_picks, "food": food_picks, "movies": movie_picks}
    failed = 0
    for page, pick in jobs.items():
        out = OUT / f"base-{page}.jpg"
        try:
            srcs = pick()
            if len(srcs) < COLS * ROWS:
                raise ValueError(f"only {len(srcs)} photos")
            data = compose(srcs)
        except Exception as e:  # keep the last good card; the page still has one
            print(f"{page}: skipped ({e})", file=sys.stderr)
            failed += 1
            continue
        if out.exists() and out.read_bytes() == data:
            print(f"{page}: unchanged")
        else:
            out.write_bytes(data)
            print(f"{page}: wrote {out.relative_to(ROOT)} ({len(data) // 1024} KB)")
    return 1 if failed == len(jobs) else 0


if __name__ == "__main__":
    sys.exit(main())
