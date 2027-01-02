"""Build in a fresh output directory. Never publish the input tree."""
import base64, hashlib, io, json, re, shutil, sys, zipfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import resvg_py
from watermark import FORMATS, LOGO, read, mark, extract

OUT = Path(sys.argv[1]).resolve()
BRAND = "11c73c40fb60385eede7989ff684fabd544529df18198346fd5fe5d2c2175962"
ICON = "bafb994aa09f4b36cb331195b7869dde0d22cb21493b1a5e10199fad4941aa98"
COBUILD_ICON = "91c00bd0ff7129d860a98bc41ac5f0b5fe53f279a6cb3f2b41535d5e16a28e10"
ARCHIVE = "tiantan-atlas.zip"
logo = read(LOGO)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def process(path):
    data = path.read_bytes()
    source = digest(data)
    ext = path.suffix.lower()
    svg = ext == ".svg"
    if svg:
        data = resvg_py.svg_to_bytes(svg_string=data.decode(), zoom=2)
    image = read(io.BytesIO(data))
    key = hashlib.sha256(("Tiantan/" + str(path) + "\0" + source).encode()).digest()[:4]
    out = mark(image, "both", logo, key)
    buf = io.BytesIO()
    fmt = "PNG" if svg else FORMATS[ext]
    out.save(buf, fmt, quality=94, subsampling=0)
    result = buf.getvalue()
    if svg:
        w, h = out.size
        result = (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w/2}" height="{h/2}" viewBox="0 0 {w} {h}"><image width="{w}" height="{h}" xlink:href="data:image/png;base64,'
            + base64.b64encode(result).decode()
            + '"/></svg>'
        ).encode()
    target = OUT / path
    target.write_bytes(result)
    check = target.read_bytes()
    if svg:
        check = base64.b64decode(
            check.split(b"base64,")[1].split(b'"')[0], validate=True
        )
    if extract(read(io.BytesIO(check))) != key.hex():
        raise ValueError(f"Wrong identifier: {path}")
    print("Verified", path, key.hex(), flush=True)
    return dict(
        path=str(path),
        id=key.hex(),
        size=out.size,
        source=source,
        sha256=digest(result),
    )


def build():
    OUT.mkdir()
    images = []
    for p in sorted(Path(".").rglob("*")):
        if p.parts[0] in (".git", ".github"):
            continue
        if p.is_symlink():
            raise ValueError(p)
        if not p.is_file() or str(p) == ARCHIVE:
            continue
        (OUT / p).parent.mkdir(parents=True, exist_ok=True)
        ext = p.suffix.lower()
        if ext in FORMATS or ext == ".svg":
            if digest(p.read_bytes()) not in (BRAND, ICON, COBUILD_ICON):
                images.append(p)
                continue
        elif ext in (".html", ".js", ".css", ".md", ".json", ".txt"):
            for m in re.finditer(
                rb'data:image/[^,;"\s]+;base64,([A-Za-z0-9+/=]+)', p.read_bytes(), re.I
            ):
                if digest(base64.b64decode(m[1])) != BRAND:
                    raise ValueError(f"Move embedded image to a separate file: {p}")
        elif ext not in (".woff", ".mp4") and p.name not in (
            ".nojekyll",
            ".gitattributes",
        ):
            raise ValueError(f"Unreviewed file format: {p}")
        shutil.copyfile(p, OUT / p)
    with ProcessPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(process, sorted(images, key=lambda p: -p.stat().st_size)))
    if not rows or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Empty or duplicate identifiers")
    manifest = OUT / "daylight/manifest.json"
    obj = json.loads(manifest.read_text())
    for name, meta in obj["assets"].items():
        data = (manifest.parent / name).read_bytes()
        meta.update(bytes=len(data), sha256=digest(data))
    manifest.write_text(json.dumps(obj, indent=2))
    with zipfile.ZipFile(ARCHIVE) as old, zipfile.ZipFile(
        OUT / ARCHIVE, "w", zipfile.ZIP_DEFLATED
    ) as new:
        names = set(old.namelist()) | {
            str(p) for p in images if p.parts[0] in ("images", "thumbs", "motifs")
        }
        for name in sorted(names):
            if Path(name).is_absolute() or ".." in Path(name).parts or name == ARCHIVE:
                raise ValueError(name)
            new.write(OUT / name, name)
    with zipfile.ZipFile(OUT / ARCHIVE) as z:
        for name in z.namelist():
            if z.read(name) != (OUT / name).read_bytes():
                raise ValueError(name)
    (OUT / "rightos-images.json").write_text(json.dumps(rows, indent=2))
    print(len(rows), "verified images")


if __name__ == "__main__":
    build()
