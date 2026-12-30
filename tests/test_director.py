"""Pure-data checks for the locally exported director shot."""
import importlib.util
import math
from pathlib import Path
import unittest

MODULE = Path(__file__).resolve().parents[1] / 'tools/daylight/director_config.py'
spec = importlib.util.spec_from_file_location('director_config', MODULE)
config = importlib.util.module_from_spec(spec)
spec.loader.exec_module(config)


class DirectorConfigTest(unittest.TestCase):
    def setUp(self):
        self.shot = dict(version=1, eye=[0, -79, 5.5], aim=[0, 0, 15.5],
                         lens_mm=32, size=[3840, 2560], samples=96)

    def test_valid_shot(self):
        self.assertEqual(config.validated(self.shot), self.shot)

    def test_rejects_boolean_version(self):
        with self.assertRaises(ValueError):
            config.validated(dict(self.shot, version=True))

    def test_rejects_oversized_coordinate(self):
        with self.assertRaises(ValueError):
            config.validated(dict(self.shot, eye=[10**400, 0, 0]))

    def test_rejects_coincident_camera(self):
        self.shot['aim'] = self.shot['eye'][:]
        with self.assertRaises(ValueError):
            config.validated(self.shot)

    def test_rejects_nonfinite_coordinate(self):
        self.shot['eye'][2] = math.nan
        with self.assertRaises(ValueError):
            config.validated(self.shot)

    def test_rejects_invalid_size(self):
        self.shot['size'] = [3840, 0]
        with self.assertRaises(ValueError):
            config.validated(self.shot)

    def test_rejects_boolean_focal_length(self):
        self.shot['lens_mm'] = True
        with self.assertRaises(ValueError):
            config.validated(self.shot)

    def test_rejects_large_number_of_samples(self):
        self.shot['samples'] = 5000
        with self.assertRaises(ValueError):
            config.validated(self.shot)


if __name__ == '__main__':
    unittest.main()
