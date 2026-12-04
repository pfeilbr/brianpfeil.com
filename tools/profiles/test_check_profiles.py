import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import check_profiles as cp  # noqa: E402


def links(keys, urls=cp.PROFILES):
    return "".join(f"<a href={urls[k]}>{k}</a>" for k in keys)


def copies(place, skip=()):
    return "".join(f"<button data-copy={h}>{k}</button>"
                   for k, (h, where) in cp.HANDLES.items() if place in where and k not in skip)


def tel(place, skip=()):
    return "" if place in skip else f"<a href=tel:{cp.PHONE}>call</a>"


def markers(order):
    return "".join(f"<li data-net={n}></li>" for n in order)


def row(order=cp.ORDER_FIRST, whatsapp=True):
    """The social row's order markers and the WhatsApp link."""
    return (markers(order)
            + (f"<a href={cp.WHATSAPP}>wa</a>" if whatsapp else ""))


def home(keys=cp.HERO, same=cp.SAME_AS, foot=cp.FOOTER, skip=(), phone=cp.PHONE,
         hero_only=tuple(cp.HERO_ONLY)):
    ld = json.dumps({"@graph": [{"@type": "Person", "telephone": phone,
                                 "sameAs": [same[k] for k in same]}]})
    return (f"<script type=application/ld+json>{ld}</script>"
            f"<div>{row()}{links(keys)}{links(hero_only, cp.HERO_ONLY)}"
            f"{copies('hero', skip)}{tel('hero', skip)}</div>"
            f"<footer><a href={cp.WHATSAPP}>wa</a>{links(foot)}{copies('footer', skip)}{tel('footer', skip)}</footer>")


def about_page(keys=cp.PROFILES, skip=(), **row_args):
    return row(**row_args) + links(keys) + copies("about", skip) + tel("about", skip)


class CheckProfiles(unittest.TestCase):
    def build(self, about=None, home_html=None):
        root = Path(tempfile.mkdtemp())
        for lang in cp.LANGS:
            base = root / ("" if lang == "en" else lang)
            (base / "about").mkdir(parents=True)
            # A language with its own row order (cp.ORDER_FIRST_BY_LANG, the
            # Chinese site) gets that order wherever the fixture used the default.
            fix = lambda html: html.replace(markers(cp.ORDER_FIRST), markers(cp.order_first(lang)))
            (base / "about" / "index.html").write_text(fix(about or about_page()))
            (base / "index.html").write_text(fix(home_html or home()))
        return root

    def test_complete_site_passes(self):
        self.assertEqual(cp.check(self.build()), [])

    def test_about_missing_profile(self):
        keys = [k for k in cp.PROFILES if k != "snapchat"]
        errors = cp.check(self.build(about=about_page(keys)))
        self.assertEqual(len(errors), len(cp.LANGS))
        self.assertTrue(all("snapchat" in e for e in errors))

    def test_footer_link_does_not_count_for_hero(self):
        keys = [k for k in cp.HERO if k != "youtube"]
        errors = cp.check(self.build(home_html=home(keys=keys)))
        self.assertTrue(any("hero: no link to youtube" in e for e in errors))

    def test_hero_needs_every_profile(self):
        # B, 2026-11-07: all of them on the home page, not just four.
        self.assertEqual(cp.HERO, tuple(cp.PROFILES))
        errors = cp.check(self.build(home_html=home(keys=("github", "linkedin", "x", "youtube"))))
        self.assertTrue(any("hero: no link to tiktok" in e for e in errors), errors)

    def test_hero_needs_facebook(self):
        errors = cp.check(self.build(home_html=home(hero_only=())))
        self.assertIn("/en/ hero: no link to facebook (https://www.facebook.com/brian.pfeil)", errors)

    def test_same_as_missing(self):
        same = {k: v for k, v in cp.SAME_AS.items() if k != "pinterest"}
        errors = cp.check(self.build(home_html=home(same=same)))
        self.assertTrue(any("sameAs: missing pinterest" in e for e in errors))

    def test_footer_missing(self):
        errors = cp.check(self.build(home_html=home(foot=("x", "github"))))
        self.assertIn("footer: no link to youtube (https://www.youtube.com/@pfeilbr)", errors)

    def test_wechat_copy_button_missing(self):
        errors = cp.check(self.build(about=about_page(skip=("wechat",)),
                                     home_html=home(skip=("wechat",))))
        self.assertIn("/en/about/: no wechat copy button", errors)
        self.assertIn("/en/ hero: no wechat copy button", errors)
        self.assertIn("footer: no wechat copy button", errors)
        self.assertFalse(any("discord" in e for e in errors))

    def test_quoted_copy_attribute_counts(self):
        self.assertNotIn("wechat", cp.no_copy('<button data-copy="methym00">', "about"))
        self.assertIn("wechat", cp.no_copy("<button data-copy=methym00x>", "about"))

    def test_phone_missing(self):
        errors = cp.check(self.build(about=about_page(skip=("about",)),
                                     home_html=home(skip=("hero", "footer"), phone="")))
        self.assertIn("/en/about/: no phone link", errors)
        self.assertIn("/en/ hero: no phone link", errors)
        self.assertIn("footer: no phone link", errors)
        self.assertIn("/fr/ JSON-LD: telephone is '', not +12158722791", errors)

    def test_hero_without_phone_fails(self):
        errors = cp.check(self.build(home_html=home(skip=("hero",))))
        self.assertIn("/en/ hero: no phone link", errors)

    def test_quoted_tel_counts(self):
        self.assertTrue(cp.has_tel('<a href="tel:+12158722791">'))
        self.assertTrue(cp.has_tel('<a href="tel:&#43;12158722791" title=x>'))
        self.assertFalse(cp.has_tel("<a href=tel:+121587227910>"))

    def test_about_needs_whatsapp_and_order(self):
        # B, 2026-12-04: ig, wa, fb, linkedin, rednote, wechat, tiktok, snap first.
        errors = cp.check(self.build(about=about_page(whatsapp=False)))
        self.assertIn("/en/about/: no WhatsApp link", errors)
        errors = cp.check(self.build(about=about_page(order=("github",) + cp.ORDER_FIRST)))
        self.assertTrue(any(e.startswith("/en/about/: socials start") for e in errors), errors)

    def test_unbuilt_site(self):
        self.assertTrue(cp.check(Path(tempfile.mkdtemp())))

    def test_chinese_row_leads_with_wechat_and_rednote(self):
        root = self.build()
        (root / "zh" / "about" / "index.html").write_text(about_page())
        errors = cp.check(root)
        self.assertEqual(len(errors), 1)
        self.assertIn("/zh/about/: socials start", errors[0])


if __name__ == "__main__":
    unittest.main()
