import contextlib
import copy
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("mtb_check_data", Path(__file__).with_name("check_data.py"))
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)
build = check.build

MEDIA = {
    "base_url": "https://cdn.example/",
    "items": [
        {"id": "20260601-Dd8ngIBJW3v", "date": "2026-06-01", "caption": "laps", "permalink": "https://www.instagram.com/reel/Dd8ngIBJW3v/",
         "media": [{"kind": "video", "src": "instagram/a/v.mp4", "thumb": "instagram/a/v-t.jpg", "w": 720, "h": 1280,
                    "poster": "instagram/a/v-p.jpg", "duration": 45, "grid": ["instagram/a/v-g360.webp", "instagram/a/v-g720.webp"]}]},
        {"id": "20260215-Df9fGjPG_3y", "date": "2026-02-15", "caption": "", "permalink": "https://www.instagram.com/p/Df9fGjPG_3y/",
         "media": [{"kind": "photo", "src": "instagram/c/1.jpg", "thumb": "instagram/c/1-t.jpg", "w": 1080, "h": 1350}]},
    ],
}
PAGE = {
    "hero": {"reel": "Dd8ngIBJW3v"},
    "groups": ["dirt", "rail-trail"],
    "places": [
        {"key": "spring-mountain", "name": "Spring Mountain", "where": "Spring Mount, PA", "group": "dirt", "kind": "bike-park",
         "reels": ["Dd8ngIBJW3v"], "photos": ["rock-line", "ig:Df9fGjPG_3y/0"],
         "links": [{"type": "official", "url": "https://example.com/sm"}, {"type": "trailforks", "url": "https://example.com/tf"}],
         "trails": [{"name": "Rock Garden", "level": "black", "url": "https://example.com/rg"}, {"name": "Easy Street"}]},
        {"key": "perkiomen", "name": "Perkiomen Trail", "where": "Oaks, PA", "group": "rail-trail", "kind": "rail-trail",
         "surface": "crushed-stone", "links": [{"type": "official", "url": "https://example.com/pt"}]},
    ],
    "wishlist": [{"key": "green-lane", "name": "Green Lane Park", "where": "Green Lane, PA", "kind": "county-park",
                  "links": [{"type": "map", "url": "https://example.com/gl"}]}],
    "city": [{"key": "nyc", "reels": [], "photos": [], "links": []}],
    "bikes": [{"key": "hardrock", "name": "Specialized Hardrock 29", "photos": [], "links": []}],
    "gear": [{"key": "go-pro", "photos": [], "reels": [], "links": [{"type": "official", "url": "https://example.com/gopro"}]}],
    "tips": [{"key": "cold", "photos": [], "reels": [], "links": []}],
    "transit": [{"key": "path", "name": "PATH", "url": "https://example.com/path"}],
    "photos": {"rock-line": {"src": "tools/mtb/src/rock-line.jpg"}},
}
RECORDS = {"rock-line": build.photo_record("rock-line", "0123456789", 4000, 3000)}
KEYS = [
    "mtb_group_dirt", "mtb_group_dirt_blurb", "mtb_group_rail_trail", "mtb_group_rail_trail_blurb",
    "mtb_place_spring_mountain", "mtb_place_perkiomen",
    "mtb_kind_bike_park", "mtb_kind_rail_trail", "mtb_surface_crushed_stone", "mtb_kind_county_park",
    "mtb_link_official", "mtb_link_trailforks", "mtb_level_black", "mtb_link_map",
    "mtb_city_nyc", "mtb_city_nyc_blurb", "mtb_bike_hardrock", "mtb_gear_go_pro", "mtb_gear_go_pro_note",
    "mtb_tip_cold", "mtb_tip_cold_body", "mtb_transit_path",
]


def data(local=False) -> dict:
    assert build.validate(PAGE, build.media_index(MEDIA)) == []
    made = build.build(PAGE, MEDIA, RECORDS, build.LOCAL_BASE if local else build.BASE_URL, "2026-12-12", local=local)
    return json.loads(build.render(made))


def strings(keys=KEYS) -> dict:
    return {lang: {k: {"other": f"{k} ({lang})"} for k in keys} for lang in check.LANGS}


def problems(d, s=None, **kw) -> list[str]:
    return check.problems(d, strings() if s is None else s, **kw)


class TestCheck(unittest.TestCase):
    def test_what_the_builder_writes_passes(self):
        self.assertEqual(problems(data()), [])

    def test_implied_keys(self):
        self.assertEqual(sorted(check.implied_keys(data())), sorted(KEYS))
        self.assertEqual(check.ident("place", "spring-mountain"), "mtb_place_spring_mountain")

    def test_nine_languages(self):
        self.assertEqual(sorted(check.LANGS), sorted(["en", "zh", "es", "pt", "fr", "de", "it", "ja", "ko"]))

    def test_a_string_missing_in_one_language(self):
        s = strings()
        del s["ja"]["mtb_place_perkiomen"]
        self.assertEqual(problems(data(), s), ["i18n: mtb_place_perkiomen is missing or empty in ja"])

    def test_an_empty_string_counts_as_missing(self):
        s = strings()
        s["ko"]["mtb_tip_cold_body"] = {"other": "  "}
        s["de"]["mtb_tip_cold_body"] = {"other": ""}
        s["fr"]["mtb_tip_cold_body"] = "not a table"
        self.assertEqual(problems(data(), s), ["i18n: mtb_tip_cold_body is missing or empty in fr, de, ko"])

    def test_a_string_missing_everywhere(self):
        found = problems(data(), strings([k for k in KEYS if k != "mtb_link_trailforks"]))
        self.assertEqual(found, ["i18n: mtb_link_trailforks is missing or empty in en, zh, es, pt, fr, de, it, ja, ko"])

    def test_a_preview_build_must_not_ship(self):
        found = problems(data(local=True))
        self.assertEqual(len(found), 1, found)
        self.assertIn('"local": true', found[0])
        self.assertEqual(problems(data(local=True), allow_local=True), [])

    def test_a_release_needs_an_https_photo_base(self):
        d = data()
        d["photo_base"] = "/mtb-local/"
        self.assertEqual(problems(d), ["photo_base: not an https URL"])

    def test_every_place_needs_a_link(self):
        d = data()
        d["places"][1]["links"] = []
        self.assertEqual(problems(d), ["places[perkiomen]: a place needs at least one link"])
        del d["places"][1]["links"]
        self.assertEqual(problems(d), ["places[perkiomen]: a place needs at least one link"])
        d = data()
        d["wishlist"][0]["links"] = []  # only places must have one
        self.assertEqual(problems(d, strings([*KEYS])), [])

    def test_every_link_is_https(self):
        for change in (lambda d: d["places"][0]["links"][1].update(url="http://example.com/tf"),
                       lambda d: d["places"][0]["trails"][0].update(url="//example.com/rg"),
                       lambda d: d["transit"][0].update(url="path.example.com"),
                       lambda d: d["gear"][0]["links"][0].pop("url"),
                       lambda d: d["hero"].update(url="http://www.instagram.com/reel/x/")):
            d = data()
            change(d)
            found = problems(d)
            self.assertTrue(found and all("https" in line or "reel without url" in line for line in found), found)

    def test_no_banned_key_anywhere(self):
        for key in sorted(build.BANNED):
            for put in (lambda d, k: d["places"][0].update({k: 1}),
                        lambda d, k: d["places"][0]["trails"][1].update({k: {"x": 1}}),
                        lambda d, k: d["places"][0]["photos"][0].update({k: "tools/mtb/src/rock-line.jpg"}),
                        lambda d, k: d["transit"][0].update({k: "x"}),
                        lambda d, k: d.update({k: "x"})):
                d = data()
                put(d, key)
                found = problems(d)
                self.assertEqual(len(found), 1, (key, found))
                self.assertIn(f"never-published key '{key}'", found[0])

    def test_a_reels_own_src_is_allowed_and_nothing_else_on_it(self):
        d = data()
        self.assertEqual(d["hero"]["src"], "instagram/a/v.mp4")
        d["places"][0]["reels"][0]["gps"] = [1, 2]
        d["hero"]["note"] = "x"
        found = problems(d)
        self.assertEqual(len(found), 2, found)
        self.assertIn("mtb.places[spring-mountain].reels[Dd8ngIBJW3v]: has the never-published key 'gps'", found)

    def test_a_reel_src_must_be_a_cdn_path(self):
        for src in ("/Users/b/video.mp4", "../video.mp4", "https://elsewhere.example/v.mp4", ""):
            d = data()
            d["places"][0]["reels"][0]["src"] = src
            self.assertEqual(problems(d), ["places[spring-mountain].reels[0]: reel src is not a path under media_base"])

    def test_counts_must_match(self):
        d = data()
        self.assertEqual(d["counts"], {"places": 2, "states": 1, "reels": 1, "photos": 2, "trails": 2})
        d["counts"]["trails"] = 9
        self.assertIn("counts:", problems(d)[0])

    def test_shape(self):
        for change, said in (
            (lambda d: d.pop("tips"), "tips: not a list of entries"),
            (lambda d: d.update(updated="yesterday"), "updated: not a YYYY-MM-DD date"),
            (lambda d: d.update(media_base="cdn"), "media_base: not an https URL"),
            (lambda d: d.update(groups=["dirt", "dirt"]), "groups: not a list of distinct names"),
            (lambda d: d["places"][0].update(group="loop"), "places[spring-mountain]: group 'loop' is not in groups"),
            (lambda d: d["places"][0].pop("reels"), "places[spring-mountain]: reels is not a list"),
            (lambda d: d["places"][0]["photos"][0].pop("w"), "places[spring-mountain].photos[0]: photo without w/h"),
            (lambda d: d["places"][0]["photos"][0].update(s="food/x.webp"), "one of the page's own photos is not under mtb/"),
            (lambda d: d["places"][0]["photos"][1].update(g="x.webp"), "places[spring-mountain].photos[1]: photo g/s are not paths"),
            (lambda d: d["places"][0]["reels"][0].pop("poster"), "reel poster is not a path under media_base"),
            (lambda d: d["bikes"].append(dict(d["bikes"][0])), "bikes: every entry needs its own kebab-case key"),
            (lambda d: d["gear"][0]["links"][0].pop("type"), "gear[go-pro]: link without a type"),
            (lambda d: d.update(local=False), "local: must be true or absent"),
        ):
            d = data()
            change(d)
            found = problems(d, strings([*KEYS, "mtb_group_loop", "mtb_group_loop_blurb"]))
            self.assertTrue(any(said in line for line in found), (said, found))
        self.assertEqual(check.problems([], strings()), ["not a JSON object"])


class TestMain(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.i18n = self.tmp / "i18n"
        self.i18n.mkdir()
        for lang in check.LANGS:
            (self.i18n / f"{lang}.toml").write_text(
                "# strings\n\n" + "".join(f'[{k}]\nother = "{k} in {lang}"\n\n' for k in KEYS), encoding="utf-8")
        self.data = self.tmp / "mtb.json"

    def main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check.main(["--data", str(self.data), "--i18n", str(self.i18n), *args])
        return code, out.getvalue()

    def test_no_data_yet_is_fine(self):
        code, said = self.main()
        self.assertEqual(code, 0)
        self.assertIn("no mtb.json yet", said)

    def test_a_release_build_passes(self):
        self.data.write_text(build.render(data()))
        code, said = self.main()
        self.assertEqual(code, 0, said)
        self.assertIn("22 strings in 9 languages", said)

    def test_a_preview_build_fails_unless_allowed(self):
        self.data.write_text(build.render(data(local=True)))
        code, said = self.main()
        self.assertEqual(code, 1)
        self.assertIn("preview build", said)
        code, said = self.main("--allow-local")
        self.assertEqual(code, 0, said)

    def test_a_blank_string_in_one_file_fails(self):
        self.data.write_text(build.render(data()))
        path = self.i18n / "it.toml"
        path.write_text(path.read_text().replace('other = "mtb_bike_hardrock in it"', 'other = ""'))
        code, said = self.main()
        self.assertEqual(code, 1)
        self.assertIn("mtb_bike_hardrock is missing or empty in it", said)

    def test_an_unreadable_i18n_file_fails(self):
        self.data.write_text(build.render(data()))
        (self.i18n / "pt.toml").write_text("[broken\n")
        (self.i18n / "ko.toml").unlink()
        code, said = self.main()
        self.assertEqual(code, 1)
        self.assertIn("i18n/pt.toml: cannot read", said)
        self.assertIn("i18n/ko.toml: cannot read", said)

    def test_not_json(self):
        self.data.write_text("{")
        self.assertEqual(self.main()[0], 1)

    def test_the_committed_data_if_there_is_any(self):
        """What `make test-mtb` also runs: the real file, when it exists, is at least JSON with the lists."""
        if not check.DATA.exists():
            self.skipTest("no data/mtb.json yet")
        real = json.loads(check.DATA.read_text(encoding="utf-8"))
        for section in build.SECTIONS:
            self.assertIsInstance(real.get(section), list)


if __name__ == "__main__":
    unittest.main()
