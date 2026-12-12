#!/usr/bin/env python3
"""Build data/mtb.json, the data /mountain-biking/ is drawn from.

tools/mtb/page.yaml is the hand-edited page: the places B rides (by group), the wishlist, city rides, bikes, gear,
tips and transit. Each entry names its reels (Instagram shortcodes, joined from data/media.yaml: those files are
already on the CDN) and its photos: the page's own, listed under `photos:` with a source file, or
`ig:<shortcode>/<n>` for the n-th media (from 0) of an Instagram item. This checks the page file, makes the web
sizes of the page's own photos (WebP 360/720 wide for the grid, 1080 for the viewer, never upscaled, upright, sRGB,
no EXIF) and writes data/mtb.json. File names carry a content hash, so every URL is cached for a year and a re-run
makes and uploads nothing new. Coordinates, notes and source paths never reach the site: the keys in BANNED are
dropped from every entry, at any depth.

  uv run --with pillow --with pyyaml tools/mtb/build.py [--release [--data-only]] [--dry-run] [--date YYYY-MM-DD]
                                                         [--page FILE] [--media FILE] [--out FILE] [--photos DIR]

Without --release this is a preview: the photos stay on this machine (static/mtb-local/, which Hugo serves at
/mtb-local/), the data says "local": true and nothing touches AWS. check_data.py refuses to let that ship.
--release uploads the web sizes to the CDN bucket under mtb/, keeps a copy of every source photo in the media
library's bucket, points the data at the CDN and removes the preview copies. A run that changes nothing writes
nothing, so "updated" only moves when the page does.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PAGE = HERE / "page.yaml"
MEDIA = REPO / "data" / "media.yaml"
DATA = REPO / "data" / "mtb.json"
BUILD = HERE / "build"
LOCAL = REPO / "static" / "mtb-local"
LOCAL_BASE = "/mtb-local/"
LIBRARY = "s3://com.brianpfeil.media/derived/review/mtb-page/src"
BUCKET = "brianpfeil-media01"
PREFIX = "mtb"
BASE_URL = "https://dfalwjniugna7.cloudfront.net/"
CACHE = "public, max-age=31536000, immutable"
GRID = (360, 720)
FULL = 1080
QUALITY = 82
# Never written to data/mtb.json, wherever they sit in page.yaml. (A reel object's own "src" is the one
# exception: it is the video's path on the CDN, taken from data/media.yaml, not from the page file.)
BANNED = frozenset({"lat", "lon", "gps", "src", "note", "source", "evidence"})
SECTIONS = ("places", "wishlist", "city", "bikes", "gear", "tips", "transit")
KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
PHOTO_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")
IG_REF = re.compile(r"^ig:(.+)/(\d+)$")
COLOR = re.compile(r"^#[0-9a-fA-F]{6}$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# --- page + media -> data (no pillow, no pyyaml) ---------------------------------------------------------------

def shortcode(item_id: str) -> str:
    """20261209-DgvQgGmJsLF -> DgvQgGmJsLF (a shortcode may hold a "-" itself)."""
    return str(item_id).split("-", 1)[-1]


def media_index(media: dict) -> dict[str, dict]:
    """data/media.yaml's items by Instagram shortcode."""
    index: dict[str, dict] = {}
    for item in (media or {}).get("items") or []:
        if item.get("media"):
            index.setdefault(shortcode(item["id"]), item)
    return index


def is_reel(item: dict) -> bool:
    return item["media"][0].get("kind") == "video"


def reel(item: dict) -> dict:
    """The page's record for a reel: the item's first media, paths relative to media_base."""
    m = item["media"][0]
    out = {
        "id": shortcode(item["id"]),
        "url": item.get("permalink", ""),
        "date": str(item.get("date", "")),
        "caption": item.get("caption") or "",
        "poster": m.get("poster") or m.get("thumb") or "",
        "src": m["src"],
        "w": m.get("w"),
        "h": m.get("h"),
        "d": round(m.get("duration") or 0),
        "g": list(m.get("grid") or [t for t in [m.get("thumb")] if t]),
    }
    if COLOR.match(str(m.get("color") or "")):
        out["c"] = m["color"]
    return out


def ig_photo(item: dict, n: int) -> dict:
    """The n-th media of an Instagram item as a photo ("m": true = paths are relative to media_base). A video
    is shown by its poster."""
    m = item["media"][n]
    still = (m.get("poster") or m.get("thumb") or "") if m.get("kind") == "video" else m["src"]
    return {"id": f"ig-{shortcode(item['id'])}-{n}", "m": True, "g": list(m.get("grid") or [t for t in [m.get("thumb")] if t]),
            "s": still, "w": m.get("w"), "h": m.get("h")}  # fmt: skip


def photo_record(pid: str, digest: str, w: int, h: int) -> dict:
    """The page's record for one of its own photos, from the source's size (after rotation and crop). No size
    is ever wider than the source: a 480px source gives 360 and 480 wide files, with the 480 one as the full size."""
    widths = [min(x, w) for x in (*GRID, FULL)]
    names = [f"{PREFIX}/{pid}-{digest}-{x}.webp" for x in widths]
    return {"id": pid, "g": names[:2], "s": names[2], "w": widths[2], "h": max(1, round(h * widths[2] / w))}


def clean(value):
    """A copy without the BANNED keys, at any depth (and with YAML dates as text)."""
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items() if str(k) not in BANNED}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if isinstance(value, (datetime.date, datetime.datetime)):
        return value.isoformat()
    return value


def entries(page: dict):
    """(section, entry) for every entry of every list on the page."""
    for section in SECTIONS:
        for e in page.get(section) or []:
            if isinstance(e, dict):
                yield section, e


def label(section: str, e: dict) -> str:
    return f"{section}[{e.get('key', '?')}]"


def refs(page: dict, field: str):
    """(where, ref) for every reel (field "reels") or photo ("photos") the page names, the hero's included."""
    hero = page.get("hero") or {}
    if isinstance(hero, dict) and hero.get(field[:-1]) is not None:
        yield "hero", str(hero[field[:-1]])
    for section, e in entries(page):
        for r in e.get(field) if isinstance(e.get(field), list) else []:
            yield label(section, e), str(r)


def used_photos(page: dict) -> list[str]:
    """The page's own photo ids in use (not the ig: ones), in order, each once."""
    return list(dict.fromkeys(r for _, r in refs(page, "photos") if not r.startswith("ig:")))


def crop_ok(crop) -> bool:
    try:
        x0, y0, x1, y1 = (float(v) for v in crop)
    except (TypeError, ValueError):
        return False
    return 0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1


def link_errors(where: str, value, in_links: bool = False) -> list[str]:
    """Every link (an item of a `links` list, or anything with a `url`: a trail, a transit line) must be https."""
    found = []
    if isinstance(value, dict):
        if in_links or "url" in value:
            url = value.get("url")
            if not (isinstance(url, str) and url.startswith("https://") and len(url) > len("https://")):
                found.append(f"{where}: link without an https URL ({value.get('type') or value.get('name') or 'link'}: {url!r})")
            if in_links and not value.get("type"):
                found.append(f"{where}: link without a type ({url!r})")
        for k, v in value.items():
            found += link_errors(where, v, k == "links")
    elif isinstance(value, list):
        for v in value:
            found += link_errors(where, v, in_links)
    return found


def validate(page: dict, index: dict[str, dict], exists=None) -> list[str]:
    """Everything wrong with the page file, one line each. `exists(src)` says whether a photo's source file is
    there (left out: not checked)."""
    found: list[str] = []
    if not isinstance(page, dict):
        return ["the page file is not a mapping"]
    groups = page.get("groups") or []
    if not isinstance(groups, list):
        found.append("groups: not a list")
        groups = []
    for g in sorted({str(g) for g in groups if groups.count(g) > 1}):
        found.append(f"groups: duplicate key {g}")
    for section in SECTIONS:
        rows = page.get(section) or []
        if not isinstance(rows, list) or any(not isinstance(e, dict) for e in rows):
            found.append(f"{section}: not a list of entries")
            continue
        seen: set[str] = set()
        for e in rows:
            key = e.get("key")
            if not isinstance(key, str) or not KEBAB.match(key):
                found.append(f"{section}: key {key!r} is not kebab-case (a-z, 0-9, -)")
            elif key in seen:
                found.append(f"{section}: duplicate key {key}")
            seen.add(str(key))
            if section == "places" and e.get("group") not in groups:
                found.append(f"{label(section, e)}: group {e.get('group')!r} is not in groups")
            for field in ("reels", "photos", "links", "trails"):
                if e.get(field) is not None and not isinstance(e[field], list):
                    found.append(f"{label(section, e)}: {field} is not a list")
            found += link_errors(label(section, e), e)

    hero = page.get("hero")
    if hero and not (isinstance(hero, dict) and len([k for k in ("reel", "photo") if hero.get(k) is not None]) == 1):
        found.append("hero: needs one of reel: <shortcode> or photo: <photo id>")

    for where, r in refs(page, "reels"):
        if r not in index:
            found.append(f"{where}: unknown reel {r} (not in data/media.yaml)")
        elif not is_reel(index[r]):
            found.append(f"{where}: {r} is not a reel (its first media is a photo; use ig:{r}/0 under photos)")

    photos = page.get("photos") or {}
    if not isinstance(photos, dict):
        found.append("photos: not a mapping of id to {src}")
        photos = {}
    for where, r in refs(page, "photos"):
        if r.startswith("ig:"):
            m = IG_REF.match(r)
            if not m:
                found.append(f"{where}: bad photo reference {r} (want ig:<shortcode>/<n>)")
            elif m.group(1) not in index:
                found.append(f"{where}: unknown photo {r} ({m.group(1)} is not in data/media.yaml)")
            elif int(m.group(2)) >= len(index[m.group(1)]["media"]):
                found.append(f"{where}: unknown photo {r} ({m.group(1)} has {len(index[m.group(1)]['media'])} media, counted from 0)")
        elif r not in photos:
            found.append(f"{where}: unknown photo id {r} (not under photos:)")
    for pid in used_photos(page):
        spec = photos.get(pid)
        if spec is None:
            continue
        if not PHOTO_ID.match(pid):
            found.append(f"photos[{pid}]: the id becomes a file name: letters, digits, - and _ only")
        if not isinstance(spec, dict) or not isinstance(spec.get("src"), str) or not spec["src"]:
            found.append(f"photos[{pid}]: no src")
            continue
        if exists is not None and not exists(spec["src"]):
            found.append(f"photos[{pid}]: missing source file {spec['src']}")
        if spec.get("crop") is not None and not crop_ok(spec["crop"]):
            found.append(f"photos[{pid}]: crop must be [x0, y0, x1, y1] as fractions, 0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1")
    return found


def counts(data: dict) -> dict:
    """The page's totals, from the built data (check_data.py recomputes them the same way)."""
    places = data.get("places") or []
    reels: set[str] = set()
    photos: set[str] = set()
    hero = data.get("hero")
    if hero:
        (photos if "s" in hero else reels).add(hero["id"])
    for section in SECTIONS:
        for e in data.get(section) or []:
            reels.update(r["id"] for r in e.get("reels") or [])
            photos.update(p["id"] for p in e.get("photos") or [])
    return {
        "places": len(places),
        "states": len({str(p["where"]).split()[-1] for p in places if str(p.get("where") or "").strip()}),
        "reels": len(reels),
        "photos": len(photos),
        "trails": sum(len(p.get("trails") or []) for p in places),
    }


def build(page: dict, media: dict, photos: dict[str, dict], photo_base: str, date: str, local: bool = False) -> dict:
    """data/mtb.json for a page file that passed validate(). `photos` maps each of the page's own photo ids to
    its record (photo_record)."""
    index = media_index(media)

    def photo(ref: str) -> dict:
        m = IG_REF.match(ref)
        return ig_photo(index[m.group(1)], int(m.group(2))) if m else dict(photos[ref])

    def entry(section: str, e: dict) -> dict:
        out = clean(e)
        if section == "places" or "reels" in e:
            out["reels"] = [reel(index[str(r)]) for r in e.get("reels") or []]
        if section == "places" or "photos" in e:
            out["photos"] = [photo(str(p)) for p in e.get("photos") or []]
        return out

    out: dict = {"updated": date, "media_base": (media or {}).get("base_url") or BASE_URL, "photo_base": photo_base}
    if local:
        out["local"] = True
    hero = page.get("hero") or {}
    if hero.get("reel") is not None:
        out["hero"] = reel(index[str(hero["reel"])])
    elif hero.get("photo") is not None:
        out["hero"] = photo(str(hero["photo"]))
    out["groups"] = [str(g) for g in page.get("groups") or []]
    for section in SECTIONS:
        out[section] = [entry(section, e) for e in page.get(section) or []]
    out["counts"] = counts(out)
    return out


def render(data: dict) -> str:
    return json.dumps(data, indent=1, ensure_ascii=False) + "\n"


def same(old: dict | None, new: dict) -> bool:
    """Whether the file would come out the same, apart from "updated"."""
    return isinstance(old, dict) and render({**old, "updated": ""}) == render({**new, "updated": ""})


def changed_keys(old: dict | None, new: dict) -> list[str]:
    old = old if isinstance(old, dict) else {}
    return [k for k in dict.fromkeys([*new, *old]) if k != "updated" and old.get(k) != new.get(k)]


# --- files -------------------------------------------------------------------------------------------------------

def read(path: Path) -> dict:
    """A YAML file (or JSON, which the tests use so they need no pyyaml)."""
    text = Path(path).read_text(encoding="utf-8")
    if Path(path).suffix == ".json":
        return json.loads(text)
    import yaml

    return yaml.safe_load(text) or {}


def file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def short_hash(sha: str, crop=None) -> str:
    """The hash in a web size's name: the source's content, plus the crop when there is one (a new crop of the
    same file is a new picture and needs a new URL)."""
    if crop:
        sha = hashlib.sha256((sha + json.dumps([float(v) for v in crop])).encode()).hexdigest()
    return sha[:10]


def crop_box(w: int, h: int, crop) -> tuple[int, int, int, int]:
    if not crop:
        return 0, 0, w, h
    x0, y0, x1, y1 = (float(v) for v in crop)
    left, top = round(x0 * w), round(y0 * h)
    return left, top, max(left + 1, round(x1 * w)), max(top + 1, round(y1 * h))


def photo_size(path: Path, crop=None) -> tuple[int, int]:
    """The source's width and height as it will be shown (EXIF rotation applied, then the crop), read from the
    file's header only."""
    from PIL import Image

    with Image.open(path) as im:
        w, h = im.size
        if im.getexif().get(0x0112) in (5, 6, 7, 8):
            w, h = h, w
    left, top, right, bottom = crop_box(w, h, crop)
    return right - left, bottom - top


def open_photo(path: Path, crop=None):
    """The source's pixels only: upright, sRGB, cropped. None of the file's metadata (EXIF, GPS, colour
    profile) comes along."""
    import io

    from PIL import Image, ImageCms, ImageOps

    with Image.open(path) as f:
        icc = f.info.get("icc_profile")
        im = ImageOps.exif_transpose(f)
        im.load()
    if icc:
        try:
            if im.mode not in ("RGB", "CMYK", "L"):
                im = im.convert("RGB")
            im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile("sRGB"),
                                           outputMode="RGB")  # fmt: skip
        except (ImageCms.PyCMSError, OSError, ValueError):
            pass  # an unreadable profile: take the pixels as they are
    im = im.convert("RGB").crop(crop_box(*im.size, crop))
    bare = Image.new("RGB", im.size)
    bare.paste(im)
    return bare


def derive(photos: dict, used: list[str], root: Path, out: Path, write: bool = True) -> tuple[dict[str, dict], list[str], list[str]]:
    """Web sizes for the page's own photos in use, under out/mtb/. Returns the records by photo id, the files
    that were (or with write=False, would be) made, and one line per photo that could not be read."""
    from PIL import Image

    records: dict[str, dict] = {}
    made: list[str] = []
    errors: list[str] = []
    for pid in used:
        spec = photos[pid]
        src = Path(root) / spec["src"]
        crop = spec.get("crop")
        try:
            rec = photo_record(pid, short_hash(file_hash(src), crop), *photo_size(src, crop))
            names = [n for n in dict.fromkeys([*rec["g"], rec["s"]]) if not (out / n).exists()]
            if names and write:
                im = open_photo(src, crop)
                (out / PREFIX).mkdir(parents=True, exist_ok=True)
                for name in names:
                    w = int(name.rsplit("-", 1)[1].split(".")[0])
                    size = (w, max(1, round(im.height * w / im.width)))
                    (im if size == im.size else im.resize(size, Image.LANCZOS)).save(out / name, "WEBP", quality=QUALITY, method=4)
        except (OSError, ValueError) as e:
            errors.append(f"photos[{pid}]: cannot read {spec['src']} ({e})")
            continue
        records[pid] = rec
        made += names
    return records, made, errors


def stale(out: Path, records: dict[str, dict]) -> list[Path]:
    """Web sizes under out/mtb/ that the page no longer uses."""
    wanted = {n for r in records.values() for n in (*r["g"], r["s"])}
    return sorted(p for p in (out / PREFIX).glob("*.webp") if f"{PREFIX}/{p.name}" not in wanted)


def signed_in() -> bool:
    try:
        return subprocess.run(["aws", "sts", "get-caller-identity"], capture_output=True).returncode == 0
    except FileNotFoundError:
        return False


def upload(out: Path) -> None:
    """The web sizes to the CDN bucket. Names carry a content hash, so only new ones are sent."""
    subprocess.run(["aws", "s3", "sync", str(out / PREFIX), f"s3://{BUCKET}/{PREFIX}/", "--exclude", "*", "--include", "*.webp",
                    "--size-only", "--cache-control", CACHE, "--content-type", "image/webp", "--only-show-errors"], check=True)  # fmt: skip


def source_names(photos: dict, used: list[str], root: Path) -> dict[str, Path]:
    """<id>-<hash><ext> -> source file, for the copies kept in the media library's bucket."""
    out = {}
    for pid in used:
        src = Path(root) / photos[pid]["src"]
        out[f"{pid}-{file_hash(src)[:10]}{src.suffix.lower()}"] = src
    return out


def keep_sources(sources: dict[str, Path]) -> int:
    """A copy of every source photo in the media library's bucket, so none is ever lost. Returns how many were new."""
    ls = subprocess.run(["aws", "s3", "ls", f"{LIBRARY}/"], capture_output=True, text=True)
    if ls.returncode and ls.stderr.strip():  # an empty prefix answers 1 with nothing to say
        raise subprocess.CalledProcessError(ls.returncode, ls.args, ls.stdout, ls.stderr)
    have = {line.split()[-1] for line in ls.stdout.splitlines() if line.strip()}
    new = {name: src for name, src in sources.items() if name not in have}
    for name, src in new.items():
        subprocess.run(["aws", "s3", "cp", str(src), f"{LIBRARY}/{name}", "--only-show-errors"], check=True)
    return len(new)


def rel(path: Path) -> str:
    try:
        return str(Path(path).resolve().relative_to(REPO))
    except ValueError:
        return str(path)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--release", action="store_true", help="upload the photos to the CDN and point the data at it (default: a local preview)")
    ap.add_argument("--data-only", action="store_true", help="with --release: write the data without uploading (the files are already up)")
    ap.add_argument("--dry-run", action="store_true", help="show what would change; write and upload nothing")
    ap.add_argument("--date", default=datetime.date.today().isoformat(), help='"updated", when something changed (default: today)')
    ap.add_argument("--page", type=Path, default=PAGE, help=f"the page file (default {rel(PAGE)})")
    ap.add_argument("--media", type=Path, default=MEDIA, help=f"the Instagram items (default {rel(MEDIA)})")
    ap.add_argument("--out", type=Path, default=None, help=f"the data file to write (default {rel(DATA)})")
    ap.add_argument("--photos", type=Path, default=None,
                    help=f"folder the web sizes go in (default {rel(LOCAL)} for a preview, {rel(BUILD / 'out')} for a release; "
                         "next to --out when that is given, so a trial run never touches static/)")  # fmt: skip
    a = ap.parse_args(argv)
    if a.data_only and not a.release:
        ap.error("--data-only goes with --release (a preview uploads nothing anyway)")
    if not DATE.match(a.date):
        ap.error("--date wants YYYY-MM-DD")
    trial = a.out is not None
    data_path = a.out or DATA
    if a.photos:
        photos_dir = a.photos
    elif trial:
        photos_dir = data_path.parent / ("mtb-out" if a.release else "mtb-local")
    else:
        photos_dir = BUILD / "out" if a.release else LOCAL

    if not a.page.exists():
        print(f"error: no page file at {rel(a.page)}", file=sys.stderr)
        return 1
    try:
        page, media = read(a.page), read(a.media)
    except ImportError:
        print("error: needs pyyaml and pillow: uv run --with pillow --with pyyaml tools/mtb/build.py", file=sys.stderr)
        return 1
    errors = validate(page, media_index(media), lambda src: (REPO / src).is_file())
    if errors:
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        print(f"{rel(a.page)}: {len(errors)} error(s), nothing written", file=sys.stderr)
        return 1
    for key in sorted(set(page) - {"hero", "groups", "photos", *SECTIONS}):
        print(f"note: top-level key {key!r} is not part of the page data and is left out")
    own = page.get("photos") or {}
    used = used_photos(page)
    for pid in sorted(set(own) - set(used)):
        print(f"note: photo {pid} is not used anywhere and is not published")

    upload_too = a.release and not a.data_only and bool(used)
    if upload_too and not a.dry_run and not signed_in():
        print("error: not signed in to AWS: run `aws sso login`, then again (or --data-only)", file=sys.stderr)
        return 1

    try:
        records, made, errors = derive(own, used, REPO, photos_dir, write=not a.dry_run) if used else ({}, [], [])
    except ImportError:
        print("error: needs pillow: uv run --with pillow --with pyyaml tools/mtb/build.py", file=sys.stderr)
        return 1
    if errors:
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        return 1
    old = None
    if data_path.exists():
        try:
            old = json.loads(data_path.read_text(encoding="utf-8"))
        except ValueError:
            pass
    data = build(page, media, records, BASE_URL if a.release else LOCAL_BASE, a.date, local=not a.release)
    unchanged = same(old, data)
    gone = stale(photos_dir, records)
    c = data["counts"]
    print(f"mtb: {c['places']} places in {c['states']} state(s), {c['reels']} reels, {c['photos']} photos ({len(used)} of the page's own), "
          f"{c['trails']} trails")  # fmt: skip
    what = "unchanged" if unchanged else "changed: " + ", ".join(changed_keys(old, data)) if old else "new"

    if a.dry_run:
        print(f"would make {len(made)} web size(s) in {rel(photos_dir / PREFIX)}" + "".join(f"\n  {n}" for n in made))
        if gone:
            print(f"would remove {len(gone)} web size(s) no longer used")
        if upload_too:
            print(f"would send the new web sizes to s3://{BUCKET}/{PREFIX}/ and keep {len(used)} source photo(s) in {LIBRARY}/")
        print(f"would {'leave' if unchanged else 'write'} {rel(data_path)} ({what})")
        if a.release and not trial and LOCAL.exists():
            print(f"would remove {rel(LOCAL)}")
        return 0

    for p in gone:
        p.unlink()
    print(f"made {len(made)} web size(s) in {rel(photos_dir / PREFIX)}" + (f", removed {len(gone)} no longer used" if gone else ""))
    if upload_too:
        upload(photos_dir)
        kept = keep_sources(source_names(own, used, REPO))
        print(f"uploaded to s3://{BUCKET}/{PREFIX}/; {kept} new source photo(s) kept in {LIBRARY}/")
    if unchanged:
        print(f"{rel(data_path)}: unchanged, not written")
    else:
        data_path.parent.mkdir(parents=True, exist_ok=True)
        data_path.write_text(render(data), encoding="utf-8")
        print(f"wrote {rel(data_path)} ({what})" + ("" if a.release else ': a preview ("local": true), not for release'))
    if a.release and not trial and LOCAL.exists():
        shutil.rmtree(LOCAL)
        print(f"removed {rel(LOCAL)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
