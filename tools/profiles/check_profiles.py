#!/usr/bin/env python3
"""Check that B's social profiles are linked everywhere they are listed.

The profiles live in four places that are edited by hand: the about page
(content/about.<lang>.md, nine copies), the home hero (data/home.yaml
`social`), the footer (config.yaml `params.author`) and the home page's
Person `sameAs` (partials/head-meta.html). Adding a network means touching
all four, so this checks a built site for every profile in each of them:

  - /about/ in every language links every profile;
  - the home page in every language links every profile from the hero
    (plus HERO_ONLY; B asked for all of them there on 2026-11-07, after
    trimming it to four on 2026-10-11), and the copy buttons and phone link,
    and lists every profile in the Person's sameAs;
  - the footer (read from the English home page) links FOOTER.

Networks with no profile URL (HANDLES: Discord, WeChat) are copy buttons
instead of links; each must be offered wherever HANDLES says, and they are
not in sameAs, which takes URLs only.

The phone number (PHONE) is a tel: link on /about/ and the footer, and the
Person's telephone in the JSON-LD.

    python3 tools/profiles/check_profiles.py --public public

Exit status 1 on any problem. Standard library only.
"""

import argparse
import html as htmllib
import json
import re
import sys
from pathlib import Path

LANGS = ("en", "zh", "es", "pt", "fr", "de", "it", "ja", "ko")

PROFILES = {
    "github": "https://github.com/pfeilbr",
    "linkedin": "https://www.linkedin.com/in/brian-pfeil-175a011/",
    "instagram": "https://www.instagram.com/pfeilbr/",
    "x": "twitter.com/pfeilbr",
    "youtube": "https://www.youtube.com/@pfeilbr",
    "pinterest": "https://www.pinterest.com/pfeilbr/",
    "snapchat": "https://www.snapchat.com/@pfeilbr",
    "tiktok": "https://www.tiktok.com/@pfeilbr",
    "rednote": "https://www.rednote.com/user/profile/6a5110ac0000000001004000",
    "stackoverflow": "stackoverflow.com/users/29148/pfeilbr",
}
# The JSON-LD spells X as x.com; the links still use twitter.com.
SAME_AS = {**PROFILES, "x": "https://x.com/pfeilbr"}
FOOTER = ("instagram", "linkedin", "rednote", "tiktok", "snapchat", "x", "github", "stackoverflow", "youtube", "pinterest")
HERO = tuple(PROFILES)
# On the home page and /about/, not (yet) in sameAs or the check above.
HERO_ONLY = {"facebook": "https://www.facebook.com/brian.pfeil"}
# WhatsApp is the published phone number (PHONE) as a wa.me link: on /about/,
# the hero and the footer, not in sameAs (it is a chat link, not a profile).
WHATSAPP = "https://wa.me/" + "12158722791"
# Order of the row (B, 2026-12-04): these first, the rest after.
ORDER_FIRST = ("instagram", "whatsapp", "facebook", "linkedin", "rednote", "wechat", "tiktok", "snapchat")
# The Chinese site leads with the two networks that open in mainland China
# (data/home.yaml social_first), then the same order.
ORDER_FIRST_BY_LANG = {
    "zh": ("wechat", "rednote") + tuple(n for n in ORDER_FIRST if n not in ("wechat", "rednote")),
}


def order_first(lang: str) -> tuple:
    return ORDER_FIRST_BY_LANG.get(lang, ORDER_FIRST)

# Copy-only handles and where they appear: about, hero, footer.
HANDLES = {
    "discord": ("pfeilbr", ("about", "hero", "footer")),
    "wechat": ("methym00", ("about", "hero", "footer")),
}

# Published on purpose (B, 2026-10-08).
PHONE = "+12158722791"

LD = re.compile(r'<script type="?application/ld\+json"?>(.*?)</script>', re.S)
FOOT = re.compile(r"<footer\b.*?</footer>", re.S)


def page(public: Path, lang: str, path: str) -> Path:
    return public / ("" if lang == "en" else lang) / path / "index.html"


def missing(html: str, keys, urls=PROFILES) -> list[str]:
    return [k for k in keys if urls[k] not in html]


def no_copy(html: str, place: str) -> list[str]:
    """Handles meant for `place` with no copy button there. Minified HTML
    drops the attribute quotes, so match either form."""
    return [k for k, (h, where) in HANDLES.items() if place in where
            and not re.search(rf'data-copy="?{re.escape(h)}"?[\s>]', html)]


def has_tel(html: str) -> bool:
    """Hugo writes the + in an attribute as &#43;, so decode first."""
    return bool(re.search(rf'href="?tel:{re.escape(PHONE)}"?[\s>]', htmllib.unescape(html)))


def telephone(html: str) -> str:
    for block in LD.findall(html):
        try:
            data = json.loads(block)
        except ValueError:
            continue
        for node in data.get("@graph", [data]):
            if node.get("@type") == "Person" and node.get("telephone"):
                return node["telephone"]
    return ""


def same_as(html: str) -> list[str]:
    for block in LD.findall(html):
        try:
            data = json.loads(block)
        except ValueError:
            continue
        for node in data.get("@graph", []):
            if node.get("@type") == "Person":
                return node.get("sameAs") or []
    return []


def first_nets(html: str) -> list[str]:
    """The first networks of the social row, in page order (data-net, quoted
    or not); phone and duplicates dropped."""
    seen = []
    for n in re.findall(r'data-net="?([a-z]+)', html):
        if n not in seen:
            seen.append(n)
    return seen[: len(ORDER_FIRST)]


def check(public: Path) -> list[str]:
    errors = []
    for lang in LANGS:
        about = page(public, lang, "about")
        home = page(public, lang, "")
        unbuilt = [f for f in (about, home) if not f.exists()]
        errors += [f"{f}: not built" for f in unbuilt]
        if unbuilt:
            continue
        about_html = about.read_text()
        for k in missing(about_html, PROFILES):
            errors.append(f"/{lang}/about/: no link to {k} ({PROFILES[k]})")
        for k in no_copy(about_html, "about"):
            errors.append(f"/{lang}/about/: no {k} copy button")
        if WHATSAPP not in about_html:
            errors.append(f"/{lang}/about/: no WhatsApp link")
        if first_nets(about_html) != list(order_first(lang)):
            errors.append(f"/{lang}/about/: socials start {first_nets(about_html)}, not {list(order_first(lang))}")
        if not has_tel(about_html):
            errors.append(f"/{lang}/about/: no phone link")
        html = home.read_text()
        foot = FOOT.search(html)
        hero = LD.sub("", html[: foot.start()] if foot else html)
        for k in missing(hero, HERO):
            errors.append(f"/{lang}/ hero: no link to {k} ({PROFILES[k]})")
        for k in missing(hero, HERO_ONLY, HERO_ONLY):
            errors.append(f"/{lang}/ hero: no link to {k} ({HERO_ONLY[k]})")
        for k in no_copy(hero, "hero"):
            errors.append(f"/{lang}/ hero: no {k} copy button")
        if WHATSAPP not in hero:
            errors.append(f"/{lang}/ hero: no WhatsApp link")
        if first_nets(hero) != list(order_first(lang)):
            errors.append(f"/{lang}/ hero: socials start {first_nets(hero)}, not {list(order_first(lang))}")
        if not has_tel(hero):
            errors.append(f"/{lang}/ hero: no phone link")
        if telephone(html) != PHONE:
            errors.append(f"/{lang}/ JSON-LD: telephone is {telephone(html)!r}, not {PHONE}")
        sa = " ".join(same_as(html))
        for k in missing(sa, SAME_AS, SAME_AS):
            errors.append(f"/{lang}/ sameAs: missing {k} ({SAME_AS[k]})")
        if lang == "en":
            for k in missing(foot.group(0) if foot else "", FOOTER):
                errors.append(f"footer: no link to {k} ({PROFILES[k]})")
            for k in no_copy(foot.group(0) if foot else "", "footer"):
                errors.append(f"footer: no {k} copy button")
            if WHATSAPP not in (foot.group(0) if foot else ""):
                errors.append("footer: no WhatsApp link")
            if not has_tel(foot.group(0) if foot else ""):
                errors.append("footer: no phone link")
    return errors


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--public", type=Path, default=Path("public"))
    errors = check(ap.parse_args().public)
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    if errors:
        return 1
    print(f"ok: {len(PROFILES)} profiles and {len(HANDLES)} handles and the phone number linked on /about/ and sameAs (all {len(HERO) + len(HERO_ONLY)}, the handles and the phone in the home hero) in all {len(LANGS)} languages, and the footer")
    return 0


if __name__ == "__main__":
    sys.exit(main())
