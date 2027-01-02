"""Verify the distributable viewer and the release inventory without contacting the Web."""
import hashlib
import json
from pathlib import Path
import re
import struct
import tempfile
import unittest
from urllib.parse import unquote, urlsplit

from tools.daylight import gallery
from tools.daylight.profiles import STEPS

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "docs/daylight"
TOOLS = ROOT / "tools/daylight"
COMPARISONS = ("marble", "rafter")


def dimensions(buf):
    """The release uses single-frame lossy WebP with all ancillary metadata removed."""
    if not (
        buf[:4] == b"RIFF"
        and struct.unpack_from("<I", buf, 4)[0] == len(buf) - 8
        and buf[8:16] == b"WEBPVP8 "
        and buf[23:26] == b"\x9d\x01\x2a"
    ):
        raise ValueError("Expected a VP8 still with no auxiliary chunks")
    length = struct.unpack_from("<I", buf, 16)[0]
    if len(buf) != 20 + length + length % 2:
        raise ValueError("Unexpected metadata or trailing data")
    return struct.unpack_from("<HH", buf, 26)


class ViewerTests(unittest.TestCase):
    def test_bilingual_evidence(self):
        notes = gallery.read(TOOLS / "gallery.json")
        self.assertEqual(set(notes), {"marble", "crown", "rafter", "mirror", "shaft", "angle", "chi"})
        ids = {item["id"] for item in gallery.read(ROOT / "docs/atlas/catalog.json")["items"]}
        for item in notes.values():
            self.assertTrue(item["ids"])
            self.assertLessEqual(set(item["ids"]), ids)
            self.assertEqual(set(item["notes"]), {"M", "L", "B"})
            for pair in [item[k] for k in ("limit", "lead", "short", "title")] + list(
                item["notes"].values()
            ):
                self.assertEqual(len(pair), 2)
                self.assertTrue(all(s.strip() for s in pair))

    def test_local_gallery_is_not_given_a_project_credit(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            gallery.write_index(root, [{"id": "crown"}])
            content = (root / "plates.js").read_text(encoding="utf-8")
            doc = json.loads(content.removeprefix("window.TT_STUDY = ").strip().removesuffix(";"))
            self.assertFalse(doc["project"])
            self.assertFalse(doc["private"])
            with self.assertRaisesRegex(ValueError, "four passes"):
                gallery.encode(dict(shot="crown", passes={"A": {}}), root, root, 640, False)


class DaylightGalleryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = gallery.read(SITE / "manifest.json")
        cls.notes = gallery.read(TOOLS / "gallery.json")
        cls.cameras = gallery.read(TOOLS / "shots.json")
        cls.atlas = {r["id"]: r for r in gallery.read(ROOT / "docs/atlas/catalog.json")["items"]}

    def test_published_plates_are_bilingual_and_public(self):
        data = (SITE / "plates.js").read_text(encoding="utf-8")
        self.assertTrue(data.startswith("window.TT_STUDY = ") and data.endswith(";\n"))
        control = json.loads(data[len("window.TT_STUDY = ") : -2])
        self.assertTrue(control["project"])
        self.assertFalse(control["private"])
        expected = []
        for key in COMPARISONS:
            row = self.notes[key]
            camera = self.cameras[key]["camera"]
            samples = 112 if camera[6].get("interior") else 96
            report = dict(camera=camera, samples=samples, size=camera[3])
            expected.append(gallery.record(key, report, row, self.atlas, True))
        self.assertEqual(control["plates"], expected)
        self.assertEqual([p["id"] for p in control["plates"]], list(COMPARISONS))
        self.assertEqual(expected[0]["id"], "marble")
        self.assertNotIn("wide", self.notes)
        for forbidden in ("file://", "/Users/", "/Volumes/", "originals", ".blend", ".png"):
            self.assertNotIn(forbidden, data)
        for filename in gallery.STATIC:
            self.assertTrue((SITE / filename).is_file())

    def test_all_webp_assets_have_recorded_dimensions_and_digest(self):
        assets = self.manifest["assets"]
        expected = set()
        for key in COMPARISONS:
            for mode in STEPS:
                expected.add(f"images/{key}-{mode}.webp")
            expected.update([f"full/{key}.webp", f"thumbs/{key}.webp"])
        expected.update({"full/rafter-M.webp", "images/angle-B.webp", "full/angle.webp"})
        self.assertEqual(set(assets), expected)
        self.assertEqual({p.relative_to(SITE).as_posix() for p in SITE.rglob("*.webp")}, expected)
        self.assertEqual(len(assets), 15)
        self.assertEqual(self.manifest["width"], 2048)
        renders = set()
        for name, entry in assets.items():
            path = SITE / name
            self.assertFalse(path.is_symlink())
            raw = path.read_bytes()
            self.assertEqual(len(raw), entry["bytes"], name)
            self.assertEqual(hashlib.sha256(raw).hexdigest(), entry["sha256"], name)
            width, height = dimensions(raw)
            shot = path.stem.split("-")[0]
            w, h = self.cameras[shot]["camera"][3]
            self.assertLessEqual(abs(height - width * h / w), 1, name)
            if path.parent.name == "images":
                self.assertEqual(max(width, height), self.manifest["width"])
                self.assertRegex(entry["sourcePNG"], r"^[a-f0-9]{64}$")
                renders.add(entry["sourcePNG"])
            elif path.parent.name == "full":
                self.assertEqual([width, height], [w, h])
            else:
                self.assertEqual(width, 350)
        self.assertEqual(len(renders), 9)
        self.assertEqual(assets["images/angle-B.webp"]["sourcePNG"], assets["full/angle.webp"]["sourcePNG"])

    def test_guide_links_and_rendering_previews(self):
        for suffix, lang in (("", "zh"), (".en", "en")):
            name = "README" + suffix + ".md"
            page = (SITE / name).read_text(encoding="utf-8")
            guide = "RENDERING" + suffix + ".md"
            self.assertIn(f"(docs/{guide})", (ROOT / name).read_text(encoding="utf-8"))
            previews = (ROOT / "docs" / guide).read_text(encoding="utf-8")
            for img in COMPARISONS:
                mode = self.notes[img].get("feature", "B")
                query = "" if mode == "B" else "&amp;mode=" + mode
                self.assertIn(f"daylight/images/{img}-{mode}.webp", previews)
                self.assertIn(f"daylight/?lang={lang}{query}#{img}", previews)
            self.assertIn("daylight/images/angle-B.webp", previews)
            self.assertIn("daylight/full/angle.webp?raw=true", previews)
            self.assertIn("full/angle.webp?raw=true", page)
            for shot in COMPARISONS:
                self.assertIn(f"daylight/?lang={lang}#{shot}", page)
                self.assertIn(f"full/{shot}.webp", page)
            for shot, base in (("rafter", "L"), ("marble", "M")):
                self.assertIn(f"daylight/?lang={lang}&base={base}#{shot}", page)
                for mode in (base, "B"):
                    self.assertIn(f"images/{shot}-{mode}.webp", self.manifest["assets"])
            for url in re.findall(r"\]\(([^)\s]+)\)", page):
                parsed = urlsplit(url)
                if parsed.scheme:
                    if parsed.hostname == "kelaocai.github.io" and parsed.path == "/tiantan/" and parsed.fragment:
                        pair = parsed.fragment.split("+")
                        self.assertLessEqual(len(pair), 2, url)
                        self.assertTrue(set(pair) <= set(self.atlas), url)
                    continue
                target = (SITE / unquote(parsed.path)).resolve()
                self.assertTrue(target.is_relative_to(ROOT) and target.exists(), url)
            for url in re.findall(r'<img src="([^"]+)"', previews):
                if url.startswith("daylight/"):
                    self.assertIn(url[len("daylight/") :], self.manifest["assets"])


if __name__ == "__main__":
    unittest.main()
