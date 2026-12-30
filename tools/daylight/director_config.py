"""Validate camera exports before sending them to Blender."""
import math


def validated(data):
    if not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] != 1:
        raise ValueError("Unsupported shot version")
    for key in ("eye", "aim"):
        xyz = data.get(key)
        if not isinstance(xyz, list) or len(xyz) != 3 or any(
            not isinstance(v, (int, float)) or isinstance(v, bool) or abs(v) > 1200
            or not math.isfinite(v) for v in xyz
        ):
            raise ValueError(f"Invalid {key} coordinates")
    if math.dist(data["eye"], data["aim"]) < .1:
        raise ValueError("Camera and aim must differ")
    lens = data.get("lens_mm")
    size = data.get("size")
    samples = data.get("samples")
    if not isinstance(lens, (int, float)) or isinstance(lens, bool) or not 8 <= lens <= 400:
        raise ValueError("Focal length must be 8–400 mm")
    if not isinstance(size, list) or len(size) != 2 or any(
        not isinstance(n, int) or isinstance(n, bool) or not 64 <= n <= 16384 for n in size
    ):
        raise ValueError("Invalid render dimensions")
    if not isinstance(samples, int) or isinstance(samples, bool) or not 1 <= samples <= 4096:
        raise ValueError("Invalid sample count")
    return data
