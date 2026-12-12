#!/usr/bin/env python3
"""Check the committed data/mtb.json, the data /mountain-biking/ is drawn from (tools/mtb/build.py writes it).

- Its shape: the lists, every reel and photo record, and counts that match what is there.
- Every place has at least one link, and every link anywhere is https.
- None of the keys the builder never publishes (coordinates, notes, source paths) is anywhere in it.
- Every string the data implies (mtb_group_<g>, mtb_place_<key>, mtb_link_<type>, ...) exists and is non-empty in
  all nine i18n files: Hugo falls back to English silently, and a blank value counts as missing.
- It is not a preview build ("local": true, photos served from this machine), which must never ship.
  --allow-local lets one pass while the page is being worked on.

    python3 tools/mtb/check_data.py [--allow-local] [--data FILE] [--i18n DIR]

No data/mtb.json yet is fine (exit 0). Standard library only.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DATA = REPO / "data" / "mtb.json"
I18N = REPO / "i18n"
LANGS = ("en", "zh", "es", "pt", "fr", "de", "it", "ja", "ko")

_spec = importlib.util.spec_from_file_location("mtb_build", Path(__file__).with_name("build.py"))
build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build)


def ident(*parts) -> str:
    """i18n ids use underscores: ("place", "spring-mountain") -> mtb_place_spring_mountain."""
    return "mtb_" + "_".join(str(p).replace("-", "_") for p in parts)


def implied_keys(data: dict) -> list[str]:
    """Every i18n id the page looks up for this data, each once, in page order."""
    keys: list[str] = []
    for g in data.get("groups") or []:
        keys += [ident("group", g), ident("group", g, "blurb")]
    for p in data.get("places") or []:
        keys.append(ident("place", p.get("key")))
    for e in [*(data.get("places") or []), *(data.get("wishlist") or [])]:
        keys += [ident(f, e[f]) for f in ("kind", "surface") if e.get(f)]
    for section in build.SECTIONS:
        for e in data.get(section) or []:
            keys += [ident("link", link["type"]) for link in e.get("links") or [] if isinstance(link, dict) and link.get("type")]
            keys += [ident("level", t["level"]) for t in e.get("trails") or [] if isinstance(t, dict) and t.get("level")]
    for e in data.get("city") or []:
        keys += [ident("city", e.get("key")), ident("city", e.get("key"), "blurb")]
    for e in data.get("bikes") or []:
        keys.append(ident("bike", e.get("key")))
    for e in data.get("gear") or []:
        keys += [ident("gear", e.get("key")), ident("gear", e.get("key"), "note")]
    for e in data.get("tips") or []:
        keys += [ident("tip", e.get("key")), ident("tip", e.get("key"), "body")]
    for e in data.get("transit") or []:
        keys.append(ident("transit", e.get("key")))
    return list(dict.fromkeys(keys))


def i18n_problems(data: dict, strings: dict[str, dict]) -> list[str]:
    """`strings` is language -> the parsed i18n/<lang>.toml."""
    found = []
    for key in implied_keys(data):
        missing = [lang for lang in LANGS
                   if not (isinstance(strings.get(lang, {}).get(key), dict) and str(strings[lang][key].get("other") or "").strip())]  # fmt: skip
        if missing:
            found.append(f"i18n: {key} is missing or empty in {', '.join(missing)}")
    return found


def is_https(url) -> bool:
    return isinstance(url, str) and url.startswith("https://") and len(url) > len("https://")


def walk_problems(value, where: str, in_links: bool = False, is_reel: bool = False) -> list[str]:
    """Banned keys and non-https links, anywhere. A reel's own "src" (its video on the CDN) is the one "src"
    that belongs in the file."""
    found = []
    if isinstance(value, dict):
        for k in value:
            if k in build.BANNED and not (is_reel and k == "src"):
                found.append(f"{where}: has the never-published key {k!r}")
        if (in_links or "url" in value) and not is_https(value.get("url")):
            found.append(f"{where}: link is not https ({value.get('url')!r})")
        for k, v in value.items():
            found += walk_problems(v, f"{where}.{k}", in_links=k == "links", is_reel=k == "reels" or (where == "mtb" and k == "hero" and "s" not in (v or {})))
    elif isinstance(value, list):
        for i, v in enumerate(value):
            name = v.get("key") or v.get("id") if isinstance(v, dict) else None
            found += walk_problems(v, f"{where}[{name if name else i}]", in_links, is_reel)
    return found


def path_ok(p) -> bool:
    return isinstance(p, str) and bool(p) and not p.startswith(("/", "~", ".")) and ".." not in p and "://" not in p


def num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0


def reel_problems(r, where: str) -> list[str]:
    if not isinstance(r, dict):
        return [f"{where}: not a reel record"]
    found = [f"{where}: reel without {k}" for k in ("id", "url", "date") if not (isinstance(r.get(k), str) and r[k])]
    found += [f"{where}: reel {k} is not a path under media_base" for k in ("src", "poster") if not path_ok(r.get(k))]
    found += [f"{where}: reel without {k}" for k in ("w", "h", "d") if not num(r.get(k))]
    if not (isinstance(r.get("g"), list) and r["g"] and all(path_ok(p) for p in r["g"])):
        found.append(f"{where}: reel g is not a list of paths")
    if not isinstance(r.get("caption"), str):
        found.append(f"{where}: reel without caption")
    return found


def photo_problems(p, where: str) -> list[str]:
    if not isinstance(p, dict):
        return [f"{where}: not a photo record"]
    found = []
    if not (isinstance(p.get("id"), str) and p["id"]):
        found.append(f"{where}: photo without id")
    if not (isinstance(p.get("g"), list) and p["g"] and all(path_ok(x) for x in p["g"])) or not path_ok(p.get("s")):
        found.append(f"{where}: photo g/s are not paths")
    elif p.get("m") is not True and not all(x.startswith(f"{build.PREFIX}/") for x in (*p["g"], p["s"])):
        found.append(f"{where}: one of the page's own photos is not under {build.PREFIX}/")
    if not (num(p.get("w")) and num(p.get("h"))):
        found.append(f"{where}: photo without w/h")
    if "m" in p and p["m"] is not True:
        found.append(f"{where}: photo m must be true or absent")
    return found


def shape_problems(data: dict, allow_local: bool = False) -> list[str]:
    found = []
    if not build.DATE.match(str(data.get("updated") or "")):
        found.append("updated: not a YYYY-MM-DD date")
    if not is_https(data.get("media_base")):
        found.append("media_base: not an https URL")
    if data.get("local") is not None:
        if data["local"] is not True:
            found.append('local: must be true or absent')
        elif not allow_local:
            found.append('"local": true: this is a preview build (photos on this machine); run `make mtb-release` before it ships')
    elif not is_https(data.get("photo_base")):
        found.append("photo_base: not an https URL")
    if not isinstance(data.get("photo_base"), str) or not data["photo_base"].endswith("/"):
        found.append("photo_base: must end in /")
    groups = data.get("groups")
    if not (isinstance(groups, list) and all(isinstance(g, str) and g for g in groups)) or len(set(groups)) != len(groups):
        found.append("groups: not a list of distinct names")
        groups = []
    hero = data.get("hero")
    if hero is not None:
        found += photo_problems(hero, "hero") if isinstance(hero, dict) and "s" in hero else reel_problems(hero, "hero")
    for section in build.SECTIONS:
        rows = data.get(section)
        if not isinstance(rows, list) or any(not isinstance(e, dict) for e in rows):
            found.append(f"{section}: not a list of entries")
            data = {**data, section: []}
            continue
        keys = [e.get("key") for e in rows]
        if any(not (isinstance(k, str) and build.KEBAB.match(k)) for k in keys) or len(set(map(str, keys))) != len(keys):
            found.append(f"{section}: every entry needs its own kebab-case key")
        for e in rows:
            where = f"{section}[{e.get('key')}]"
            for field, check in (("reels", reel_problems), ("photos", photo_problems)):
                if field in e or section == "places":
                    if not isinstance(e.get(field), list):
                        found.append(f"{where}: {field} is not a list")
                    else:
                        for i, x in enumerate(e[field]):
                            found += check(x, f"{where}.{field}[{i}]")
            for field in ("links", "trails"):
                if field in e and not (isinstance(e[field], list) and all(isinstance(x, dict) for x in e[field])):
                    found.append(f"{where}: {field} is not a list of entries")
            for link in e.get("links") if isinstance(e.get("links"), list) else []:
                if isinstance(link, dict) and not link.get("type"):
                    found.append(f"{where}: link without a type")
            if section == "places":
                if e.get("group") not in groups:
                    found.append(f"{where}: group {e.get('group')!r} is not in groups")
                if not (isinstance(e.get("links"), list) and e["links"]):
                    found.append(f"{where}: a place needs at least one link")
    if not found:
        want = build.counts(data)
        if data.get("counts") != want:
            found.append(f"counts: {data.get('counts')} but the data has {want}")
    return found


def problems(data, strings: dict[str, dict], allow_local: bool = False) -> list[str]:
    if not isinstance(data, dict):
        return ["not a JSON object"]
    return shape_problems(data, allow_local) + walk_problems(data, "mtb") + i18n_problems(data, strings)


def load_strings(folder: Path) -> tuple[dict[str, dict], list[str]]:
    strings, found = {}, []
    for lang in LANGS:
        try:
            with open(folder / f"{lang}.toml", "rb") as f:
                strings[lang] = tomllib.load(f)
        except (OSError, tomllib.TOMLDecodeError) as e:
            found.append(f"i18n/{lang}.toml: cannot read ({e})")
            strings[lang] = {}
    return strings, found


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--allow-local", action="store_true", help='let a preview build ("local": true) pass')
    ap.add_argument("--data", type=Path, default=DATA)
    ap.add_argument("--i18n", type=Path, default=I18N)
    a = ap.parse_args(argv)
    if not a.data.exists():
        print(f"ok: no {a.data.name} yet (make mtb-build writes it), nothing to check")
        return 0
    try:
        data = json.loads(a.data.read_text(encoding="utf-8"))
    except ValueError as e:
        print(f"FAIL: {a.data.name} is not JSON ({e})")
        return 1
    strings, found = load_strings(a.i18n)
    found += problems(data, strings, a.allow_local)
    if found:
        print(f"FAIL: {len(found)} problem(s) in {a.data.name}")
        for p in found:
            print(f"  {p}")
        return 1
    c = data["counts"]
    print(f"ok: {a.data.name}: {c['places']} places, {c['reels']} reels, {c['photos']} photos, {len(implied_keys(data))} strings in "
          f"{len(LANGS)} languages" + (" (a preview build)" if data.get("local") else ""))  # fmt: skip
    return 0


if __name__ == "__main__":
    sys.exit(main())
