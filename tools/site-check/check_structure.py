#!/usr/bin/env python3
"""Render check for the site's structure (2026-10 usability pass).

What it holds in place, on a built site (hugo --minify first):

  - the nav row has the eight section links (four of life, three of work,
    about), in every language; the footer links learn, projects and
    "Off the clock", whose page links media, movies, music and subscriptions;
  - the home page is the bento grid (B, 2026-12-04): the five filter chips
    and a tile linking every section (HOME_TILES), the guides tile included,
    plus the "latest" tile beside the intro (B, 2026-12-12: the newest thing
    on the site, whatever kind it is);
  - /post/ lists articles only and /notes/ lists lab notes only (a lab note
    is a generated-*.md post; see the cascade in content/post/_index.md),
    and both exist in every language;
  - a project's old /post/ URL redirects to its /projects/ page, and the
    README post is not published on its own;
  - a lab note whose repo is gone (data/repo_gone.json) links to it nowhere
    on its page;
  - every page with a table of contents marks its article .has-toc, so the
    contents become the sidebar on wide screens;
  - no built page, feed or index shows B's own AWS account number or a
    name the generator's local_setup rewrites (his S3 buckets, Azure
    resources, home paths), nor any secret-shaped string ([[redact]]);
    examples use AWS's and Microsoft's own.

    python3 tools/site-check/check_structure.py --public public

Exit status 1 on any problem. Standard library only.
"""

import argparse
import json
import re
import sys
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
LANGS = ("en", "zh", "es", "pt", "fr", "de", "it", "ja", "ko")
# Life first, then work (B, 2026-12-04: "rework the nav to mix life and work").
NAV = ("media", "food", "movies", "music", "architecture", "courses", "post", "about")
# Sections that left the nav row are in the footer's site map instead.
FOOTER_MAP = ("learn", "projects", "off-the-clock")
# /off-the-clock/ (the nav's "Off the clock") links each of these pages.
OFF_THE_CLOCK = ("media", "food", "movies", "music", "subscriptions", "tech-digest", "mountain-biking")
# ...and these other sites of B's, by full URL (B, 2026-12-02: skiing under Off the clock).
OFF_THE_CLOCK_SITES = ("https://skiing.brianpfeil.com/",)
# English-only pages linked at one root URL from every language: from
# /off-the-clock/ and the footer (B, 2026-12-13: the family history).
ROOT_LINKED = ("/family-history/",)

# The home page's bento grid has a tile (or the intro tile's link) for each
# of these, in every language, plus the skiing site.
HOME_TILES = ("about", "architecture", "food", "movies", "media", "music", "apps", "projects", "courses",
              "post", "notes", "github", "learn", "ai", "subscriptions", "tech-digest", "resume-full",
              "off-the-clock", "mountain-biking")
HOME_CHIPS = 5

FRONT = re.compile(r"\A\+\+\+\n(.*?)\n\+\+\+", re.S)
ROW = re.compile(r'<article class="?post-preview post-row[^>]*data-href="?([^">\s]+)')


def front(path: Path) -> str:
    m = FRONT.match(path.read_text(encoding="utf-8"))
    return m.group(1) if m else ""


def field(fm: str, key: str) -> str:
    m = re.search(rf'^{key}\s*=\s*"([^"]*)"', fm, re.M)
    return m.group(1) if m else ""


def notes(content: Path) -> dict[str, dict]:
    """Published lab notes by slug: {slug: {"repo", "project"}}."""
    out = {}
    for f in sorted((content / "post").glob("generated-*.md")):
        fm = front(f)
        if re.search(r"^draft\s*=\s*true", fm, re.M):
            continue
        out[field(fm, "slug")] = {
            "repo": field(fm, "repoFullName"),
            "project": bool(re.search(r'^\[build\]\n\s*list = "never"', fm, re.M)),
        }
    return out


def project_aliases(content: Path) -> dict[str, str]:
    """Old URL -> project page path, from each project's English front matter."""
    out = {}
    for f in sorted((content / "projects").glob("*/index.md")):
        m = re.search(r"^aliases\s*=\s*\[(.*)\]", front(f), re.M)
        for alias in re.findall(r'"([^"]+)"', m.group(1)) if m else []:
            out[alias] = f"/projects/{f.parent.name}/"
    return out


LOCAL_SETUP = REPO / "tools" / "generate-posts" / "local_setup.toml"


def own_accounts(path: Path = LOCAL_SETUP) -> list[str]:
    """B's own AWS accounts (local_setup.toml `accounts`)."""
    return list(tomllib.loads(path.read_text(encoding="utf-8")).get("accounts", []))


def own_names(path: Path = LOCAL_SETUP) -> list[str]:
    """B's accounts plus every `[replace]` key (buckets, Azure resources,
    paths) in local_setup.toml: none of them may survive into the built site."""
    rules = tomllib.loads(path.read_text(encoding="utf-8"))
    return own_accounts(path) + list((rules.get("replace") or {}).keys())


def secret_patterns(path: Path = LOCAL_SETUP) -> list[tuple[str, "re.Pattern"]]:
    """[[redact]] rules from local_setup.toml: (name, compiled pattern)."""
    rules = tomllib.loads(path.read_text(encoding="utf-8"))
    return [(r["name"], re.compile(r["pattern"])) for r in rules.get("redact", [])]


def account_leaks(public: Path, accounts: list[str], secrets=None) -> list[str]:
    """Built text files (pages, feeds, search index, llms.txt) naming one of
    B's accounts or resources, or holding a secret-shaped string. A match
    that contains EXAMPLE is AWS's own documented example value; it passes.
    The secret itself is never printed, only its kind."""
    hits = []
    for f in sorted(public.rglob("*")):
        if f.suffix in (".html", ".xml", ".json", ".txt") and f.is_file():
            text = f.read_text(encoding="utf-8", errors="ignore")
            hits += [f"/{f.relative_to(public)}: shows {a}" for a in accounts if a in text]
            for name, rx in secrets or []:
                if any("EXAMPLE" not in m.group(0) for m in rx.finditer(text)):
                    hits.append(f"/{f.relative_to(public)}: has a {name}")
    return hits


def page(public: Path, lang: str, path: str) -> Path:
    return public / ("" if lang == "en" else lang) / path.strip("/") / "index.html"


def nav_links(html: str) -> list[str]:
    m = re.search(r'class="?nav-wide[^>]*>(.*?)<button', html, re.S)
    return re.findall(r'<a href="?([^">\s]+)', m.group(1)) if m else []


def rows(html: str) -> list[str]:
    return ROW.findall(html)


def slug_of(href: str) -> str:
    m = re.search(r"/post/([^/]+)/", href)
    return m.group(1) if m else ""


def check(public: Path, content: Path = REPO / "content", data: Path = REPO / "data",
          accounts: list[str] | None = None, secrets=None) -> list[str]:
    errors = account_leaks(public, own_names() if accounts is None else accounts,
                           secret_patterns() if accounts is None else secrets)
    lab = notes(content)
    note_slugs = {s for s, n in lab.items() if not n["project"]}
    for lang in LANGS:
        pre = "" if lang == "en" else f"/{lang}"
        home = page(public, lang, "")
        if not home.exists():
            errors.append(f"/{lang}/: not built")
            continue
        html = home.read_text(encoding="utf-8")
        want = [f"{pre}/{p}/" for p in NAV]
        if nav_links(html) != want:
            errors.append(f"/{lang}/ nav: {nav_links(html)} != {want}")
        foot = re.search(r"<footer\b.*?</footer>", html, re.S)
        lost = [p for p in FOOTER_MAP if not re.search(rf'href="?{re.escape(pre)}/{p}/["\s>]', foot.group(0) if foot else "")]
        lost += [u for u in ROOT_LINKED if not re.search(rf'href="?{re.escape(u)}["\s>]', foot.group(0) if foot else "")]
        if lost:
            errors.append(f"/{lang}/ footer: no link to {', '.join(lost)}")
        grid = re.search(r'id="?bt-grid"?.*?<script', html, re.S)
        tiles = grid.group(0) if grid else ""
        gone = [p for p in HOME_TILES if not re.search(rf'href="?{re.escape(pre)}/{p}/["\s>]', tiles)]
        gone += [u for u in OFF_THE_CLOCK_SITES if not re.search(rf'href="?{re.escape(u)}["\s>]', tiles)]
        if gone:
            errors.append(f"/{lang}/: home grid has no tile for {', '.join(gone)}")
        if len(re.findall(r'class="?bt-chip"?[\s>]', html)) != HOME_CHIPS:
            errors.append(f"/{lang}/: home page has no {HOME_CHIPS} filter chips")
        if "hub-guides" not in html:
            errors.append(f"/{lang}/: home page has no guides tile")
        if not re.search(r'id="?hub-latest"?[\s>]', tiles):
            errors.append(f"/{lang}/: home page has no latest tile (the newest thing, beside the intro)")
        f = page(public, lang, "off-the-clock")
        if not f.exists():
            errors.append(f"/{lang}/off-the-clock/: not built")
        else:
            text = f.read_text(encoding="utf-8")
            missing = [p for p in OFF_THE_CLOCK
                       if not re.search(rf'href="?{re.escape(pre)}/{p}/["\s>]', text)]
            missing += [u for u in OFF_THE_CLOCK_SITES + ROOT_LINKED if not re.search(rf'href="?{re.escape(u)}["\s>]', text)]
            if missing:
                errors.append(f"/{lang}/off-the-clock/: no link to {', '.join(missing)}")
        for path, kind in (("post", "article"), ("notes", "note")):
            f = page(public, lang, path)
            if not f.exists():
                errors.append(f"/{lang}/{path}/: not built")
                continue
            listed = [slug_of(h) for h in rows(f.read_text(encoding="utf-8"))]
            if not listed:
                errors.append(f"/{lang}/{path}/: lists nothing")
            wrong = [s for s in listed if (s in note_slugs) != (kind == "note")]
            if wrong:
                errors.append(f"/{lang}/{path}/: lists {len(wrong)} that are not {kind}s, e.g. {wrong[0]}")
    for alias, target in project_aliases(content).items():
        f = public / alias.strip("/") / "index.html"
        text = f.read_text(encoding="utf-8") if f.exists() else ""
        if target not in text or "post-row" in text or "<article" in text:
            errors.append(f"{alias}: should only redirect to {target}")
    gone = set(json.loads((data / "repo_gone.json").read_text()).get("repos", [])) \
        if (data / "repo_gone.json").exists() else set()
    for slug, n in lab.items():
        if n["repo"] in gone and not n["project"]:
            f = page(public, "en", f"post/{slug}")
            if f.exists() and re.search(r'href="?https://github\.com/' + re.escape(n["repo"]) + r'(?=[/"\s>#?])',
                                        f.read_text(encoding="utf-8")):
                errors.append(f"/post/{slug}/: links {n['repo']}, which is gone")
    for f in sorted((public / "post").glob("*/index.html")):
        text = f.read_text(encoding="utf-8")
        if 'class="toc"' in text or "class=toc" in text:
            if not re.search(r'<article class="?has-toc', text):
                errors.append(f"/post/{f.parent.name}/: contents without the has-toc article")
    return errors


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--public", type=Path, default=Path("public"))
    errors = check(ap.parse_args().public)
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    if errors:
        return 1
    print(f"ok: nav, home, articles vs lab notes, project redirects, gone repos and no secrets or B's own account, bucket or Azure names in all {len(LANGS)} languages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
