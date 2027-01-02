"""Verify the shared contributor cards stay included in both published viewers."""
import pathlib
import unittest
from tools import atlas
from tools.daylight import gallery

ROOT = pathlib.Path(__file__).resolve().parents[1]


class ContributorsTests(unittest.TestCase):
    def test_shared_credit_assets_are_equal_and_packaged(self):
        for name in ("contributors.js", "contributors.css", "contributors-data.js"):
            self.assertIn(name, atlas.STATIC)
            self.assertIn(name, gallery.STATIC)
            self.assertEqual((ROOT / "docs/atlas" / name).read_bytes(),
                             (ROOT / "docs/daylight" / name).read_bytes())
        for directory in ("atlas", "daylight"):
            page = (ROOT / "docs" / directory / "index.html").read_text()
            self.assertIn('id="contributors"', page)
            self.assertIn('href="contributors.css"', page)
            self.assertIn('src="contributors.js"', page)
            self.assertIn('src="contributors-data.js"', page)
            self.assertLess(page.index('src="contributors-data.js"'), page.index('src="contributors.js"'))
        page = (ROOT / "docs/atlas/index.html").read_text()
        self.assertIn("img-src 'self' https://avatars.githubusercontent.com;", page)
        self.assertIn("connect-src 'none';", page)

    def test_x_share_icon_is_decorative_and_survives_localization(self):
        script = (ROOT / 'docs/atlas/contributors.js').read_text()
        style = (ROOT / 'docs/atlas/contributors.css').read_text()
        self.assertIn('xIcon.setAttribute("aria-hidden","true")', script)
        self.assertIn('x.append(xIcon,xLabel)', script)
        self.assertIn('c.xLabel.textContent=tr("分享到 X","Share on X")', script)
        self.assertNotIn('c.x.textContent=', script)
        self.assertIn('.credit-action-x{display:inline-flex;align-items:center;', style)

    def test_rights_notice_has_private_contact_and_language_support(self):
        script = (ROOT / 'docs/atlas/contributors.js').read_text()
        self.assertIn('rights.id="copyright-notice"', script)
        self.assertIn('rightsLink.href="#copyright-notice"', script)
        self.assertIn('mailto:kelaocai@gmail.com', script)
        self.assertIn('权属和相关争议的初步证明', script)
        self.assertIn('preliminary evidence of ownership', script)
        self.assertIn('必要时先行停止展示', script)
        self.assertIn('project’s open-source licence does not cover them', script)

    def test_compact_sidebar_preserves_credit_deep_links_and_limits_preview(self):
        script = (ROOT / 'docs/atlas/contributors.js').read_text()
        style = (ROOT / 'docs/atlas/contributors.css').read_text()
        self.assertIn('const previewLimit=5', script)
        self.assertIn('c.card.hidden=!showAll && i>=previewLimit', script)
        self.assertIn('cards[index].setExpanded(true)', script)
        self.assertIn('window.addEventListener("hashchange",revealAnchor)', script)
        self.assertIn('pageFooter.before(rights)', script)
        self.assertIn('grid-template-columns:clamp(210px,19vw,255px) minmax(0,1fr)', style)
        self.assertIn('class="page credit-layout atlas-credit-layout"', (ROOT / 'docs/atlas/index.html').read_text())
        self.assertIn('class="credit-layout daylight-credit-layout"', (ROOT / 'docs/daylight/index.html').read_text())
