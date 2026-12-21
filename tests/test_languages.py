"""Keep the bilingual storyboard, links and published indexes in sync."""
import json
import re
import tempfile
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

from tools.guide import indexes
from workshop.desk import compose
from workshop.project import Project, ROOT, read


class LanguageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = Project()
        cls.en = read(ROOT/"desk"/"en.json")

    def test_translation_coverage(self):
        self.assertEqual(set(self.en["chapters"]), set(self.doc.chapters))
        self.assertEqual(set(self.en["shots"]), set(self.doc.ids))
        self.assertEqual(set(self.en["refs"]), set(self.doc.refs))
        for key, shot in self.en["shots"].items():
            self.assertEqual(set(shot), {"name", "era", "narration", "note", "locate"})
            for field, text in shot.items():
                self.assertEqual(bool(text.strip()), bool(self.doc.get(key).meta[field]), (key, field))
        for key, ref in self.en["refs"].items():
            self.assertEqual(set(ref), {"short", "title", "section"})
            self.assertTrue(all(v.strip() for v in ref.values()), key)
        self.assertTrue(all(name.strip() for name in self.en["chapters"].values()))

    def test_offline_data(self):
        with tempfile.TemporaryDirectory() as folder:
            page = compose(self.doc, Path(folder)/"index.html").read_text(encoding="utf-8")
        raw = page.split('id="data">', 1)[1].split('</script>', 1)[0]
        data = json.loads(raw)
        self.assertEqual(data["en"], self.en)
        self.assertIn('id="language"', page)
        self.assertEqual(data["refs"], self.doc.refs)
        for shot in data["shots"]:
            original = self.doc.get(shot["id"])
            self.assertEqual(shot["text"], original.text)
            self.assertEqual(shot["anchor"], original.anchor)
            self.assertEqual(shot["sources"], original.meta["sources"])

    def test_published_indexes(self):
        for english in (False, True):
            for name, text in indexes(self.doc, english).items():
                actual = (ROOT/"docs"/name).read_text(encoding="utf-8")
                self.assertTrue(actual == text, f"Regenerate {name} with python3 tools/guide.py")

    def test_paired_guides_and_links(self):
        for folder in (ROOT, ROOT/"docs"):
            for en in folder.glob("*.en.md"):
                zh = en.with_name(en.name.replace(".en.md", ".md"))
                for page, other in ((en, zh), (zh, en)):
                    text = page.read_text(encoding="utf-8")
                    self.assertIn(f"]({other.name})", text, page)
                    for link in re.findall(r"\]\(([^)\s]+)\)", text):
                        url = urlsplit(link.strip("<>"))
                        if url.scheme:
                            continue
                        target = page.parent/unquote(url.path) if url.path else page
                        self.assertTrue(target.exists(), (page, link))
                        if url.fragment:
                            dest = target.read_text(encoding="utf-8")
                            headings = re.findall(r"^#{1,6}\s+(.+)$", dest, re.M)
                            ids = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
                            ids.update(re.findall(r'<a id="([^"]+)">', dest))
                            self.assertIn(unquote(url.fragment), ids, (page, link))
