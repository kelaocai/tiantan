#!/usr/bin/env python3
"""发布前从原始镜位和资料卡生成两个可浏览的 Markdown 索引。"""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from workshop.project import Project, tc


def content(value):
    return value.replace("|","\\|").replace("<","&lt;").replace(">","&gt;")


def guide(p):
    folder=p.root/"docs"
    folder.mkdir(exist_ok=True)
    groups={s["shot"]:j for j,k in enumerate(p.chapters,1) for s in p.chapter(k)["clips"]}
    used={key:[] for key in p.refs}
    lines=["# 原始分镜索引","","[首页](../README.md) / [证据与尺度](EVIDENCE.md) / [文献目录](SOURCES.md)","",
           "时码采用分、秒、帧。点击镜名查看镜头文件，点击画面放大。画面来自公开模型，匾额不配字，档案镜用三维对位静帧。",""]
    section=0
    for k in p.ids:
        s=p.get(k)
        g=groups.get(k)
        if g!=section:
            section=g
            title=p.chapter(p.chapters[g-1])["title"] if g else "独立镜头"
            lines+=["",f"## {g or 0:02}　{content(title)}","",
                    "| 时码 | 取景 | 分镜与解说 | 资料 |","|:---|:---|:---|:---|"]
        ids=[]
        for key in s.meta["sources"]:
            used[key].append(f"[{s.n:02}](../shots/{k})")
            ids.append(f"[{key}](SOURCES.md#ref-{key.lower()})")
        label=f"**[{s.n:02}　{content(s.title)}](../shots/{k})**"
        txt=content(s.meta["narration"] or "本镜无旁白")
        pic=f"../examples/stills/{k}.jpg"
        cell=f'<a href="{pic}"><img width="176" src="{pic}" alt="{s.n:02}"></a>'
        lines.append(f"| {tc(s.anchor)} | {cell} | {label}<br>{txt} | {' · '.join(ids)} |")
    (folder/"SHOTS.md").write_text("\n".join(lines).rstrip()+"\n",encoding="utf-8")
    refs=["# 文献、图像参照与制作方法","","[首页](../README.md) / [分镜索引](SHOTS.md) / [校勘说明](EVIDENCE.md)","",
          "编号对应各镜目录里的文献清单。有些链接通向出版方节录、转引、影像馆藏或其他查证线索，具体位置见每项说明。点击镜号即可回到相关镜头目录。",""]
    for k,v in p.refs.items():
        refs.extend([f'<a id="ref-{k.lower()}"></a>',f'### {k}　{content(v["short"])}',"",
                     f'[{content(v["title"])}](<{v["url"]}>)',"",content(v["section"]),"",
                     "关联镜头　"+(" · ".join(used[k]) or "背景参阅"),""])
    (folder/"SOURCES.md").write_text("\n".join(refs).rstrip()+"\n",encoding="utf-8")


if __name__=="__main__":
    doc=Project()
    doc.validate()
    guide(doc)
