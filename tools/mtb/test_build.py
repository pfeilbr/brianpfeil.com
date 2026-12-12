import contextlib
import copy
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

spec = importlib.util.spec_from_file_location("mtb_build", Path(__file__).with_name("build.py"))
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)

try:
    from PIL import Image
except ImportError:  # the sizing tests need pillow: uv run --with pillow python -m unittest ...
    Image = None

MEDIA = {
    "base_url": "https://cdn.example/",
    "items": [
        {"id": "20260601-Dd8ngIBJW3v", "date": "2026-06-01", "kind": "video", "caption": "rock garden laps",
         "permalink": "https://www.instagram.com/reel/Dd8ngIBJW3v/", "location": {"name": "SECRET-PLACE", "lat": 40.1},
         "tagged": ["somebody"], "reel": True,
         "media": [{"kind": "video", "src": "instagram/a/v.mp4", "thumb": "instagram/a/v-t.jpg", "w": 720, "h": 1280,
                    "poster": "instagram/a/v-p.jpg", "duration": 44.98,
                    "grid": ["instagram/a/v-g360.webp", "instagram/a/v-g720.webp"], "color": "#a19886"}]},
        # a shortcode with a "-" in it, no grid and a colour that is not a plain #rrggbb
        {"id": "20250704-Ab-cd_EF", "date": "2025-07-04", "kind": "video", "caption": "", "permalink": "https://www.instagram.com/reel/Ab-cd_EF/",
         "media": [{"kind": "video", "src": "instagram/b/v.mp4", "thumb": "instagram/b/v-t.jpg", "w": 1080, "h": 1920,
                    "poster": "instagram/b/v-p.jpg", "duration": 9.5, "color": "rgb(1,2,3)"}]},
        {"id": "20260215-Df9fGjPG_3y", "date": "2026-02-15", "kind": "carousel", "caption": "snow day",
         "permalink": "https://www.instagram.com/p/Df9fGjPG_3y/",
         "media": [{"kind": "photo", "src": "instagram/c/1.jpg", "thumb": "instagram/c/1-t.jpg", "w": 1080, "h": 1350,
                    "grid": ["instagram/c/1-g360.webp", "instagram/c/1-g720.webp"], "color": "#73757c"},
                   {"kind": "video", "src": "instagram/c/2.mp4", "thumb": "instagram/c/2-t.jpg", "w": 720, "h": 1280,
                    "poster": "instagram/c/2-p.jpg", "duration": 12.2}]},
    ],
}

PAGE = {
    "hero": {"reel": "Dd8ngIBJW3v"},
    "groups": ["dirt", "trail"],
    "places": [
        {"key": "spring-mountain", "name": "Spring Mountain", "where": "Spring Mount, PA", "group": "dirt", "kind": "bike-park",
         "years": [2021, 2026], "fav": True, "maps": "Spring Mountain Adventures, Spring Mount, PA", "season": {"opens": "April"},
         "reels": ["Dd8ngIBJW3v", "Ab-cd_EF"], "photos": ["sm-rock-line", "ig:Df9fGjPG_3y/0"],
         "links": [{"type": "official", "url": "https://example.com/sm"}, {"type": "trailforks", "url": "https://example.com/tf"}],
         "trails": [{"name": "Rock Garden", "level": "black", "url": "https://example.com/rg"}, {"name": "Easy Street"}]},
        {"key": "perkiomen-trail", "name": "Perkiomen Trail", "where": "Oaks, PA", "group": "trail", "kind": "rail-trail",
         "miles": 19, "surface": "crushed-stone", "links": [{"type": "official", "url": "https://example.com/pt"}],
         "trails": [{"name": "Main line", "level": "green"}]},
        {"key": "allaire", "name": "Allaire", "where": "Wall Township, NJ", "group": "dirt", "kind": "state-park",
         "reels": ["Dd8ngIBJW3v"], "links": [{"type": "official", "url": "https://example.com/al"}]},
    ],
    "wishlist": [{"key": "green-lane", "name": "Green Lane Park", "where": "Green Lane, PA",
                  "links": [{"type": "official", "url": "https://example.com/gl"}]}],
    "city": [{"key": "nyc", "reels": ["Ab-cd_EF"], "photos": ["ig:Df9fGjPG_3y/1"], "links": []}],
    "bikes": [{"key": "hardrock", "name": "Specialized Hardrock 29", "from": 2014, "to": 2025, "photos": ["hardrock-2014"], "links": []}],
    "gear": [{"key": "gopro", "photos": [], "reels": [], "links": [{"type": "official", "url": "https://example.com/gopro"}]}],
    "tips": [{"key": "cold", "photos": [], "reels": [], "links": []}],
    "transit": [{"key": "path", "name": "PATH", "url": "https://example.com/path"}],
    "photos": {"sm-rock-line": {"src": "tools/mtb/src/sm-rock-line.jpg"},
               "hardrock-2014": {"src": "tools/mtb/src/hardrock.jpg", "crop": [0, 0.1, 1, 0.9]},
               "never-used": {"src": "tools/mtb/src/never.jpg"}},
}

RECORDS = {"sm-rock-line": build.photo_record("sm-rock-line", "0123456789", 4000, 3000),
           "hardrock-2014": build.photo_record("hardrock-2014", "abcdefabcd", 480, 640)}
INDEX = build.media_index(MEDIA)


def page(**changes) -> dict:
    return {**copy.deepcopy(PAGE), **changes}


def built(p=None, **kw) -> dict:
    return build.build(p or PAGE, MEDIA, RECORDS, kw.pop("photo_base", build.LOCAL_BASE), kw.pop("date", "2026-12-12"), **kw)


def errors(p) -> list[str]:
    return build.validate(p, INDEX, lambda src: True)


def keys_in(value, skip_reel_src=True, _reel=False):
    """Every key anywhere in the data (a reel's own src aside: that is its video on the CDN)."""
    if isinstance(value, dict):
        for k, v in value.items():
            if not (skip_reel_src and _reel and k == "src"):
                yield k
            yield from keys_in(v, skip_reel_src, k == "reels" or (k == "hero" and "s" not in v))
    elif isinstance(value, list):
        for v in value:
            yield from keys_in(v, skip_reel_src, _reel)


class TestReelJoin(unittest.TestCase):
    def test_a_reel_is_joined_from_media_by_shortcode(self):
        r = built()["places"][0]["reels"][0]
        self.assertEqual(r, {
            "id": "Dd8ngIBJW3v", "url": "https://www.instagram.com/reel/Dd8ngIBJW3v/", "date": "2026-06-01",
            "caption": "rock garden laps", "poster": "instagram/a/v-p.jpg", "src": "instagram/a/v.mp4", "w": 720, "h": 1280,
            "d": 45, "g": ["instagram/a/v-g360.webp", "instagram/a/v-g720.webp"], "c": "#a19886"})
        self.assertEqual(list(r), ["id", "url", "date", "caption", "poster", "src", "w", "h", "d", "g", "c"])

    def test_shortcode_is_everything_after_the_first_dash(self):
        self.assertEqual(build.shortcode("20250704-Ab-cd_EF"), "Ab-cd_EF")
        self.assertIn("Ab-cd_EF", INDEX)

    def test_no_grid_falls_back_to_the_thumb_and_an_odd_colour_is_left_out(self):
        r = built()["places"][0]["reels"][1]
        self.assertEqual(r["g"], ["instagram/b/v-t.jpg"])
        self.assertNotIn("c", r)
        self.assertEqual(r["d"], 10)

    def test_nothing_else_of_the_instagram_item_comes_along(self):
        text = json.dumps(built())
        for private in ("SECRET-PLACE", "location", "tagged", "somebody"):
            self.assertNotIn(private, text)

    def test_hero_reel_and_media_base(self):
        data = built()
        self.assertEqual(data["hero"]["id"], "Dd8ngIBJW3v")
        self.assertEqual(data["media_base"], "https://cdn.example/")

    def test_no_hero_no_key(self):
        self.assertNotIn("hero", built(page(hero=None)))


class TestPhotos(unittest.TestCase):
    def test_ig_ref_is_the_nth_media_from_zero(self):
        p = built()["places"][0]["photos"][1]
        self.assertEqual(p, {"id": "ig-Df9fGjPG_3y-0", "m": True, "g": ["instagram/c/1-g360.webp", "instagram/c/1-g720.webp"],
                             "s": "instagram/c/1.jpg", "w": 1080, "h": 1350})

    def test_ig_ref_to_a_video_shows_its_poster(self):
        p = built()["city"][0]["photos"][0]
        self.assertEqual(p, {"id": "ig-Df9fGjPG_3y-1", "m": True, "g": ["instagram/c/2-t.jpg"], "s": "instagram/c/2-p.jpg",
                             "w": 720, "h": 1280})

    def test_own_photo_record(self):
        p = built()["places"][0]["photos"][0]
        self.assertEqual(p, {"id": "sm-rock-line", "g": ["mtb/sm-rock-line-0123456789-360.webp", "mtb/sm-rock-line-0123456789-720.webp"],
                             "s": "mtb/sm-rock-line-0123456789-1080.webp", "w": 1080, "h": 810})
        self.assertNotIn("m", p)

    def test_hero_photo(self):
        self.assertEqual(built(page(hero={"photo": "sm-rock-line"}))["hero"]["s"], "mtb/sm-rock-line-0123456789-1080.webp")
        self.assertEqual(built(page(hero={"photo": "ig:Df9fGjPG_3y/0"}))["hero"]["id"], "ig-Df9fGjPG_3y-0")

    def test_used_photos_are_the_pages_own_in_use_each_once(self):
        p = page()
        p["tips"][0]["photos"] = ["sm-rock-line"]
        self.assertEqual(build.used_photos(p), ["sm-rock-line", "hardrock-2014"])

    def test_never_upscaled(self):
        self.assertEqual(build.photo_record("x", "h", 480, 640),
                         {"id": "x", "g": ["mtb/x-h-360.webp", "mtb/x-h-480.webp"], "s": "mtb/x-h-480.webp", "w": 480, "h": 640})
        self.assertEqual(build.photo_record("x", "h", 300, 200),
                         {"id": "x", "g": ["mtb/x-h-300.webp", "mtb/x-h-300.webp"], "s": "mtb/x-h-300.webp", "w": 300, "h": 200})
        self.assertEqual(build.photo_record("x", "h", 900, 600)["s"], "mtb/x-h-900.webp")
        self.assertEqual(build.photo_record("x", "h", 6000, 4000)["h"], 720)


class TestShape(unittest.TestCase):
    def test_top_level_keys_in_a_stable_order(self):
        self.assertEqual(list(built(local=True)), ["updated", "media_base", "photo_base", "local", "hero", "groups", "places", "wishlist",
                                                   "city", "bikes", "gear", "tips", "transit", "counts"])
        self.assertNotIn("local", built(photo_base=build.BASE_URL))

    def test_missing_lists_come_out_empty(self):
        data = build.build({}, MEDIA, {}, build.LOCAL_BASE, "2026-12-12")
        for k in ("groups", *build.SECTIONS):
            self.assertEqual(data[k], [])
        self.assertEqual(data["counts"], {"places": 0, "states": 0, "reels": 0, "photos": 0, "trails": 0})
        self.assertEqual(build.validate({}, INDEX), [])

    def test_unknown_keys_pass_through_in_place(self):
        p = built()["places"][0]
        self.assertEqual(p["season"], {"opens": "April"})
        self.assertEqual(p["maps"], "Spring Mountain Adventures, Spring Mount, PA")
        self.assertEqual(list(p)[:5], ["key", "name", "where", "group", "kind"])
        self.assertEqual(built()["bikes"][0]["from"], 2014)

    def test_a_place_always_has_reels_and_photos_lists(self):
        p = built()["places"][1]
        self.assertEqual((p["reels"], p["photos"]), ([], []))
        self.assertNotIn("reels", built()["wishlist"][0])
        self.assertNotIn("reels", built()["transit"][0])

    def test_the_photos_table_is_not_published(self):
        data = built()
        self.assertNotIn("photos", [k for k in data if not isinstance(data[k], list)])
        self.assertNotIn("never-used", json.dumps(data))
        self.assertNotIn("tools/mtb/src", json.dumps(data))


class TestNeverPublished(unittest.TestCase):
    def test_banned_keys_are_dropped_at_any_depth(self):
        p = page()
        place = p["places"][0]
        place.update({"lat": 40.2761, "lon": -75.4599, "gps": [40.2761, -75.4599], "note": "PRIVATE-NOTE", "source": "PRIVATE-SOURCE",
                      "evidence": "PRIVATE-EVIDENCE", "src": "PRIVATE-SRC"})
        place["links"][0].update({"note": "PRIVATE-LINK-NOTE", "source": "PRIVATE-LINK-SOURCE"})
        place["trails"][0].update({"gps": {"lat": 1.5, "lon": 2.5}, "evidence": "PRIVATE-TRAIL"})
        place["season"] = {"opens": "April", "deep": [{"lat": 9.75, "keep": {"src": "PRIVATE-DEEP", "ok": 1}}]}
        for section in ("wishlist", "city", "bikes", "gear", "tips", "transit"):
            p[section][0].update({"lat": 40.5, "note": f"PRIVATE-{section}", "evidence": ["PRIVATE-LIST"], "source": {"a": "PRIVATE-MAP"}})
        data = built(p)
        self.assertEqual(set(keys_in(data)) & build.BANNED, set())
        text = json.dumps(data)
        for private in ("PRIVATE", "40.2761", "75.4599", "9.75"):
            self.assertNotIn(private, text)
        self.assertEqual(data["places"][0]["season"], {"opens": "April", "deep": [{"keep": {"ok": 1}}]})
        self.assertEqual(data["places"][0]["links"][0], {"type": "official", "url": "https://example.com/sm"})

    def test_the_only_src_left_is_a_reels_video(self):
        srcs = [k for k in keys_in(built(), skip_reel_src=False) if k == "src"]
        self.assertEqual(len(srcs), 5)  # hero + 2 + 1 at places + 1 at city: one per reel record
        self.assertEqual(built()["hero"]["src"], "instagram/a/v.mp4")

    def test_the_page_file_is_left_as_it_was(self):
        p = page()
        p["places"][0]["lat"] = 1.0
        before = copy.deepcopy(p)
        built(p)
        self.assertEqual(p, before)

    def test_yaml_dates_become_text(self):
        import datetime

        self.assertEqual(build.clean({"since": datetime.date(2021, 5, 1)}), {"since": "2021-05-01"})


class TestCounts(unittest.TestCase):
    def test_counts(self):
        # states: PA, PA, NJ; reels: two shortcodes used five times; photos: 2 own + 2 ig; trails: 2 + 1
        self.assertEqual(built()["counts"], {"places": 3, "states": 2, "reels": 2, "photos": 4, "trails": 3})

    def test_hero_counts_once(self):
        p = page(hero={"photo": "ig:Df9fGjPG_3y/0"})
        self.assertEqual(built(p)["counts"]["photos"], 4)
        p = page(hero={"photo": "sm-rock-line"}, places=[])
        self.assertEqual(built(p)["counts"], {"places": 0, "states": 0, "reels": 1, "photos": 3, "trails": 0})


class TestErrors(unittest.TestCase):
    def test_the_fixture_is_clean(self):
        self.assertEqual(errors(PAGE), [])

    def test_unknown_reel(self):
        p = page()
        p["places"][0]["reels"].append("NoSuchReel")
        self.assertEqual(errors(p), ["places[spring-mountain]: unknown reel NoSuchReel (not in data/media.yaml)"])
        self.assertIn("hero: unknown reel Nope", errors(page(hero={"reel": "Nope"}))[0])

    def test_a_photo_post_is_not_a_reel(self):
        p = page()
        p["city"][0]["reels"] = ["Df9fGjPG_3y"]
        self.assertIn("city[nyc]: Df9fGjPG_3y is not a reel", errors(p)[0])

    def test_unknown_photo_id(self):
        p = page()
        p["bikes"][0]["photos"] = ["no-such-photo"]
        self.assertEqual(errors(p), ["bikes[hardrock]: unknown photo id no-such-photo (not under photos:)"])

    def test_unknown_ig_photo(self):
        for ref, said in (("ig:NoSuch/0", "NoSuch is not in data/media.yaml"), ("ig:Df9fGjPG_3y/2", "has 2 media"),
                          ("ig:Df9fGjPG_3y", "want ig:<shortcode>/<n>")):
            p = page()
            p["tips"][0]["photos"] = [ref]
            found = errors(p)
            self.assertEqual(len(found), 1, found)
            self.assertIn(said, found[0])

    def test_missing_source_file(self):
        found = build.validate(PAGE, INDEX, lambda src: "hardrock" not in src)
        self.assertEqual(found, ["photos[hardrock-2014]: missing source file tools/mtb/src/hardrock.jpg"])
        p = page()
        del p["photos"]["sm-rock-line"]["src"]
        self.assertEqual(errors(p), ["photos[sm-rock-line]: no src"])

    def test_an_unused_photo_is_not_checked(self):
        self.assertEqual(build.validate(PAGE, INDEX, lambda src: "never" not in src), [])

    def test_duplicate_keys(self):
        p = page()
        p["places"].append(copy.deepcopy(p["places"][0]))
        p["transit"].append({"key": "path", "name": "PATH again", "url": "https://example.com/p2"})
        p["groups"].append("dirt")
        self.assertEqual(errors(p), ["groups: duplicate key dirt", "places: duplicate key spring-mountain", "transit: duplicate key path"])

    def test_key_must_be_kebab_case(self):
        p = page()
        p["gear"][0]["key"] = "Go Pro"
        del p["tips"][0]["key"]
        found = errors(p)
        self.assertEqual(len(found), 2)
        self.assertIn("gear: key 'Go Pro' is not kebab-case", found[0])

    def test_group_not_in_groups(self):
        p = page()
        p["places"][1]["group"] = "loop"
        del p["places"][2]["group"]
        self.assertEqual(errors(p), ["places[perkiomen-trail]: group 'loop' is not in groups", "places[allaire]: group None is not in groups"])

    def test_link_without_an_https_url(self):
        p = page()
        p["places"][0]["links"][0]["url"] = "http://example.com/sm"
        p["wishlist"][0]["links"].append({"type": "trailforks"})
        p["places"][0]["trails"][0]["url"] = "example.com/rg"
        p["transit"][0]["url"] = "ftp://example.com"
        found = errors(p)
        self.assertEqual(len(found), 4, found)
        for line in found:
            self.assertIn("link without an https URL", line)
        self.assertIn("places[spring-mountain]", found[0])
        self.assertIn("transit[path]", found[-1])

    def test_link_without_a_type(self):
        p = page()
        p["gear"][0]["links"][0].pop("type")
        self.assertEqual(errors(p), ["gear[gopro]: link without a type ('https://example.com/gopro')"])

    def test_bad_crop(self):
        for crop in ([0, 0, 1], [0.5, 0, 0.5, 1], [0, 0, 1.2, 1], "all"):
            p = page()
            p["photos"]["sm-rock-line"]["crop"] = crop
            self.assertIn("photos[sm-rock-line]: crop must be", errors(p)[0])

    def test_hero_needs_a_reel_or_a_photo(self):
        self.assertIn("hero: needs one of", errors(page(hero={"reel": "Dd8ngIBJW3v", "photo": "sm-rock-line"}))[0])
        self.assertIn("hero: needs one of", errors(page(hero={"video": "x"}))[0])

    def test_every_error_is_reported_together(self):
        p = page(hero={"reel": "Nope"})
        p["places"][0]["group"] = "loop"
        p["places"][0]["photos"].append("missing-id")
        p["places"][1]["links"][0]["url"] = "http://example.com"
        p["city"].append({"key": "nyc"})
        found = build.validate(p, INDEX, lambda src: False)
        self.assertEqual(len(found), 7, found)  # the five above + both used photos' source files


class TestUnchanged(unittest.TestCase):
    def test_same_ignores_updated_only(self):
        old = json.loads(build.render(built(date="2026-01-01")))
        self.assertTrue(build.same(old, built(date="2026-12-12")))
        p = page()
        p["places"][0]["fav"] = False
        self.assertFalse(build.same(old, built(p)))
        self.assertEqual(build.changed_keys(old, built(p)), ["places"])
        self.assertFalse(build.same(None, built()))
        self.assertFalse(build.same(old, built(photo_base=build.BASE_URL)))

    def test_render_is_one_space_indent_with_a_trailing_newline(self):
        text = build.render({"updated": "2026-12-12", "groups": ["dirt"], "name": "Zürich"})
        self.assertEqual(text, '{\n "updated": "2026-12-12",\n "groups": [\n  "dirt"\n ],\n "name": "Zürich"\n}\n')


class TestMain(unittest.TestCase):
    """End to end, on a page with no photos of its own (so neither pillow nor pyyaml is needed)."""

    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        p = page(photos={})
        p["places"][0]["photos"] = ["ig:Df9fGjPG_3y/0"]
        p["bikes"][0]["photos"] = []
        self.page = p
        self.page_file = self.tmp / "page.json"
        self.media_file = self.tmp / "media.json"
        self.media_file.write_text(json.dumps(MEDIA))
        self.out = self.tmp / "data" / "mtb.json"
        self.write_page()
        # no AWS, ever: any command at all fails the test
        self.run_cmd = self.enterContext(mock.patch.object(build.subprocess, "run", side_effect=AssertionError("ran a command")))

    def write_page(self):
        self.page_file.write_text(json.dumps(self.page))

    def main(self, *args, code=0):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            got = build.main(["--page", str(self.page_file), "--media", str(self.media_file), "--out", str(self.out), *args])
        self.assertEqual(got, code, out.getvalue() + err.getvalue())
        return out.getvalue() + err.getvalue()

    def test_preview_writes_local_data(self):
        self.main("--date", "2026-12-01")
        data = json.loads(self.out.read_text())
        self.assertEqual((data["updated"], data["photo_base"], data["local"]), ("2026-12-01", "/mtb-local/", True))
        self.assertEqual(data["counts"], {"places": 3, "states": 2, "reels": 2, "photos": 2, "trails": 3})
        self.assertTrue(self.out.read_text().endswith("}\n"))
        self.run_cmd.assert_not_called()

    def test_a_rerun_with_nothing_changed_writes_nothing(self):
        self.main("--date", "2026-12-01")
        before = self.out.read_bytes()
        self.out.touch()
        stamp = self.out.stat().st_mtime_ns
        said = self.main("--date", "2026-12-25")
        self.assertIn("unchanged", said)
        self.assertEqual(self.out.read_bytes(), before)
        self.assertEqual(self.out.stat().st_mtime_ns, stamp)

    def test_a_change_moves_updated(self):
        self.main("--date", "2026-12-01")
        self.page["places"][0]["fav"] = False
        self.write_page()
        said = self.main("--date", "2026-12-25")
        self.assertIn("changed: places", said)
        self.assertEqual(json.loads(self.out.read_text())["updated"], "2026-12-25")

    def test_dry_run_writes_nothing(self):
        said = self.main("--dry-run")
        self.assertFalse(self.out.exists())
        self.assertFalse(self.out.parent.exists())
        self.assertIn("would write", said)
        self.main()
        self.assertIn("would leave", self.main("--dry-run"))
        self.assertIn("would write", self.main("--dry-run", "--release", "--data-only"))
        self.assertEqual(json.loads(self.out.read_text())["local"], True)

    def test_errors_exit_1_and_write_nothing(self):
        self.page["places"][0]["reels"] = ["NoSuchReel"]
        self.page["places"][1]["group"] = "loop"
        self.write_page()
        said = self.main(code=1)
        self.assertIn("error: places[spring-mountain]: unknown reel NoSuchReel", said)
        self.assertIn("error: places[perkiomen-trail]: group 'loop' is not in groups", said)
        self.assertFalse(self.out.exists())

    def test_release_data_only_points_at_the_cdn(self):
        self.main()
        self.main("--release", "--data-only")
        data = json.loads(self.out.read_text())
        self.assertEqual(data["photo_base"], build.BASE_URL)
        self.assertNotIn("local", data)
        self.run_cmd.assert_not_called()

    def test_a_trial_release_leaves_the_real_preview_folder(self):
        local = self.tmp / "static" / "mtb-local"
        local.mkdir(parents=True)
        with mock.patch.object(build, "LOCAL", local):
            self.main("--release", "--data-only")
        self.assertTrue(local.exists())

    def test_a_real_release_removes_the_preview_folder(self):
        local = self.tmp / "static" / "mtb-local"
        (local / "mtb").mkdir(parents=True)
        (local / "mtb" / "x-1-360.webp").write_bytes(b"x")
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(build, "LOCAL", local), mock.patch.object(build, "DATA", self.out), \
                mock.patch.object(build, "BUILD", self.tmp / "build"), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            got = build.main(["--page", str(self.page_file), "--media", str(self.media_file), "--release"])
        self.assertEqual(got, 0, out.getvalue() + err.getvalue())
        self.assertFalse(local.exists())
        self.assertNotIn("local", json.loads(self.out.read_text()))
        self.run_cmd.assert_not_called()  # no photos of the page's own: nothing to upload, so no sign-in check either

    def test_data_only_needs_release(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            build.main(["--page", str(self.page_file), "--out", str(self.out), "--data-only"])

    def test_no_page_file(self):
        self.page_file.unlink()
        self.assertIn("no page file", self.main(code=1))


@unittest.skipIf(Image is None, "needs pillow")
class TestSizes(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.src = self.tmp / "src"
        self.src.mkdir()
        self.out = self.tmp / "out"

    def photo(self, name, size, **save):
        im = Image.new("RGB", size)
        im.putdata([(x * 255 // size[0], y * 255 // size[1], 90) for y in range(size[1]) for x in range(size[0])])
        im.save(self.src / name, **save)
        return {"src": str(self.src / name)}

    def widths(self, rec):
        return [self.look(n)[0] for n in (*rec["g"], rec["s"])]

    def look(self, name, folder=None):
        """(size, format, mode, info, exif) of a file, closed again."""
        with Image.open((folder or self.out) / name) as im:
            return im.size, im.format, im.mode, dict(im.info), dict(im.getexif())

    def test_grid_and_full_sizes(self):
        photos = {"big": self.photo("big.jpg", (2400, 1600))}
        records, made, errs = build.derive(photos, ["big"], self.tmp, self.out)
        self.assertEqual(errs, [])
        rec = records["big"]
        self.assertEqual(self.widths(rec), [(360, 240), (720, 480), (1080, 720)])
        self.assertEqual((rec["w"], rec["h"]), (1080, 720))
        self.assertEqual(sorted(made), sorted([*rec["g"], rec["s"]]))
        self.assertRegex(rec["s"], r"^mtb/big-[0-9a-f]{10}-1080\.webp$")
        self.assertEqual(self.look(rec["s"])[1], "WEBP")

    def test_never_upscaled(self):
        photos = {"small": self.photo("small.png", (480, 640)), "tiny": self.photo("tiny.png", (300, 200))}
        records, made, _ = build.derive(photos, ["small", "tiny"], self.tmp, self.out)
        self.assertEqual(self.widths(records["small"]), [(360, 480), (480, 640), (480, 640)])
        self.assertEqual(records["small"]["g"][1], records["small"]["s"])
        self.assertEqual((records["small"]["w"], records["small"]["h"]), (480, 640))
        self.assertEqual(self.widths(records["tiny"]), [(300, 200)] * 3)
        self.assertEqual(len(made), 3)  # 360 + 480 for one, 300 for the other

    def test_a_second_run_makes_nothing(self):
        photos = {"big": self.photo("big.jpg", (1200, 800))}
        first, made, _ = build.derive(photos, ["big"], self.tmp, self.out)
        again, made_again, _ = build.derive(photos, ["big"], self.tmp, self.out)
        self.assertEqual((again, made_again), (first, []))

    def test_dry_run_plans_without_writing(self):
        photos = {"big": self.photo("big.jpg", (1200, 800))}
        records, made, _ = build.derive(photos, ["big"], self.tmp, self.out, write=False)
        self.assertEqual(len(made), 3)
        self.assertFalse(self.out.exists())
        self.assertEqual(records, build.derive(photos, ["big"], self.tmp, self.out)[0])

    def test_exif_rotation_is_applied_and_exif_is_gone(self):
        exif = Image.Exif()
        exif[0x0112] = 6  # shot in portrait: rotate 90 degrees to show
        exif[0x010F] = "SECRET-CAMERA"
        exif[0x8825] = {1: "N", 2: (40.0, 16.0, 34.0), 3: "W", 4: (75.0, 27.0, 36.0)}
        photos = {"tall": self.photo("tall.jpg", (800, 400), exif=exif)}
        self.assertEqual(self.look("tall.jpg", self.src)[4].get(0x0112), 6)
        rec = build.derive(photos, ["tall"], self.tmp, self.out)[0]["tall"]
        self.assertEqual(self.widths(rec), [(360, 720), (400, 800), (400, 800)])
        self.assertEqual((rec["w"], rec["h"]), (400, 800))
        for name in (*rec["g"], rec["s"]):
            _, _, _, info, exif = self.look(name)
            self.assertEqual(exif, {})
            self.assertNotIn("exif", info)
            self.assertNotIn("icc_profile", info)
            self.assertNotIn(b"SECRET-CAMERA", (self.out / name).read_bytes())
            self.assertNotIn(b"EXIF", (self.out / name).read_bytes())

    def test_a_colour_profile_is_converted_and_not_kept(self):
        from PIL import ImageCms

        icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
        photos = {"p": self.photo("p.jpg", (500, 500), icc_profile=icc)}
        rec = build.derive(photos, ["p"], self.tmp, self.out)[0]["p"]
        _, _, mode, info, _ = self.look(rec["s"])
        self.assertEqual(mode, "RGB")
        self.assertNotIn("icc_profile", info)

    def test_crop_is_fractions_and_changes_the_name(self):
        whole = {"c": self.photo("c.jpg", (2000, 1000))}
        cropped = {"c": {**whole["c"], "crop": [0.25, 0, 0.75, 1]}}
        a = build.derive(whole, ["c"], self.tmp, self.out)[0]["c"]
        b = build.derive(cropped, ["c"], self.tmp, self.out)[0]["c"]
        self.assertEqual(self.widths(b), [(360, 360), (720, 720), (1000, 1000)])
        self.assertNotEqual(a["s"].split("-")[1], b["s"].split("-")[1])
        self.assertEqual(build.photo_size(self.src / "c.jpg", [0.25, 0, 0.75, 1]), (1000, 1000))

    def test_an_unreadable_photo_is_one_error_line(self):
        (self.src / "bad.jpg").write_bytes(b"not a picture")
        records, made, errs = build.derive({"bad": {"src": str(self.src / "bad.jpg")}}, ["bad"], self.tmp, self.out)
        self.assertEqual((records, made), ({}, []))
        self.assertEqual(len(errs), 1)
        self.assertIn("photos[bad]: cannot read", errs[0])

    def test_stale_sizes_are_found(self):
        photos = {"big": self.photo("big.jpg", (1200, 800))}
        records = build.derive(photos, ["big"], self.tmp, self.out)[0]
        (self.out / "mtb" / "old-0000000000-360.webp").write_bytes(b"x")
        self.assertEqual([p.name for p in build.stale(self.out, records)], ["old-0000000000-360.webp"])


@unittest.skipIf(Image is None, "needs pillow")
class TestMainWithPhotos(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for name, size in (("sm.jpg", (1600, 1200)), ("hardrock.jpg", (480, 640))):
            Image.new("RGB", size, (40, 90, 60)).save(self.tmp / name)
        self.page = page(photos={"sm-rock-line": {"src": str(self.tmp / "sm.jpg")},
                                 "hardrock-2014": {"src": str(self.tmp / "hardrock.jpg"), "crop": [0, 0.25, 1, 0.75]}})
        self.page_file = self.tmp / "page.json"
        self.page_file.write_text(json.dumps(self.page))
        self.media_file = self.tmp / "media.json"
        self.media_file.write_text(json.dumps(MEDIA))
        self.out = self.tmp / "data" / "mtb.json"
        self.calls = []

    def aws(self, signed_in=True):
        def run(cmd, **kw):
            self.calls.append(cmd)
            return mock.Mock(returncode=0 if signed_in else 255, stdout="", stderr="")
        return mock.patch.object(build.subprocess, "run", side_effect=run)

    def main(self, *args, code=0):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            got = build.main(["--page", str(self.page_file), "--media", str(self.media_file), "--out", str(self.out), *args])
        self.assertEqual(got, code, out.getvalue() + err.getvalue())
        return out.getvalue() + err.getvalue()

    def test_preview_keeps_the_photos_local(self):
        with self.aws():
            self.main()
            data = json.loads(self.out.read_text())
            local = self.out.parent / "mtb-local"
            photo = data["places"][0]["photos"][0]
            for name in (*photo["g"], photo["s"]):
                self.assertTrue((local / name).is_file(), name)
            bike = data["bikes"][0]["photos"][0]
            self.assertEqual((bike["w"], bike["h"]), (480, 320))
            self.assertEqual(data["local"], True)
            self.assertNotIn(str(self.tmp), self.out.read_text())
            self.assertIn("unchanged", self.main())
            # a photo dropped from the page: its sizes go too
            self.page["bikes"][0]["photos"] = []
            self.page_file.write_text(json.dumps(self.page))
            self.assertIn("removed 2 no longer used", self.main())
            self.assertEqual(len(list((local / "mtb").glob("*.webp"))), 3)
        self.assertEqual(self.calls, [])

    def test_release_uploads_the_sizes_and_keeps_the_sources(self):
        with self.aws():
            self.main("--release")
        self.assertEqual(self.calls[0], ["aws", "sts", "get-caller-identity"])
        sync = self.calls[1]
        self.assertEqual(sync[:5], ["aws", "s3", "sync", str(self.out.parent / "mtb-out" / "mtb"), "s3://brianpfeil-media01/mtb/"])
        self.assertEqual(sync[sync.index("--cache-control") + 1], "public, max-age=31536000, immutable")
        self.assertEqual(self.calls[2], ["aws", "s3", "ls", "s3://com.brianpfeil.media/derived/review/mtb-page/src/"])
        copies = self.calls[3:]
        self.assertEqual([c[:3] for c in copies], [["aws", "s3", "cp"]] * 2)
        self.assertEqual(copies[0][3], str(self.tmp / "sm.jpg"))
        self.assertRegex(copies[0][4], r"^s3://com\.brianpfeil\.media/derived/review/mtb-page/src/sm-rock-line-[0-9a-f]{10}\.jpg$")
        data = json.loads(self.out.read_text())
        self.assertEqual(data["photo_base"], build.BASE_URL)
        self.assertNotIn("local", data)

    def test_sources_already_kept_are_not_copied_again(self):
        name = next(iter(build.source_names(self.page["photos"], ["sm-rock-line"], self.tmp)))

        def run(cmd, **kw):
            self.calls.append(cmd)
            return mock.Mock(returncode=0, stdout=f"2026-12-12 10:00:00     12345 {name}\n" if cmd[2] == "ls" else "", stderr="")
        with mock.patch.object(build.subprocess, "run", side_effect=run):
            self.main("--release")
        self.assertEqual(len([c for c in self.calls if c[2] == "cp"]), 1)

    def test_release_signed_out_stops_before_anything(self):
        with self.aws(signed_in=False):
            said = self.main("--release", code=1)
        self.assertIn("not signed in to AWS", said)
        self.assertEqual(self.calls, [["aws", "sts", "get-caller-identity"]])
        self.assertFalse(self.out.exists())
        self.assertFalse((self.out.parent / "mtb-out").exists())

    def test_release_dry_run_and_data_only_call_nothing(self):
        with self.aws():
            said = self.main("--release", "--dry-run")
            self.assertIn("would make 5 web size(s)", said)
            self.assertFalse(self.out.parent.exists())
            self.main("--release", "--data-only")
        self.assertEqual(self.calls, [])
        self.assertTrue(self.out.exists())


if __name__ == "__main__":
    unittest.main()
