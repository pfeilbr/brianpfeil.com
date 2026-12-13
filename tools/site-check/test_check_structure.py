"""Tests for check_structure.py against a tiny fixture site. No Hugo needed."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_structure as cs  # noqa: E402

NOTE = '+++\nslug = "{slug}"\ndraft = false\nrepoFullName = "pfeilbr/{repo}"\n{extra}+++\nbody\n'
PROJECT_BUILD = '[build]\n  list = "never"\n  render = "never"\n'


def nav(pre):
    links = "".join(f'<a href={pre}/{p}/ class=x>{p}</a>' for p in cs.NAV)
    return f'<div class="nav-wide items-center">{links}<button id=dark-mode-toggle>'


def home(pre):
    tiles = "".join(f"<a class=bt-link href={pre}/{p}/>{p}</a>" for p in cs.HOME_TILES) + "".join(
        f'<a class=bt-link href="{u}">{u}</a>' for u in cs.OFF_THE_CLOCK_SITES)
    chips = "<button class=bt-chip data-f=x>x</button>" * cs.HOME_CHIPS
    return (nav(pre) + f'<div class=bt-chips>{chips}</div>'
            f'<div class=bt-grid id=bt-grid><article id=hub-latest data-latest=article>x</article>'
            f'<article id=hub-guides>{tiles}</article></div><script>'
            + "<footer>" + "".join(f"<a href={pre}/{p}/ class=f>{p}</a>" for p in cs.FOOTER_MAP)
            + "".join(f"<a href={u} class=f>x</a>" for u in cs.ROOT_LINKED) + "</footer>")


def offclock(pre):
    return "".join(f'<a class="hub-card hub-link" href={pre}/{p}/ data-ic=x>{p}</a>' for p in cs.OFF_THE_CLOCK) + "".join(
        f'<a class="hub-card hub-link" href="{u}" data-ic=x>{u}</a>' for u in cs.OFF_THE_CLOCK_SITES + cs.ROOT_LINKED)


def row(slug):
    return f'<article class="post-preview post-row py-2.5" data-href=/post/{slug}/>'


class StructureTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.content, self.data, self.public = (self.root / d for d in ("content", "data", "public"))
        (self.content / "post").mkdir(parents=True)
        (self.content / "projects" / "chess").mkdir(parents=True)
        self.data.mkdir()
        (self.content / "post" / "generated-a.md").write_text(NOTE.format(slug="a", repo="a", extra=""))
        (self.content / "post" / "generated-gone.md").write_text(NOTE.format(slug="gone", repo="gone", extra=""))
        (self.content / "post" / "generated-chess.md").write_text(
            NOTE.format(slug="chess", repo="chess", extra=PROJECT_BUILD))
        (self.content / "projects" / "chess" / "index.md").write_text(
            '+++\ntitle = "Chess"\nrepo = "pfeilbr/chess"\naliases = ["/post/chess/"]\n+++\n')
        (self.data / "repo_gone.json").write_text(json.dumps({"repos": ["pfeilbr/gone"]}))
        for lang in cs.LANGS:
            pre = "" if lang == "en" else f"/{lang}"
            self.write(cs.page(self.public, lang, ""), home(pre))
            self.write(cs.page(self.public, lang, "post"), row("article-one"))
            self.write(cs.page(self.public, lang, "notes"), row("a") + row("gone"))
            self.write(cs.page(self.public, lang, "off-the-clock"), offclock(pre))
        self.write(self.public / "post" / "chess" / "index.html",
                   '<meta http-equiv=refresh content="0; url=https://x/projects/chess/">')
        self.write(self.public / "post" / "gone" / "index.html", "<article><p>no link</p></article>")

    def write(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def check(self):
        return cs.check(self.public, self.content, self.data, accounts=["529276214230"])

    def test_good_site_passes(self):
        self.assertEqual(self.check(), [])

    def test_nav_mixes_life_and_work(self):
        self.assertEqual(cs.NAV[:4], ("media", "food", "movies", "music"))
        self.assertEqual(cs.NAV[-1], "about")
        self.assertIn("off-the-clock", cs.FOOTER_MAP)

    def test_footer_without_off_the_clock_fails(self):
        self.write(cs.page(self.public, "it", ""), home("/it").replace("/it/off-the-clock/ class=f", "/it/x/ class=f"))
        self.assertIn("/it/ footer: no link to off-the-clock", self.check())

    def test_missing_off_the_clock_page_fails(self):
        cs.page(self.public, "fr", "off-the-clock").unlink()
        self.assertIn("/fr/off-the-clock/: not built", self.check())

    def test_off_the_clock_without_a_page_link_fails(self):
        self.write(cs.page(self.public, "es", "off-the-clock"), offclock("/es").replace("/es/music/", "/es/x/"))
        self.assertIn("/es/off-the-clock/: no link to music", self.check())

    def test_off_the_clock_without_the_skiing_site_fails(self):
        self.write(cs.page(self.public, "fr", "off-the-clock"),
                   offclock("/fr").replace("https://skiing.brianpfeil.com/", "https://example.com/"))
        self.assertIn("/fr/off-the-clock/: no link to https://skiing.brianpfeil.com/", self.check())

    def test_family_history_missing_from_footer_and_off_the_clock_fails(self):
        self.write(cs.page(self.public, "ja", ""), home("/ja").replace("href=/family-history/ class=f", "href=/x/ class=f"))
        self.write(cs.page(self.public, "ja", "off-the-clock"), offclock("/ja").replace('href="/family-history/"', 'href="/x/"'))
        errors = self.check()
        self.assertIn("/ja/ footer: no link to /family-history/", errors)
        self.assertIn("/ja/off-the-clock/: no link to /family-history/", errors)

    def test_off_the_clock_linking_another_language_fails(self):
        self.write(cs.page(self.public, "de", "off-the-clock"), offclock(""))
        self.assertTrue(any(e.startswith("/de/off-the-clock/: no link to") for e in self.check()))

    def test_a_ninth_nav_link_fails(self):
        self.write(cs.page(self.public, "de", ""), home("/de").replace("<button", "<a href=/de/learn/>m</a><button"))
        self.assertTrue(any(e.startswith("/de/ nav:") for e in self.check()))

    def test_missing_filter_chips_fail(self):
        self.write(cs.page(self.public, "ja", ""), home("/ja").replace("bt-chip ", "x "))
        self.assertIn("/ja/: home page has no 5 filter chips", self.check())

    def test_missing_tile_fails(self):
        self.write(cs.page(self.public, "fr", ""), home("/fr").replace("href=/fr/food/>", "href=/fr/x/>"))
        self.assertIn("/fr/: home grid has no tile for food", self.check())

    def test_missing_latest_tile_fails(self):
        self.write(cs.page(self.public, "ko", ""), home("/ko").replace("id=hub-latest", "id=x"))
        self.assertTrue(any(e.startswith("/ko/: home page has no latest tile") for e in self.check()))

    def test_a_note_on_the_articles_page_fails(self):
        self.write(cs.page(self.public, "en", "post"), row("article-one") + row("a"))
        self.assertTrue(any(e.startswith("/en/post/: lists 1 that are not articles") for e in self.check()))

    def test_an_article_on_the_notes_page_fails(self):
        self.write(cs.page(self.public, "ko", "notes"), row("article-one"))
        self.assertTrue(any(e.startswith("/ko/notes/: lists 1 that are not notes") for e in self.check()))

    def test_project_post_rendered_as_a_page_fails(self):
        self.write(self.public / "post" / "chess" / "index.html", "<article>README</article>")
        self.assertIn("/post/chess/: should only redirect to /projects/chess/", self.check())

    def test_gone_repo_still_linked_fails(self):
        self.write(self.public / "post" / "gone" / "index.html", '<a href="https://github.com/pfeilbr/gone">code</a>')
        self.assertIn("/post/gone/: links pfeilbr/gone, which is gone", self.check())

    def test_contents_need_the_sidebar_class(self):
        self.write(self.public / "post" / "a" / "index.html", '<article><nav class="toc"></nav></article>')
        self.assertIn("/post/a/: contents without the has-toc article", self.check())
        self.write(self.public / "post" / "a" / "index.html", '<article class="has-toc"><nav class="toc"></nav></article>')
        self.assertEqual(self.check(), [])

    def test_own_account_anywhere_in_the_build_fails(self):
        self.write(self.public / "index.json", '[{"contents": "arn:aws:iam::529276214230:root"}]')
        self.assertIn("/index.json: shows 529276214230", self.check())

    def test_example_account_is_fine(self):
        self.write(self.public / "post" / "a" / "index.html", "arn:aws:iam::123456789012:root")
        self.assertEqual(self.check(), [])

    def test_accounts_read_from_the_generator_config(self):
        self.assertEqual(cs.own_accounts(), ["529276214230"])

    def test_names_read_from_the_generator_config(self):
        names = cs.own_names()
        for n in ("529276214230", "com.brianpfeil.scratch01", "brianpfeilmyfn01", "brianpfeilgmail.onmicrosoft.com"):
            self.assertIn(n, names)

    def test_a_bucket_name_in_the_build_fails(self):
        self.write(self.public / "post" / "a" / "index.html", "aws s3 ls s3://com.brianpfeil.scratch01")
        errors = cs.check(self.public, self.content, self.data, accounts=cs.own_names())
        self.assertIn("/post/a/index.html: shows com.brianpfeil.scratch01", errors)

    def test_a_secret_in_the_build_fails_without_printing_it(self):
        key = "AKIA" + "Q" * 16
        self.write(self.public / "post" / "a" / "index.html", f"AWS_ACCESS_KEY_ID={key}")
        errors = cs.check(self.public, self.content, self.data, accounts=[], secrets=cs.secret_patterns())
        self.assertIn("/post/a/index.html: has a AWS access key id", errors)
        self.assertFalse(any(key in e for e in errors))

    def test_aws_example_values_pass(self):
        self.write(self.public / "post" / "a" / "index.html", "AKIAIOSFODNN7EXAMPLE aws_secret_access_key=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY")
        self.assertEqual(cs.check(self.public, self.content, self.data, accounts=[], secrets=cs.secret_patterns()), [])

    def test_draft_notes_are_ignored(self):
        (self.content / "post" / "generated-d.md").write_text(
            NOTE.format(slug="d", repo="d", extra="").replace("draft = false", "draft = true"))
        self.assertNotIn("d", cs.notes(self.content))


if __name__ == "__main__":
    unittest.main()
