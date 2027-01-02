"""Build the bilingual field guide, verify public assets and package a static site.

Uses only the standard library. No network access, folder scans for new photos,
or extraction of unpublished material. The catalogue is the publication list.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

if __package__:
    from . import atlas_motifs, research
else:
    import atlas_motifs

    import research

ROOT = Path(__file__).resolve().parents[1]
ATLAS = ROOT / "docs" / "atlas"
WEB = "https://kelaocai.github.io/tiantan/"
REPO = "https://github.com/kelaocai/tiantan"
STATIC = ("atlas.css", "atlas.js", "contributors.css", "contributors-data.js", "contributors.js", "catalog.json", "index.html", "mark.svg", "locale.js", "QING-REBUILD.md", "QING-REBUILD.en.md")
GENERATED = ("records.js", "README.md", "README.en.md", "LICENSE.txt")
ID = re.compile(r"[A-Z]{1,2}[0-9]{2,4}")
PRIVATE = re.compile(r"(?:/(?:Users|Volumes|private|home)/|file:/{2}|access_token=|[?&](?:signature|token|key|auth)=|\.local/)", re.I)


def check(condition, context):
    if not condition:
        raise ValueError(context)


def public_link(url):
    u = urlsplit(url)
    return u.scheme == "https" and u.hostname and u.username is None and not PRIVATE.search(url)


def paired(values):
    return isinstance(values, list) and len(values) == 2 and all(isinstance(s, str) and s.strip() for s in values)


def validate(data, root=ATLAS):
    """Fail closed on unlisted thumbnails, incomplete credits and stale checksums."""
    check(data["version"] == 1, "Unknown catalogue format")
    topics = {t["id"] for t in data["topics"]}
    check(len(topics) == len(data["topics"]), "Duplicate topic")
    for topic in data["topics"]:
        check(paired(topic["label"]), topic)
    rows = data["items"]
    ids = {r["id"] for r in rows}
    check(len(ids) == len(rows), "Duplicate ID")
    images = {r["id"]: r["image"] for r in rows if "image" in r}
    check(images and topics and len(images) <= len(rows), "Empty atlas")
    for r in rows:
        k = r["id"]
        check(ID.fullmatch(k) and r["group"] in topics, k)
        check(paired(r["title"]) and paired(r["note"]), k)
        check(len(r["size"]) == 2 and min(r["size"]) > 0, k)
        check(public_link(r["source"]), k)
        check(set(r["related"]) <= ids - {k}, k)
        check(set(r) <= {"id", "group", "title", "note", "size", "date", "related",
                         "source", "document", "limited", "image"}, k)
        if "document" in r:
            check(public_link(r["document"]) and urlsplit(r["document"]).path.endswith(".pdf"), k)
        if k not in images:
            continue
        im = images[k]
        check(set(im) == {"imagesHash", "thumbsHash", "author", "work", "license",
                          "licenseUrl", "origin", "viewSize"}, k)
        check(im["origin"] in images and im["author"].strip() and im["work"].strip(), k)
        check(0 < min(im["viewSize"]) <= max(im["viewSize"]) <= 2160, k)
        check(public_link(im["licenseUrl"]), k)
        for attr in ["license", "licenseUrl", "work", "author"]:
            check(images[im["origin"]][attr] == im[attr], k + " inconsistent credit")
        if im["license"] == "PD":
            check(im["licenseUrl"].split("#")[0] == r["source"], k)
        elif im["license"] == "CC0 1.0":
            check(im["licenseUrl"] == "https://creativecommons.org/publicdomain/zero/1.0/", k)
        else:
            tag = re.fullmatch(r"CC (BY(?:-SA)?) (2\.0|2\.5|3\.0|4\.0)", im["license"])
            check(tag and im["licenseUrl"] ==
                  f"https://creativecommons.org/licenses/{tag[1].lower()}/{tag[2]}/", k)
    for folder in ("images", "thumbs"):
        path = root / folder
        check(not path.is_symlink(), folder)
        check({p.name for p in path.iterdir() if p.name != ".DS_Store"} ==
              {key + ".webp" for key in images}, "Unlisted or missing file in " + folder)
        for key, im in images.items():
            pic = path / (key + ".webp")
            check(not pic.is_symlink(), pic)
            buf = pic.read_bytes()
            check(buf[:4] == b"RIFF" and buf[8:12] == b"WEBP", pic)
            check(all(tag not in buf for tag in (b"EXIF", b"XMP ")), pic)
            check(hashlib.sha256(buf).hexdigest() == im[folder + "Hash"], pic)
    check(not PRIVATE.search(json.dumps(data, ensure_ascii=False)), "Non-public reference")
    return images


def md(data, language):
    def txt(zh, en):
        return en if language else zh

    def link(s):
        return s.replace("(", "%28").replace(")", "%29").replace(" ", "%20")

    items = data["items"]
    total = len(items)
    pictures = sum("image" in r for r in items)
    pages = len({r["source"] for r in items})
    url = WEB + txt("?lang=zh", "?lang=en")
    lines = [
        "# " + txt("祈年殿图像考据", "An atlas of the Hall of Prayer for Good Harvests"),
        txt("**简体中文** · [English](README.en.md)", "[简体中文](README.md) · **English**"),
        txt(f"**[打开交互图册]({url})** · [下载离线版]({WEB}tiantan-atlas.zip) · [数据与校验值](catalog.json)",
            f"**[Open the interactive atlas]({url})** · [Download the offline ZIP]({WEB}tiantan-atlas.zip) · [Data and checksums](catalog.json)"),
        txt(f"**[祈年殿纹样考据]({WEB}motifs/?lang=zh)** · [阅读逐条判读和出处](motifs/README.md)",
            f"**[Explore the motifs]({WEB}motifs/?lang=en)** · [Read the notes and sources](motifs/README.en.md)"),
        txt("**[光绪祈年殿重建 · 图档考据补编](QING-REBUILD.md)**（殿外三级、工程册、会典图和派验谕旨）",
            "**[Guangxu reconstruction · archival research supplement](QING-REBUILD.en.md)** (steps, works register, ritual diagrams and inspection order)"),
        txt(f"从 [1900 年和 2024 年的正面照]({url}#A02+E119)看起，或放大[龙凤出水]({url}#F127+F124)和[柱身金纹]({url}#I006+I008)。"
            f"这里有 {total} 条考据，来自 {pages} 个页面。{pictures} 张附图可直接打开，其余条目请到来源页看图。"
            "同底片、局部与连拍分开编号，编号数量不能当作独立证据数。",
            f"Start with [the hall in 1900 and 2024]({url}#A02+E119), [carved spouts]({url}#F127+F124) or [gilded pillars]({url}#I006+I008). "
            f"The {total} notes cite {pages} source pages. View {pictures} plates here and follow the other links to their publishers. "
            "Different crops, prints and frames in a sequence may share a source."),
        txt("解压后双击 `index.html` 即可离线看图。可按部位、编号或关键词筛选，点两张图的「对照」并排查看。点击可放大，拖动可检查局部。",
            "Unzip the download and open `index.html` offline. Filter by subject, ID or keyword. Pick Compare on two plates, click to zoom and drag to pan."),
        " · ".join(f"[{t['label'][language]}](#group-{t['id']})" for t in data["topics"]),
        "## " + txt("图版使用与共建", "Rights and contributions"),
        txt(f"网页、构建脚本和原创考据文字适用[项目许可协议]({REPO}/blob/main/LICENSE)。"
            "每幅第三方图像以条目列出的原许可或来源页权利标记为准。图版由原图按比例缩小或转码为 WebP，另有 A01 裁自 E125。"
            "封面并排图随视窗取景，点开查看完整画面。相同方式共享的图版沿用其原许可。原始图像和文章的其他内容请回来源页核对。",
            f"The [project license]({REPO}/blob/main/LICENSE) covers site code and original commentary. "
            "Third-party pictures retain the individual terms or rights marks below. The previews were resized or encoded as WebP. A01 was cropped from E125. "
            "The cover pair fits the viewport. Open it to see both complete frames. ShareAlike previews remain under the same individual licences. Consult each source for originals and other material."),
        txt("尺寸为本次查阅文件的像素，期刊截图与局部图按所查范围记。照片用于辨认形态，不能直接给出测绘尺寸。"
            "如需纠错，请提供图号、画面位置和原始出处。添加资料先在 `catalog.json` 录入中英文。无明确再发布许可只录出处。"
            "加入图片时须同时核对原作者、原题、许可、原件关系和两份 WebP 的 SHA-256。"
            "在项目根运行 `python3 tools/atlas.py` 更新本页与离线数据，再运行 `python3 tools/atlas.py --check`。",
            "Dimensions refer to the consulted file, including crops or page previews. Photographs alone cannot establish measured dimensions. "
            "For corrections, cite the ID, visible detail and source. Edit both languages in `catalog.json`. Use link-only records unless redistribution is clear. "
            "For pictures, verify the author, work title, licence, source relationship and SHA-256 of both WebP sizes. "
            "From the project root run `python3 tools/atlas.py`, then `python3 tools/atlas.py --check`."),
    ]
    for t in data["topics"]:
        group = t["id"]
        lines += [f'<a id="group-{group}"></a>', "## " + t["label"][language]]
        if group == "zumbrun":
            lines.append(txt(
                "画册先带人走进天坛，再让人看见祭典怎样使用这些建筑。Z04–Z10 从祈年殿正面转到殿内，抬头看藻井，再退到园中看三重檐。"
                "Z11–Z21 依次拍皇穹宇、圜丘和斋宫。到了 Z22–Z29，画面里出现祭服、祭案、乐队和离坛队伍。"
                "最后一幅 Z30 又回到空坛。把它和 Z25、Z28 放在一起看，就能把队伍走过的石阶放回整座圜丘里。",
                "The album moves from architecture to ritual. Z04–Z10 take us inside the Hall of Prayer, up to its ceiling and back outside to its three roofs. "
                "Z11–Z21 follow the Imperial Vault, Circular Mound and Hall of Abstinence. Z22–Z29 show ceremonial dress, offerings, musicians and departing processions. "
                "The final view, Z30, returns to the empty mound. Compare it with Z25 and Z28 to place the processions within the terraces."))
            lines.append(txt(
                "Z01–Z32 按 PDF 页序排列，Z04–Z30 为 27 幅照片。约 1914 年为画册估年。Z03 将祭典印作 1913 年，"
                "[书格](https://www.shuge.org/view/temple_of_heaven/)考订为 1914 年。"
                "[加州大学藏本目录](https://catalog.hathitrust.org/Record/101745333) · [对照祈年殿天花](" + url + "#Z06+I007)",
                "Z01–Z32 follow the PDF, with 27 photographs on Z04–Z30. The date c. 1914 refers to the album. "
                "Z03 prints 1913 for the ceremony. [Shuge](https://www.shuge.org/view/temple_of_heaven/) dates it to 1914. "
                "[University of California copy](https://catalog.hathitrust.org/Record/101745333) · [Compare ceilings](" + url + "#Z06+I007)"))
        group_items = [r for r in items if r["group"] == group]
        for r in sorted(group_items, key=lambda a: "image" not in a):
            k = r["id"]
            title = r["title"][language]
            note = r["note"][language]
            src = link(r["source"])
            size = " × ".join(map(str, r["size"]))
            meta = [f"[{k} · {title}]({url}#{k})", size + " px",
                    f"[{txt('查出处','Source')}]({src})"]
            if "document" in r:
                meta.append(f"[PDF]({link(r['document'])})")
            if r.get("limited"):
                meta.append(txt("原站可能限制访问", "Access may vary"))
            if "image" in r:
                im = r["image"]
                lic = im["license"] if im["license"] != "PD" else txt("来源标为公有领域", "Marked public domain")
                origin = im["origin"]
                change = txt("缩览 / WebP", "WebP preview") if origin == k else txt("局部裁自 ", "Crop of ") + origin
                lines += [f"### {k}　{title}",
                          f"[![{k} · {title}](thumbs/{k}.webp)](images/{k}.webp)",
                          note, " · ".join(meta),
                          f"{im['author']} · [{im['work']}]({src}) · [{lic}]({im['licenseUrl']}) · {change}"]
            else:
                lines += ["**" + " · ".join(meta) + "**\n\n" + note]
    return "\n\n".join(lines) + "\n"


def build(check_only=False):
    data = json.loads((ATLAS / "catalog.json").read_text(encoding="utf-8"))
    images = validate(data)
    generated = {
        "records.js": "window.QINIAN_ATLAS = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n",
        "README.md": md(data, 0),
        "README.en.md": md(data, 1),
        "LICENSE.txt": (
            "Tiantan / 祈年殿图像考据\n"
            "© 2026 kelaocai and the Tiantan contributors\n"
            + REPO + "\n\n"
            "见 motifs/README.md 和 motifs/README.en.md。 / See the motif guide for credits.\n\n"
            "图版各有许可及署名，见 README.md 与 catalog.json。\n"
            "See README.en.md and catalog.json for image credits, changes and individual terms.\n\n"
            "网页程序、原创文字、画稿及建模示例 / Reader software, original notes, drawings and render studies\n\n"
            + (ROOT / "LICENSE").read_text(encoding="utf-8")
        ),
    }
    for name, text in generated.items():
        path = ATLAS / name
        check(not path.is_symlink(), name)
        if check_only:
            check(path.read_text(encoding="utf-8") == text, "Regenerate " + name)
        else:
            path.write_text(text, encoding="utf-8")
    public = list(STATIC + GENERATED)
    public += [f"{folder}/{key}.webp" for key in sorted(images) for folder in ("images", "thumbs")]
    public += atlas_motifs.build(data, ATLAS / "motifs", check_only, PRIVATE)
    public += research.build(data, check_only, PRIVATE)
    print(len(data["items"]), "records,", len(images), "verified previews")
    return public


def package(files, destination):
    """Publish only the atlas. Leave Git metadata, templates and all unrelated files out."""
    root = destination.resolve()
    check(root != ATLAS.resolve() and not root.is_relative_to(ATLAS.resolve()), root)
    root.mkdir(parents=True, exist_ok=True)
    check(not any(p.name != ".git" for p in root.iterdir()), "Choose an empty destination")
    with ZipFile(root / "tiantan-atlas.zip", "w") as archive:
        for name in files:
            src = ATLAS / name
            check(not src.is_symlink(), name)
            payload = src.read_bytes()
            dest = root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(payload)
            info = ZipInfo(name)
            info.external_attr = 0o100644 << 16
            archive.writestr(info, payload, compress_type=ZIP_DEFLATED)
    (root / ".nojekyll").touch()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="Verify without changing the project")
    ap.add_argument("--site", type=Path, help="Copy the static site and offline ZIP to a new empty directory")
    args = ap.parse_args()
    files = build(args.check)
    if args.site:
        package(files, args.site)
