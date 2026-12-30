import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

from tools.check_still import check


class StillDeliveryTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / "photo.png"

    def test_portrait_and_hash(self):
        Image.new("RGB", (2160, 3840)).save(self.file)
        result = check(self.file)
        self.assertEqual(result["width"], 2160)
        self.assertEqual(result["height"], 3840)
        self.assertEqual(result["sha256"], hashlib.sha256(self.file.read_bytes()).hexdigest())
        self.assertEqual(result["file"], "photo.png")

    def test_rejects_preview_and_narrow_strip(self):
        for size in ((1920, 1080), (4096, 1200), (3839, 2160)):
            with self.subTest(size=size):
                Image.new("RGB", size).save(self.file)
                with self.assertRaises(ValueError):
                    check(self.file)

    def test_rejects_renamed_jpeg(self):
        Image.new("RGB", (3840, 2160)).save(self.file, format="JPEG")
        with self.assertRaises(ValueError):
            check(self.file)

    def test_rejects_truncated_png(self):
        Image.new("RGB", (3840, 2160)).save(self.file)
        self.file.write_bytes(self.file.read_bytes()[:100])
        with self.assertRaises((SyntaxError, OSError, ValueError)):
            check(self.file)
