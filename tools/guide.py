#!/usr/bin/env python3
"""Build the linked shot and source indexes in both languages."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from workshop.project import Project, read, tc


def content(value):
    return value.replace("|", "\\|").replace("<", "&lt;").replace(">", "&gt;")


def switch(page, en):
    if en:
        return f"[简体中文]({page}.md) · **English**"
    return f"**简体中文** · [English]({page}.en.md)"


def indexes(p, en):
    suffix = ".en.md" if en else ".md"
    translations = read(p.root/"desk"/"en.json")
    groups = {clip["shot"]: n for n, k in enumerate(p.chapters, 1) for clip in p.chapter(k)["clips"]}
    used = {key: [] for key in p.refs}
    lines = [
        "# Shot index" if en else "# 原始分镜索引", "", switch("SHOTS", en), "",
        "[Home](../README.en.md) / [Evidence](EVIDENCE.en.md) / [Sources](SOURCES.en.md)" if en else
        "[首页](../README.md) / [证据与尺度](EVIDENCE.md) / [文献目录](SOURCES.md)", "",
        "Timecodes use minutes, seconds and frames at 24 fps. Click a title for the shot files, a still to enlarge it or a code for its source. The public model omits plaque lettering. Shot 70 matches the archival viewpoint in 3D. Narration is translated for reading." if en else
        "时码采用分、秒、帧。点击镜名查看镜头文件，点击画面放大。画面来自公开模型，匾额不配字，档案镜用三维对位静帧。", ""]
    section = None
    for k in p.ids:
        s = p.get(k)
        g = groups.get(k, 0)
        if g != section:
            section = g
            key = p.chapters[g-1] if g else None
            title = p.chapter(key)["title"] if g else "独立镜头"
            if en:
                title = translations["chapters"].get(key, title) if g else "Standalone shots"
            gap = " " if en else "　"
            lines += ["", f"## {g:02}{gap}{content(title)}", "",
                      "| Time | Still | Shot and narration | Sources |" if en else "| 时码 | 取景 | 分镜与解说 | 资料 |",
                      "|:---|:---|:---|:---|"]
        ids = []
        for key in s.meta["sources"]:
            used[key].append(f"[{s.n:02}](../shots/{k})")
            ids.append(f"[{key}](SOURCES{suffix}#ref-{key.lower()})")
        meta = translations["shots"].get(k, s.meta) if en else s.meta
        label = f"**[{s.n:02}　{content(meta['name'])}](../shots/{k})**"
        txt = content(meta["narration"] or ("No narration" if en else "本镜无旁白"))
        pic = f"../examples/stills/{k}.jpg"
        cell = f'<a href="{pic}"><img width="176" src="{pic}" alt="{s.n:02}"></a>'
        lines.append(f"| {tc(s.anchor)} | {cell} | {label}<br>{txt} | {' · '.join(ids)} |")
    refs = [
        "# Sources and production references" if en else "# 文献、图像参照与制作方法", "", switch("SOURCES", en), "",
        "[Home](../README.en.md) / [Shot index](SHOTS.en.md) / [Evidence](EVIDENCE.en.md)" if en else
        "[首页](../README.md) / [分镜索引](SHOTS.md) / [校勘说明](EVIDENCE.md)", "",
        "Codes match each shot’s source list. English titles are descriptive translations. Original titles are retained for lookup. Some links lead to excerpts, quotations or archive records. Click a shot number for its files." if en else
        "编号对应各镜目录里的文献清单。有些链接通向出版方节录、转引、影像馆藏或其他查证线索，具体位置见每项说明。点击镜号即可回到相关镜头目录。", ""]
    for k, original in p.refs.items():
        v = translations["refs"].get(k, original) if en else original
        refs += [f'<a id="ref-{k.lower()}"></a>', f'### {k}　{content(v["short"])}', "",
                 f'[{content(v["title"])}](<{original["url"]}>)', ""]
        if en and v["title"] != original["title"]:
            refs += [content(original["title"]), ""]
        refs += [content(v["section"]), "",
                 ("Shots　" if en else "关联镜头　") + (" · ".join(used[k]) or ("Background" if en else "背景参阅")), ""]
    return {name+suffix: "\n".join(rows).rstrip()+"\n" for name, rows in [("SHOTS", lines), ("SOURCES", refs)]}


def guide(p):
    folder = p.root/"docs"
    folder.mkdir(exist_ok=True)
    for en in (False, True):
        for name, text in indexes(p, en).items():
            (folder/name).write_text(text, encoding="utf-8")


if __name__ == "__main__":
    doc = Project()
    doc.validate()
    guide(doc)
