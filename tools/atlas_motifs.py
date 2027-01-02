"""Validate the bilingual catalogue of motifs and build a static, offline reader."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

HOME = "https://kelaocai.github.io/tiantan/"
WEB = HOME + "motifs/"
PUBLIC = ("index.html", "motifs.css", "motifs.js", "notes.json")
GENERATED = ("notes.js", "README.md", "README.en.md")
STATUS = {
    "A": ("题材有据", "Documented"),
    "B": ("形制据照", "Photographic reading"),
    "C": ("局部待考", "Provisional"),
    "X": ("排除", "Excluded"),
}
ROLES = {
    "primary": ("主图局部", "Source detail"),
    "alternate": ("同部位另照", "Alternate view"),
    "context": ("位置或对照", "Context only"),
}


def check(ok, message):
    if not ok:
        raise ValueError(message)


def pair(values, name):
    check(isinstance(values, list) and len(values) == 2, name)
    check(all(isinstance(t, str) and t.strip() for t in values), name)


def checked_list(values, keys, field, required=False):
    check(isinstance(values, list) and (values or not required), field)
    check(len(values) == len(set(values)) and set(values).issubset(keys), field)


def validate_svg(buf):
    """Only literal drawing operations and references to shapes in this file."""
    # Accept only the exact self-contained raster wrapper emitted by the publisher.
    import base64
    wrapped = re.fullmatch(rb'<svg xmlns="http://www[.]w3[.]org/2000/svg" xmlns:xlink="http://www[.]w3[.]org/1999/xlink" width="[0-9.]+" height="[0-9.]+" viewBox="0 0 [0-9]+ [0-9]+"><image width="[0-9]+" height="[0-9]+" xlink:href="data:image/png;base64,([A-Za-z0-9+/=]+)"/></svg>', buf)
    if wrapped:
        check(base64.b64decode(wrapped[1], validate=True).startswith(bytes.fromhex("89504e470d0a1a0a")), "Expected embedded PNG")
        return
    check(b"<!" not in buf and b"<?" not in buf, "Unsupported SVG declaration")
    doc = ET.fromstring(buf)
    tags = {"svg", "g", "circle", "rect", "path", "use", "defs"}
    attrs = {"height", "width", "x", "y", "viewBox", "cx", "cy", "r", "fill", "stroke",
             "stroke-width", "stroke-linecap", "stroke-linejoin", "transform", "d", "id"}
    ids = {el.get("id") for el in doc.iter() if el.get("id")}
    ns = "{http://www.w3.org/2000/svg}"
    check(doc.tag == ns + "svg" and "viewBox" in doc.attrib, "SVG viewport")
    for el in doc.iter():
        check(el.tag.startswith(ns) and el.tag[len(ns):] in tags, el.tag)
        check(not (el.text or "").strip() and not (el.tail or "").strip(), "Unexpected SVG content")
        for k, val in el.attrib.items():
            if k == "{http://www.w3.org/1999/xlink}href":
                check(el.tag == ns + "use" and val.startswith("#") and val[1:] in ids, val)
            else:
                check(k in attrs and not re.search(r"url|:|[/\\]", val, re.I), k)
                if k in ("fill", "stroke"):
                    check(re.fullmatch(r"none|#[a-f0-9]{3,8}", val, re.I), val)


def validate(data, atlas, directory: Path, private):
    """Require approved atlas references, valid source coordinates and named illustrations."""
    check(set(data) == {"version", "items", "papers", "groups", "drawings", "studies"}, "Motif schema")
    check(data["version"] == 1 and data["items"], "Motif edition")
    check(not private.search(json.dumps(data, ensure_ascii=False)), "Non-public field")
    sources = {x["id"]: x for x in atlas["items"]}
    papers, drawings, studies = data["papers"], data["drawings"], data["studies"]
    for k, v in data["groups"].items():
        check(re.fullmatch("[A-Z]", k), k)
        pair(v, k)
    for k, v in papers.items():
        check(re.fullmatch("[A-Z]{1,4}[0-9]{2}", k), k)
        fields = {"kind", "title", "book", "applies", "limit"}
        check(set(v) == fields | {"url"}, k)
        check(not re.search(r"[\s\\]", v["url"]), k)
        u = urlsplit(v["url"])
        check(u.scheme == "https" and u.hostname and u.username is None, k)
        for field in fields:
            pair(v[field], k)
    files = []
    for group, records, ext in [("drawings", drawings, "svg"), ("studies", studies, "webp")]:
        folder = directory / group
        check(records and not folder.is_symlink() and folder.is_dir(), group)
        names = {f"{k}.{ext}" for k in records}
        check({p.name for p in folder.iterdir() if p.name != ".DS_Store"} == names, group)
        for k, row in records.items():
            check(re.fullmatch("[a-zA-Z][a-zA-Z0-9]*", k), k)
            pair(row["title"], k)
            item = folder / f"{k}.{ext}"
            check(item.is_file() and not item.is_symlink(), k)
            payload = item.read_bytes()
            check(hashlib.sha256(payload).hexdigest() == row["hash"], k)
            if ext == "svg":
                check(set(row) == {"title", "hash"}, k)
                validate_svg(payload)
            else:
                check(set(row) == {"title", "hash", "size", "stage"}, k)
                check(row["stage"] in {"render", "study"}, k)
                check(payload[:4] == b"RIFF" and payload[8:16] == b"WEBPVP8 ", k)
                check(int.from_bytes(payload[4:8], "little") + 8 == len(payload), k)
                check(len(payload) == 20 + int.from_bytes(payload[16:20], "little") +
                      (int.from_bytes(payload[16:20], "little") % 2), k)
                check(payload[23:26] == b"\x9d\x01\x2a", k)
                check([int.from_bytes(payload[i:i+2], "little") & 16383 for i in (26, 28)] == row["size"], k)
                check(min(row["size"]) > 0 and max(row["size"]) <= 1800, k)
            files.append(f"{group}/{item.name}")
    ids = set()
    used = {"refs": set(), "studies": set(), "drawings": set()}
    fields = {"id", "status", "observation", "title", "decision", "sources", "refs",
              "drawings", "studies", "plate", "crop", "role"}
    for item in data["items"]:
        k = item["id"]
        check(re.fullmatch(r"[A-Z]\.[0-9]{2}", k) and k[0] in data["groups"] and k not in ids, k)
        ids.add(k)
        check(fields <= set(item) <= fields | {"compare"}, k)
        check(item["status"] in STATUS and (k.startswith("X.") == (item["status"] == "X")), k)
        for field in ("title", "observation", "decision"):
            pair(item[field], k)
        for field, table in [("refs", papers), ("studies", studies), ("drawings", drawings)]:
            checked_list(item[field], table, k + " " + field, field == "refs")
            used[field].update(item[field])
        checked_list(item["sources"], sources, k + " sources", True)
        check(item["role"] in ROLES, k)
        check(item["studies"] or item["drawings"] or item.get("compare"), k)
        for field in ("plate", "compare"):
            if field not in item:
                continue
            source = item[field]
            check(source in item["sources"] and "image" in sources[source], k)
            check(sources[source]["group"] != "check" or item["status"] == "X", k)
        check(item.get("compare") != item["plate"], k)
        check(item["role"] != "primary" or item["sources"][0] == item["plate"], k)
        if item["status"] == "X":
            check(sources[item["sources"][0]]["group"] == "check", k)
            check(not item["studies"] and not item["drawings"], k)
        width, height = sources[item["plate"]]["size"]
        check(len(item["crop"]) == 4 and all(type(n) is int for n in item["crop"]), k)
        x, y, w, h = item["crop"]
        check(0 <= x < x+w <= width and 0 <= y < y+h <= height, k + " crop")
    check(used["refs"] == set(papers), "Unreferenced bibliography")
    check(used["studies"] == set(studies), "Unreferenced study")
    check(used["drawings"] == set(drawings), "Unreferenced drawing")
    return files


def markdown(data, atlas, lang):
    def say(z, e):
        return (z, e)[lang]

    def title(v):
        return v["title"][lang]

    def url(value):
        return value.replace("(", "%28").replace(")", "%29")

    sources = {v["id"]: v for v in atlas["items"]}
    page = WEB + say("?lang=zh", "?lang=en")
    base = "../README" + say("", ".en") + ".md"
    rows = data["items"]
    lines = [
        "# " + say("祈年殿纹样考据", "Reading the ornament of the Hall of Prayer"),
        say("**简体中文** · [English](README.en.md)", "[简体中文](README.md) · **English**"),
        say(f"**[打开纹样考据页]({page})** · [图像考据]({base}) · [下载两册离线版]({HOME}tiantan-atlas.zip) · [数据](notes.json)",
            f"**[Open the reader]({page})** · [Visual atlas]({base}) · [Download both guides]({HOME}tiantan-atlas.zip) · [Data](notes.json)"),
        say("祈年殿的龙和凤，谁在上面？先看一层正中开间。再往旁边看一间，上下次序换了。",
            "Which comes first, dragons or phoenixes? Look above the central doorway, then move one bay to the side. The order reverses."),
        f"[![{title(data['studies']['paint'])}](studies/paint.webp)]({page}#B.05)",
        say("以上为本项目三维研究图。点图可对照实拍，再切换到展开画稿。每条标出可辨认的部分与推绘边界。部分来源只提供链接，图旁会注明何时改用同部位另照或位置参考。",
            "The image above is a 3D study. Open it to compare a photograph with the working drawings. Each entry separates observations from interpretation. Where a source is link-only, substitute views and context images are labelled."),
        " · ".join(f"[{name[lang]}](#section-{k})" for k, name in data["groups"].items()) +
        say(" · [资料](#references) · [使用与共建](#reuse)",
            " · [Sources](#references) · [Reuse and contributions](#reuse)"),
    ]
    for group, names in data["groups"].items():
        lines.append(f'<a id="section-{group}"></a>\n\n## {names[lang]}')
        for r in rows:
            if r["id"][0] != group:
                continue
            k = r["id"]
            lines += [f"### [{k}　{title(r)}]({page}#{k}) · {STATUS[r['status']][lang]}",
                      r["observation"][lang], r["decision"][lang]]
            tags = [ROLES[r["role"]][lang] + " " + r["plate"]]
            tags += [f"[{i}]({HOME}?lang={say('zh', 'en')}#{i})" for i in r["sources"]]
            tags += [f"[{i}](#ref-{i})" for i in r["refs"]]
            tags += [f"[{title(data['studies'][i])}](studies/{i}.webp)" for i in r["studies"]]
            tags += [f"[SVG · {title(data['drawings'][i])}](drawings/{i}.svg)" for i in r["drawings"]]
            lines.append(" · ".join(tags))
    lines.append('<a id="references"></a>\n\n## ' + say("文献、图录和记录", "Publications, drawings and accounts"))
    for k, t in data["papers"].items():
        lines += [f'<a id="ref-{k}"></a>\n\n### {k} · [{title(t)}]({url(t["url"])})',
                  t["kind"][lang] + " · " + t["book"][lang], t["applies"][lang], t["limit"][lang]]
    lines += ['<a id="reuse"></a>\n\n## ' + say("使用与共建", "Reuse and contributions"),
              say("© 2026 kelaocai 与《天坛营造记》贡献者。原创判读、矢量画稿和三维示例按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 分享，网页程序按 [MIT](../LICENSE.txt) 分享。第三方照片沿用各自的许可和署名。所示局部由阅读器在浏览器内裁切，保留原图构图的定位入口。第三方论文、照片及其链接不随本项目转授。",
                  "© 2026 kelaocai and the Tiantan contributors. Original notes, drawings and render studies are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reader software uses [MIT](../LICENSE.txt). Third-party images retain their own attribution and terms. Crops are displayed in the browser with a locator for the full view. Linked publications and photographs retain their original rights."),
              say(f"提交勘误请附条目编号、具体部位、页码或拍摄时间，以及可复核的网址。请编辑 [notes.json](notes.json)，并在项目根目录运行 `python3 tools/atlas.py`。新增照片须先通过[图像考据]({base})的来源及许可校验。标注框以原图左上为起点，依次填写左、上、宽、高的像素值。",
                  f"Please include the entry ID, location, page or date and a verifiable source with corrections. Edit [notes.json](notes.json), then run `python3 tools/atlas.py` at the project root. New photographs must first pass [atlas]({base}) credit and licensing checks. Crop coordinates are left, top, width and height in the original image pixels."),
              "## " + say("逐图出处", "Image credits")]
    for key in sorted({i for row in rows for i in row["sources"]}):
        src = sources[key]
        image = src.get("image")
        name = f"[{key} · {title(src)}]({url(src['source'])})"
        if image:
            name += f" · {image['work']} · {image['author']} · [{image['license']}]({url(image['licenseUrl'])})"
            name += say(" · 网页缩放及局部显示", " · resized, details shown")
            if image["origin"] != key:
                name += say(" · 裁自 ", " · crop from ") + image["origin"]
        else:
            name += say(" · 仅出处", " · source only")
        lines.append(name)
    return "\n\n".join(lines) + "\n"


def build(atlas, directory, check_only, private):
    check(directory.is_dir() and not directory.is_symlink(), directory)
    data = json.loads((directory / "notes.json").read_text(encoding="utf-8"))
    assets = validate(data, atlas, directory, private)
    compiled = {
        "README.md": markdown(data, atlas, 0),
        "README.en.md": markdown(data, atlas, 1),
        "notes.js": "window.TIANTAN_MOTIFS = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n",
    }
    for name, content in compiled.items():
        path = directory / name
        check(not path.is_symlink(), name)
        if check_only:
            check(path.read_text(encoding="utf-8") == content, "Regenerate motifs/" + name)
        else:
            path.write_text(content, encoding="utf-8")
    for name in PUBLIC + GENERATED:
        p = directory / name
        check(p.is_file() and not p.is_symlink(), name)
        text = p.read_text(encoding="utf-8")
        check(text.strip() and not private.search(text), name)
    allowed = set(PUBLIC + GENERATED) | {"drawings", "studies"}
    check({p.name for p in directory.iterdir() if p.name != ".DS_Store"} == allowed, "Unlisted motif file")
    return ["motifs/" + name for name in [*PUBLIC, *GENERATED, *assets]]
