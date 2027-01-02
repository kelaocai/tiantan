"""Automatic recognition is based solely on accepted PR metadata."""
import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from tools.sync_contributors import DATA, FOUNDER_ID, roster, render, publish

ROOT = Path(__file__).resolve().parents[1]
OVERRIDES = json.loads((ROOT / "tools/contributor_overrides.json").read_text())


def pr(number, uid, login, *, state="2027-01-02T00:00:00Z", branch="main", kind="User", repo="kelaocai/tiantan"):
    return {"number": number, "merged_at": state, "base": {"ref": branch, "repo": {"full_name": repo}},
            "user": {"id": uid, "login": login, "type": kind}, "title": "</script><malicious>", "body": "never publish"}


def known():
    return [pr(4, FOUNDER_ID, "kelaocai"), pr(32, 27636308, "elevenwd"), pr(46, 74589615, "Raymond8196")]


class AutoCredits(unittest.TestCase):
    def test_only_merged_main_human_prs_count_and_order_is_stable(self):
        p = known() + [pr(53, 777, "new-contributor"), pr(54, 777, "new-contributor"),
                       pr(55, 888, "not-merged", state=None), pr(56, 999, "other-branch", branch="dev"),
                       pr(57, 1000, "helper[bot]", kind="Bot"), pr(58, 1001, "other-repo", repo="other/repo"),
                       pr(59, 1002, "<bad>")]
        rows = roster([p, [p[3]]], OVERRIDES)
        self.assertEqual([x['id'] for x in rows], [FOUNDER_ID, 27636308, 74589615, 777])
        self.assertEqual(rows[-1]['prs'], [53, 54])
        self.assertEqual(rows[2]['name'], 'Qin Lingguang')
        self.assertNotIn(b'malicious', render(rows))
        self.assertNotIn(b'never publish', render(rows))
        self.assertEqual(render(rows), render(roster([list(reversed(p))], OVERRIDES)))

    def test_renamed_login_keeps_same_contribution_identity(self):
        rows = roster([known() + [pr(70, 74589615, "renamed-author", state="2027-01-03T00:00:00Z")]], OVERRIDES)
        self.assertEqual(rows[2]['login'], 'renamed-author')
        self.assertEqual(rows[2]['prs'], [46, 70])

    def test_incomplete_api_response_is_rejected(self):
        with self.assertRaises(ValueError):
            roster([[known()[0]]], OVERRIDES)

    def test_publish_is_idempotent_and_preserves_other_site_and_zip_entries(self):
        old = render(roster([known()], OVERRIDES))
        new = render(roster([known() + [pr(73, 777, "new-contributor")]], OVERRIDES))
        with tempfile.TemporaryDirectory() as d:
            site = Path(d)
            (site / 'daylight').mkdir()
            (site / DATA).write_bytes(old)
            (site / 'daylight' / DATA).write_bytes(old)
            (site / 'index.html').write_text('unchanged')
            zip_path = site / 'tiantan-atlas.zip'
            with ZipFile(zip_path, 'w') as z:
                z.writestr(DATA, old)
                z.writestr('index.html', 'unchanged zipped')
            self.assertTrue(publish(site, new))
            self.assertEqual((site / DATA).read_bytes(), new)
            self.assertEqual((site / 'daylight' / DATA).read_bytes(), new)
            self.assertEqual((site / 'index.html').read_text(), 'unchanged')
            with ZipFile(zip_path) as z:
                self.assertEqual(z.read(DATA), new)
                self.assertEqual(z.read('index.html'), b'unchanged zipped')
            original = zip_path.read_bytes()
            self.assertFalse(publish(site, new))
            self.assertEqual(zip_path.read_bytes(), original)
            with self.assertRaises(ValueError):
                publish(site, old)
            self.assertEqual(zip_path.read_bytes(), original)
