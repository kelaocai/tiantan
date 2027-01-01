"""Offline regression checks for the ornament guide and its attribution boundaries."""
import copy
import json
import re
import unittest

from tools import atlas, atlas_motifs


class MotifTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = atlas.ATLAS / "motifs"
        cls.data = json.loads((cls.folder / "notes.json").read_text(encoding="utf-8"))
        cls.atlas = json.loads((atlas.ATLAS / "catalog.json").read_text(encoding="utf-8"))
        cls.rows = {s["id"]: s for s in cls.data["items"]}

    def verify(self, obj):
        return atlas_motifs.validate(obj, self.atlas, self.folder, atlas.PRIVATE)

    def test_publication_list_and_local_reader(self):
        files = set(atlas_motifs.build(self.atlas, self.folder, True, atlas.PRIVATE))
        expected = {"motifs/" + x for x in atlas_motifs.PUBLIC + atlas_motifs.GENERATED}
        expected |= {"motifs/drawings/" + k + ".svg" for k in self.data["drawings"]}
        expected |= {"motifs/studies/" + k + ".webp" for k in self.data["studies"]}
        self.assertEqual(files, expected)
        self.assertEqual(len(self.rows), 87)
        self.assertEqual(len(self.data["papers"]), 30)
        self.assertEqual(len(self.data["drawings"]), 14)
        self.assertEqual(len(self.data["studies"]), 30)
        self.assertTrue(all("A03" not in row["sources"] for row in self.rows.values()))
        html = (self.folder / "index.html").read_text(encoding="utf-8")
        self.assertNotRegex(html, r'<(?:img|script)\s[^>]*src="https?:')
        self.assertIn("connect-src 'none'", html)
        self.assertIn('src="../records.js"', html)
        self.assertIn('src="notes.js"', html)
        self.assertIn("motifs/index.html", (atlas.ATLAS / "index.html").read_text(encoding="utf-8"))
        for lang, name in enumerate(("README.md", "README.en.md")):
            text = (self.folder / name).read_text(encoding="utf-8")
            self.assertIn("tiantan/motifs/", (atlas.ROOT / name).read_text(encoding="utf-8"))
            for k, row in self.rows.items():
                self.assertIn(row["title"][lang], text)
                self.assertIn(f"#{k})", text)
            for anchor in re.findall(r"\]\(#(.*?)\)", text):
                self.assertIn(f'id="{anchor}"', text)
            for ref in re.findall(r"\]\(([^#][^)]*)\)", text):
                if not ref.startswith("https://"):
                    self.assertTrue((self.folder / ref).is_file(), ref)

    def test_same_bay_and_other_buildings(self):
        central = self.rows["B.05"]
        self.assertEqual(central["plate"], "E169")
        self.assertEqual(central["role"], "primary")
        self.assertEqual(central["drawings"], ["d05", "d01", "d06"])
        self.assertIn("C77", central["sources"])
        self.assertIn("L01", central["refs"])
        self.assertEqual(self.rows["B.12"]["plate"], "E125")
        for key, zh, en in [("X.01", "皇穹宇", "Imperial Vault"),
                            ("X.02", "御花园", "Imperial Garden")]:
            row = self.rows[key]
            self.assertEqual(row["sources"][0], "T07")
            self.assertEqual(row["role"], "context")
            self.assertEqual(row["status"], "X")
            self.assertIn("W06", row["refs"])
            self.assertIn(zh, row["title"][0])
            self.assertIn(en, row["title"][1])
        self.assertIn("W01", self.rows["P.02"]["refs"])
        self.assertIn("120", self.rows["Z.03"]["title"][1])
        self.assertEqual(self.rows["Z.10"]["status"], "C")
        self.assertEqual(self.rows["Z.11"]["status"], "C")

    def test_rejected_records(self):
        for key, value in [
            ("plate", "C12"), ("plate", "A03"), ("role", "primary"),
            ("crop", [0, 0, 10**6, 209]), ("crop", [10, -12, 5, 12]),
            ("crop", [1, True, 10, 12]), ("refs", ["N00"]), ("sources", []),
            ("observation", ["中文", ""]), ("studies", ["../outside"]),
            ("drawings", ["d00"]), ("file", "file:///tmp/example.jpg"),
        ]:
            with self.subTest(key=key, value=value):
                faulty = copy.deepcopy(self.data)
                faulty["items"][0][key] = value
                with self.assertRaises(ValueError):
                    self.verify(faulty)
        for url in ["javascript:void(0)", "https://example.org/p?token=1",
                    "https://name@example.org/p", "file:///tmp/source.pdf"]:
            faulty = copy.deepcopy(self.data)
            faulty["papers"]["W01"]["url"] = url
            with self.assertRaises(ValueError):
                self.verify(faulty)

    def test_only_internal_vector_references(self):
        for raw in ['<script/>', '<path onclick="x"/>', '<image href="https://example.org"/>',
                    '<path fill="url(#path)"/>', '<use xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="#missing"/>']:
            with self.assertRaises(ValueError):
                atlas_motifs.validate_svg(
                    ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1">' + raw + '</svg>').encode()
                )
        faulty = copy.deepcopy(self.data)
        faulty["studies"]["paint"]["hash"] = "0" * 64
        with self.assertRaises(ValueError):
            self.verify(faulty)
