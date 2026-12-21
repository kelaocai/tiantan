"""生成脱机分镜台。无需服务器、数据库、Web 字体和网络脚本。"""
from __future__ import annotations

import base64
import json
import os
from pathlib import Path
import tempfile
from urllib.parse import quote

from .project import FPS, read, require, sha, digest


def still_data(path):
    return "data:image/jpeg;base64,"+base64.b64encode(path.read_bytes()).decode("ascii")


def compose(project, out, movie=None, *, pictures=None, cover=None, notes=None, refs=None):
    out = Path(out).resolve()
    require(out.suffix.lower()==".html", "分镜台文件应为 .html")
    out.parent.mkdir(parents=True, exist_ok=True)
    if movie:
        movie = Path(movie).resolve()
        require(movie.is_file() and movie.suffix.lower() in (".mov",".mp4",".webm"), "请选择本机影片")
        movie = quote(Path(os.path.relpath(movie,out.parent)).as_posix(), safe="/.-_")
    folder = project.root/"desk"
    source = project.root/"examples"/"stills"
    bare = pictures is None
    if bare:
        idx = read(source/"index.json")
    chapters, mapping = [], {}
    for i, key in enumerate(project.chapters):
        chapter = project.chapter(key)
        chapters.append(dict(id=key,name=chapter["title"]))
        for c in chapter["clips"]:
            mapping.setdefault(c["shot"],i)
    shots = []
    for key in project.ids:
        s = project.get(key)
        if bare:
            pic = source/(s.key+".jpg")
            record = idx[s.key]
            require(sha(pic)==record["sha256"], "分镜卡被修改 "+key)
            keyframe = record["frame"]
        else:
            pic, keyframe = pictures[key]
        data = (notes or {}).get(key, {})
        shots.append(dict(s.meta, chapter=mapping.get(key, -1), text=s.text, still=still_data(pic),
                          keyframe=keyframe, **data))
    doc = dict(title=project.data["title"], fps=FPS, frames=shots[-1]["anchor"]+shots[-1]["frames"],
               hash=digest([[s["id"], s["anchor"], s["frames"]] for s in shots])[:14],
               shots=shots, chapters=chapters, refs=refs or project.refs, movie=movie,
               en=read(folder/"en.json"),
               cover=still_data(cover) if cover else None, cards=bare)
    def template(k):
        return (folder/k).read_text(encoding="utf-8")
    raw = json.dumps(doc, ensure_ascii=False, separators=(",",":"), allow_nan=False)
    # 所有分镜、注解、链接和剪辑名称按文本处理，防止本地文稿变成 HTML。
    raw = raw.replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026")
    code = template("index.html").replace("/*SCREEN*/",template("screen.css"))
    code = code.replace("/*LOGIC*/",template("app.js")).replace("/*STORY*/",raw)
    with tempfile.NamedTemporaryFile(dir=out.parent,delete=False) as f:
        f.write(code.encode())
        temp=Path(f.name)
    try:
        temp.replace(out)
    finally:
        temp.unlink(missing_ok=True)
    return out
