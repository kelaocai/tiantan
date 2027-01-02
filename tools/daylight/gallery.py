"""Turn one or more four-pass Blender results into a bilingual offline viewer.

Example: python3 tools/daylight/gallery.py renders/finial/results/crown-* -o renders/view
Use only renders that you have permission to share. The viewer does not
bundle scene files, maps, fonts, photos, paths or the source PNGs.
"""
import argparse
import json
import math
from pathlib import Path
import shutil
import struct
import subprocess

if __package__:
    from .build import HERE, ROOT, digest, save
    from .profiles import STEPS
else:
    from build import HERE, ROOT, digest, save
    from profiles import STEPS

SOURCE = ROOT / "docs" / "daylight"
STATIC = ("index.html", "study.css", "study.js", "mark.svg", "locale.js", "contributors.css", "contributors-data.js", "contributors.js")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def png(path, expected):
    with path.open("rb") as f:
        header = f.read(26)
    if (
        header[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
        or header[24:] != b"\x10\x02"
        or list(struct.unpack(">II", header[16:24])) != expected
    ):
        raise ValueError(f"Expected a matching 16-bit RGB render: {path}")


def webp(src, dest, width, q):
    cmd = ["cwebp", "-quiet", "-sharp_yuv", "-metadata", "none", "-m", "5", "-q", str(q)]
    if width:
        cmd.extend(["-resize", str(width), "0"])
    subprocess.run(cmd + [str(src), "-o", str(dest)], check=True)
    return dict(bytes=dest.stat().st_size, sha256=digest(dest))


def record(key, report, entry, atlas, large):
    eye, aim, span, _, _, _, preset = report["camera"]
    data = {k: v for k, v in entry.items() if k != "ids"}
    return dict(
        **data,
        id=key,
        width=report["size"][0],
        height=report["size"][1],
        samples=report["samples"],
        ev=round(preset.get("ev", 0.1), 3),
        lens=round(36 * math.dist(eye, aim) / span, 2),
        large=large,
        refs=[[item, *atlas[item]["title"]] for item in entry["ids"]],
    )


def encode(report, folder, dst, width, originals, feature="B"):
    key = report["shot"]
    if set(report["passes"]) != set(STEPS):
        raise ValueError("Render all four passes with --compare first")
    if feature not in STEPS:
        raise ValueError("Unknown featured render: " + str(feature))
    wh = report["size"]
    limit = min(width, max(wh))
    target = round(wh[0] * limit / max(wh))
    assets = {}
    for mode in STEPS:
        label = f"{key}-{mode}"
        src = folder / (label + ".png")
        png(src, wh)
        fingerprint = digest(src)
        if report["passes"][mode]["sha256"] != fingerprint:
            raise ValueError(f"Receipt does not match {src.name}")
        path = "images/" + label + ".webp"
        assets[path] = webp(src, dst / path, target if target < wh[0] else None, 88)
        assets[path]["sourcePNG"] = fingerprint
        if mode == "B":
            thumb = "thumbs/" + key + ".webp"
            assets[thumb] = webp(src, dst / thumb, min(350, wh[0]), 82)
        if originals and mode in ("B", feature):
            large = "full/" + (key if mode == "B" else label) + ".webp"
            assets[large] = webp(src, dst / large, None, 92)
    return assets


def write_index(dst, plates, private=False, project=False):
    (dst / "plates.js").write_text(
        "window.TT_STUDY = "
        + json.dumps(
            {"private": private, "project": project, "plates": plates}, ensure_ascii=False, indent=2
        )
        + ";\n",
        encoding="utf-8",
    )


def make(inputs, dst, width=2048, originals=False):
    if not shutil.which("cwebp"):
        raise RuntimeError("Install the WebP tools (cwebp) to generate a viewer")
    if width < 320 or width > 8192:
        raise ValueError("Viewer size must be 320–8192 pixels")
    notes = read(HERE / "gallery.json")
    atlas = {i["id"]: i for i in read(ROOT / "docs/atlas/catalog.json")["items"]}
    shots = read(HERE / "shots.json")
    results = {}
    for folder in inputs:
        report = read(folder / "shot.json")
        key = report["shot"]
        if key in results:
            raise ValueError("Repeat camera: " + key)
        if key not in notes or report["camera"] != shots[key]["camera"]:
            raise ValueError(f"Expected a documented gallery shot: {', '.join(notes)}")
        if set(report["passes"]) != set(STEPS):
            raise ValueError("Choose a result with all four passes")
        results[key] = (folder, report)
    if not results:
        raise ValueError("Supply a result directory")
    dst.mkdir(parents=True, exist_ok=False)
    for sub in ("images", "thumbs") + (("full",) if originals else ()):
        (dst / sub).mkdir()
    for name in STATIC:
        shutil.copyfile(SOURCE / name, dst / name)
    plates = []
    assets = {}
    for key, entry in notes.items():
        if key in results:
            folder, report = results[key]
            plates.append(record(key, report, entry, atlas, originals))
            assets.update(encode(report, folder, dst, width, originals, entry.get("feature", "B")))
            print(key, report["size"], flush=True)
    write_index(dst, plates)
    save(dst / "manifest.json", dict(width=width, assets=assets))
    print("Open:", dst / "index.html")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "inputs",
        nargs="+",
        type=Path,
        help="Result folders containing shot.json and all four 16-bit PNGs",
    )
    p.add_argument("-o", "--output", type=Path, required=True)
    p.add_argument("--width", type=int, default=2048, help="Maximum long edge of each comparison plate")
    p.add_argument(
        "--full",
        action="store_true",
        help="Also export native-size WebP for combined and featured passes",
    )
    args = p.parse_args()
    make(args.inputs, args.output, args.width, args.full)
