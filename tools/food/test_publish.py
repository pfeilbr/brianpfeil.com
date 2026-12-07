import importlib.util
import json
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("food_publish", Path(__file__).with_name("publish.py"))
pub = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pub)

MANIFEST = {
    "schema": 1, "key": "2026-11-15-everything-i-eat", "date": "2026-11-15", "title": "everything i eat",
    "subtitle": "sushi, chinese and more",
    "video": {"file": "video.mp4", "sha256": "x", "width": 1080, "height": 1920, "duration": 179.03},
    "sections": [
        {"key": "sushi", "items": [{"n": 1, "title": "Otoro Nigiri", "file": "stills/001-otoro-nigiri.jpg",
                                    "uuid": "SECRET-UUID", "taken": "2024-01-02T19:00:00", "sha256": "y"}]},
        {"key": "chinese", "items": [{"n": 2, "title": "Peking Duck", "file": "stills/002-peking-duck.jpg",
                                      "uuid": "U2", "taken": "2023-05-06T12:00:00", "sha256": "z"}]},
    ],
}
NAMES = {
    "video.mp4": {"src": "food/k/video-1.mp4", "poster": "food/k/video-1-poster.webp"},
    "stills/001-otoro-nigiri.jpg": {"g": ["food/k/a-360.webp", "food/k/a-720.webp"], "s": "food/k/a-1080.webp"},
    "stills/002-peking-duck.jpg": {"g": ["food/k/b-360.webp", "food/k/b-720.webp"], "s": "food/k/b-1080.webp"},
}


class TestCollection(unittest.TestCase):
    def test_only_what_the_page_shows(self):
        col = pub.collection(MANIFEST, NAMES)
        self.assertEqual(col["video"], {"src": "food/k/video-1.mp4", "poster": "food/k/video-1-poster.webp",
                                        "w": 1080, "h": 1920, "d": 179})
        self.assertEqual([s["key"] for s in col["sections"]], ["sushi", "chinese"])
        self.assertEqual(col["sections"][0]["items"][0]["t"], "Otoro Nigiri")
        text = json.dumps(col)
        for private in ("SECRET-UUID", "2024-01-02", "taken", "sha256"):
            self.assertNotIn(private, text)

    def test_photos_only_collection_has_no_video(self):
        m = {k: v for k, v in MANIFEST.items() if k != "video"}
        names = {k: v for k, v in NAMES.items() if k != "video.mp4"}
        col = pub.collection(m, names)
        self.assertNotIn("video", col)
        self.assertEqual(sum(len(s["items"]) for s in col["sections"]), 2)

    def test_merge_replaces_same_key_and_sorts_newest_first(self):
        old = {"collections": [{"key": "2026-11-15-everything-i-eat", "date": "2026-11-15", "sections": []},
                               {"key": "2026-12-01-dumplings", "date": "2026-12-01", "sections": [{"key": "chinese", "items": [1, 2]}]}]}
        data = pub.merge(old, pub.collection(MANIFEST, NAMES))
        self.assertEqual([c["key"] for c in data["collections"]], ["2026-12-01-dumplings", "2026-11-15-everything-i-eat"])
        self.assertEqual(data["photos"], 4)
        self.assertEqual(data["base_url"], pub.BASE_URL)

    def test_merge_drops_a_replaced_collection(self):
        old = {"collections": [{"key": "2026-12-06-since-nov-15", "date": "2026-12-06", "sections": []}]}
        data = pub.merge(old, pub.collection(MANIFEST, NAMES), ("2026-12-06-since-nov-15",))
        self.assertEqual([c["key"] for c in data["collections"]], ["2026-11-15-everything-i-eat"])

    def test_merge_from_nothing(self):
        data = pub.merge(None, pub.collection(MANIFEST, NAMES))
        self.assertEqual((len(data["collections"]), data["photos"]), (1, 2))


class TestCombine(unittest.TestCase):
    def test_one_collection_sections_merged_videos_kept(self):
        def it(n):
            return {"t": n, "g": [n + "-360", n + "-720"], "s": n}
        old = {"key": "a", "date": "2026-11-15", "title": "x", "subtitle": "", "video": {"src": "food/a/v.mp4"},
               "sections": [{"key": "sushi", "items": [it("s1")]}, {"key": "other", "items": [it("o1")]}]}
        new = {"key": "b", "date": "2026-12-06", "title": "y", "subtitle": "", "video": {"src": "food/b/v.mp4"},
               "sections": [{"key": "sushi", "items": [it("s2"), it("s1")]}, {"key": "chinese", "items": [it("c1")]}]}
        data = pub.combine({"collections": [new, old]}, "all", "everything i eat")
        (c,) = data["collections"]
        self.assertEqual((c["key"], c["date"], c["title"]), ("all", "2026-12-06", "everything i eat"))
        self.assertEqual([(s["key"], [i["t"] for i in s["items"]]) for s in c["sections"]],
                         [("sushi", ["s1", "s2"]), ("chinese", ["c1"]), ("other", ["o1"])])
        self.assertEqual([v["src"] for v in c["videos"]], ["food/a/v.mp4", "food/b/v.mp4"])
        self.assertEqual(data["photos"], 4)
        self.assertEqual(pub.combine(data, "all", "everything i eat"), data)  # idempotent


class TestRepoData(unittest.TestCase):
    def test_data_file_shape(self):
        if not pub.DATA.exists():
            self.skipTest("no data/food.json yet")
        data = json.loads(pub.DATA.read_text())
        self.assertTrue(data["base_url"].startswith("https://"))
        total = 0
        for c in data["collections"]:
            self.assertLessEqual({"key", "date", "title", "subtitle", "sections"}, set(c))
            self.assertLessEqual(set(c), {"key", "date", "title", "subtitle", "video", "videos", "sections"})
            for v in c.get("videos", []) + ([c["video"]] if "video" in c else []):
                self.assertTrue(v["src"].startswith("food/"))
                self.assertLessEqual({"src", "poster", "w", "h", "d"}, set(v))
            for s in c["sections"]:
                for it in s["items"]:
                    self.assertEqual(set(it), {"t", "g", "s"})
                    self.assertEqual(len(it["g"]), 2)
                    total += 1
        self.assertEqual(total, data["photos"])


if __name__ == "__main__":
    unittest.main()
