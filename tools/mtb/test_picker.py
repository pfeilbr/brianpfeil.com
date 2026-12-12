"""Tests for the /mountain-biking/ picker's pure parts (no server, no pyyaml, no pillow)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import picker  # noqa: E402

REELS = {"REEL1", "REEL2"}
CANDS = {"2026-10-01-perk-abc123": {"id": "2026-10-01-perk-abc123", "file": "2026-10-01-perk-abc123.JPG"}}


def page():
    return {
        "hero": {"reel": "REEL1"},
        "places": [{"key": "perk", "name": "Perkiomen", "reels": ["REEL1"], "photos": ["p1", "ig:REEL9/2"], "links": [{"type": "official"}]},
                   {"key": "empty", "name": "Empty"}],
        "gear": [{"key": "lock"}],
        "transit": [{"key": "path"}],
        "photos": {"p1": {"src": "tools/mtb/src/p1.jpg"}},
    }


class ApplyPicks(unittest.TestCase):
    def test_photos_and_reels_are_split_and_keep_their_order(self):
        new, copies, problems = picker.apply_picks(page(), {"slots": {"places/perk": ["REEL2", "ig:REEL9/2", "REEL1", "p1"]}}, REELS, CANDS)
        e = new["places"][0]
        self.assertEqual((e["photos"], e["reels"]), (["ig:REEL9/2", "p1"], ["REEL2", "REEL1"]))
        self.assertEqual((copies, problems), ({}, []))
        self.assertEqual(e["links"], [{"type": "official"}])  # nothing else on the entry is touched

    def test_an_emptied_spot_loses_both_lists(self):
        new, _, _ = picker.apply_picks(page(), {"slots": {"places/perk": []}}, REELS, CANDS)
        self.assertNotIn("photos", new["places"][0])
        self.assertNotIn("reels", new["places"][0])

    def test_spots_not_named_are_left_alone(self):
        new, _, _ = picker.apply_picks(page(), {"slots": {"gear/lock": ["p1"]}}, REELS, CANDS)
        self.assertEqual(new["places"], page()["places"])
        self.assertEqual(new["gear"][0]["photos"], ["p1"])
        self.assertEqual(new["hero"], {"reel": "REEL1"})

    def test_a_candidate_becomes_a_page_photo_with_a_file_to_copy(self):
        new, copies, problems = picker.apply_picks(page(), {"slots": {"places/empty": ["cand:2026-10-01-perk-abc123"]}}, REELS, CANDS)
        self.assertEqual(new["places"][1]["photos"], ["2026-10-01-perk-abc123"])
        self.assertEqual(new["photos"]["2026-10-01-perk-abc123"], {"src": "tools/mtb/src/2026-10-01-perk-abc123.jpg"})
        self.assertEqual(copies, {"2026-10-01-perk-abc123": "2026-10-01-perk-abc123.JPG"})
        self.assertEqual(problems, [])

    def test_a_ref_picked_twice_is_kept_once(self):
        new, _, _ = picker.apply_picks(page(), {"slots": {"places/empty": ["p1", "p1", "REEL1", "REEL1"]}}, REELS, CANDS)
        self.assertEqual((new["places"][1]["photos"], new["places"][1]["reels"]), (["p1"], ["REEL1"]))

    def test_unknown_spots_and_candidates_are_reported_not_written(self):
        new, copies, problems = picker.apply_picks(page(), {"slots": {"places/nope": ["p1"], "transit/path": ["p1"], "places/empty": ["cand:missing"]}}, REELS, CANDS)
        self.assertEqual(len(problems), 3)
        self.assertEqual(copies, {})
        self.assertNotIn("photos", new["transit"][0])
        self.assertNotIn("photos", new["places"][1])

    def test_the_hero_takes_a_video_only(self):
        new, _, problems = picker.apply_picks(page(), {"hero": "REEL2"}, REELS, CANDS)
        self.assertEqual((new["hero"], problems), ({"reel": "REEL2"}, []))
        new, _, problems = picker.apply_picks(page(), {"hero": "p1"}, REELS, CANDS)
        self.assertEqual(new["hero"], {"reel": "REEL1"})
        self.assertEqual(len(problems), 1)
        new, _, _ = picker.apply_picks(page(), {"hero": None}, REELS, CANDS)
        self.assertNotIn("hero", new)

    def test_the_page_passed_in_is_not_changed(self):
        before = page()
        picker.apply_picks(before, {"hero": "REEL2", "slots": {"places/perk": []}}, REELS, CANDS)
        self.assertEqual(before, page())


class Helpers(unittest.TestCase):
    def test_the_lead_is_the_first_video_or_wide_photo(self):
        self.assertEqual(picker.lead_index([{"w": 360}, {"w": 1080}, {"video": True}]), 1)
        self.assertEqual(picker.lead_index([{"w": 360}, {"video": True}]), 1)
        self.assertEqual(picker.lead_index([{"w": 360}, {}]), -1)

    def test_the_header_comment_is_the_leading_comment_lines(self):
        self.assertEqual(picker.header_comment("# a\n# b\nhero:\n# not this\n"), "# a\n# b\n")
        self.assertEqual(picker.header_comment("hero:\n"), "")

    def test_file_names_cannot_leave_the_folder(self):
        for bad in ("../x.jpg", "a/b.jpg", ".hidden.jpg", ""):
            self.assertIsNone(picker.SAFE_NAME.match(bad), bad)
        self.assertIsNotNone(picker.SAFE_NAME.match("2026-10-01-perk-abc123.jpg"))


if __name__ == "__main__":
    unittest.main()
