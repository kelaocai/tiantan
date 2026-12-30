"""Check a CoBuild still and print its transferable receipt without modifying the file."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image


def check(path):
    with Image.open(path) as image:
        if image.format != "PNG" or getattr(image, "is_animated", False):
            raise ValueError("Submit one still PNG")
        width, height = image.size
        if max(width, height) < 3840 or min(width, height) < 2160:
            raise ValueError("Minimum 3840 × 2160, either orientation")
        image.verify()
    with Image.open(path) as image:
        image.load()
        if image.mode not in ("RGB", "RGBA"):
            raise ValueError("Expected RGB or RGBA")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return dict(file=path.name, width=width, height=height, bytes=path.stat().st_size,
                sha256=digest.hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    try:
        print(json.dumps(check(parser.parse_args().image), ensure_ascii=False, indent=2))
    except (OSError, ValueError, SyntaxError) as error:
        parser.error(str(error))
