#!/usr/bin/env python3
"""天坛营造记 · 分镜工作台。先运行 python tt.py check 和 python tt.py demo。"""
from __future__ import annotations
import argparse
import json
import subprocess as sp
import sys
from pathlib import Path
from workshop.project import ROOT, Project, FPS, read, write, require, tc, sha
from workshop.cache import Store
from workshop import media, world


def emit(data):
    print(json.dumps(data, ensure_ascii=False, indent=2))


def select_parser(group, label, help):
    p = group.add_parser(label, help=help)
    p.add_argument("select", nargs="?", default="edit:film", help="镜次、代号、范围、chapter:章节、edit:剪辑单，可逗号连接")
    return p


def settings(p):
    p.add_argument("-w", "--width", default=960, type=int, choices=[320, 640, 960, 1280, 1920, 3840])
    p.add_argument("--bare", action="store_true", help="裸画与独立字幕，无后期文字和图解")
    p.add_argument("--deep", action="store_true", help="重新计算每份缓存的 SHA-256")


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_subparsers(dest="cmd", required=True)
    group.add_parser("check", help="校验所有镜头、字幕、机位、来源及剪辑单")
    p = select_parser(group, "list", "逐镜列出节目时码与镜内入出点")
    p.add_argument("--json", action="store_true")
    p = select_parser(group, "plan", "预判哪些层需要更新，不调用三维渲染器")
    settings(p)
    p.add_argument("--dirty", action="store_true", help="只列出有变动的镜头")
    p.add_argument("--json", action="store_true")
    p = select_parser(group, "proof", "校样一帧，不改动镜头缓存")
    settings(p)
    p.add_argument("-f", "--frame", required=True, type=int, help="本镜的帧号，从 0 起")
    p.add_argument("-o", "--output", type=Path)
    p.add_argument("--fresh", action="store_true", help="调用三维渲染器单独算一帧")
    p = select_parser(group, "render", "只生产请求的镜头和层")
    settings(p)
    p.add_argument("--layer", default="all", choices=["all", "plate", "picture", "sound"])
    p.add_argument("--force", action="store_true", help="强制重做已命中的指定层")
    p = select_parser(group, "cut", "按剪辑单组装，完整镜头复制视频码流")
    settings(p)
    p.add_argument("-o", "--output", default="renders/edit.mp4", type=Path)
    p.add_argument("--build", action="store_true", help="先补缺失或过期的镜头层")
    p.add_argument("--title", default=None)
    p = group.add_parser("demo", help="从三个自带的镜头片段离线组装示例")
    p.add_argument("--text", action="store_true", help="使用已安装的 MiSans 合成后期文字")
    p.add_argument("-o", "--output", default="renders/workbench.mp4", type=Path)
    p = group.add_parser("desk", help="生成离线分镜台，查出处、记帧号、下载独立剪辑单")
    p.add_argument("-o","--output",type=Path,default="renders/index.html")
    p.add_argument("--movie",type=Path,help="可选，原时码 600 秒的本地影片")
    p = group.add_parser("new", help="派生独立版本，保留原镜头")
    p.add_argument("source")
    p.add_argument("key")
    p = group.add_parser("world", help="生成几何、贴图和光照，按需编译 Metal")
    p.add_argument("--metal", action="store_true")
    p.add_argument("--force", action="store_true")
    p = group.add_parser("parts", help="在已构建的几何表中定位构件")
    p.add_argument("query", nargs="?", default="")
    p.add_argument("--group", default="")
    p.add_argument("--clock", type=float)
    p.add_argument("--all", action="store_true")
    p = select_parser(group, "srt", "从局部字幕导出完整或选段字幕")
    p.add_argument("-o", "--output", type=Path)
    p = select_parser(group, "timeline", "输出剪辑交换表和源片引用")
    p.add_argument("--stems", action="store_true", help="旁白、环境、配乐分轨")
    p.add_argument("-o", "--output", default="renders/timeline.otio", type=Path)
    settings(p)
    p = group.add_parser("blender", help="生成可编辑的三维构件母场景")
    p.add_argument("-o", "--output", default="renders/tiantan.blend", type=Path)
    p.add_argument("--verify", action="store_true")
    p = select_parser(group, "vse", "从分镜缓存生成 Blender 剪辑工程")
    p.add_argument("--stems", action="store_true", help="旁白、环境、配乐分轨")
    settings(p)
    p.add_argument("-o", "--output", type=Path, default="renders/edit.blend")
    p = group.add_parser("adjust", help="在镜内指定帧区间微调机位，默认只列出涉及的秒段")
    p.add_argument("key")
    p.add_argument("start", type=int, help="镜内入点，从 0 开始")
    p.add_argument("end", type=int, help="镜内出点，不含此帧")
    p.add_argument("--lens", type=float, default=0., help="焦距增量，毫米")
    p.add_argument("--offset", type=float, nargs=3, metavar=("X","Y","Z"), default=(0.,0.,0.), help="机位连同瞄点平移，米")
    p.add_argument("--stops", type=float, default=0., help="相对曝光调整，档")
    p.add_argument("--ramp", type=int, default=4, help="两端各自缓入、缓出帧数")
    p.add_argument("--apply", action="store_true", help="将变更写入本镜，并在 local/history 中保存旧版")
    p = group.add_parser("import-plate", help="接入本机已有的单镜视频，保留原摄影机和源代码")
    p.add_argument("key")
    p.add_argument("video", type=Path)
    p.add_argument("--replace", action="store_true", help="替换已经接入的外部片源")
    p = group.add_parser("import-camera", help="导入 Blender 导出的机位变更")
    p.add_argument("key")
    p.add_argument("json", type=Path)
    p.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    doc = Project()
    if args.cmd == "check":
        return emit(doc.validate())
    if args.cmd == "desk":
        from workshop.desk import compose
        doc.validate()
        return print(compose(doc, args.output, args.movie))
    if args.cmd == "new":
        return print(doc.variant(args.source, args.key).path.relative_to(ROOT))
    if args.cmd == "world":
        return print(world.build_world(doc, metal=args.metal, force=args.force))
    if args.cmd == "parts":
        from components import browse
        base = ROOT/"build"/"scene.json"
        require(base.exists(), "先运行 python tt.py world")
        items = list(browse(read(base), args.query, args.group, args.clock))
        return emit({"count": len(items), "items": items if args.all else items[:16]})
    if args.cmd == "blender":
        from workshop.interchange import scene
        return scene(doc, args.output, args.verify)
    if args.cmd == "adjust":
        from workshop.adjust import adjust, review
        s = doc.get(args.key)
        change = adjust(s, args.start, args.end, args.lens, args.offset, args.stops, args.ramp)
        return review(doc, s, change, args.apply)
    if args.cmd == "import-plate":
        from workshop.external import adopt
        return adopt(doc, doc.get(args.key), args.video, args.replace)
    if args.cmd == "import-camera":
        from workshop.interchange import import_camera
        return import_camera(doc, args.key, args.json, args.apply)
    if args.cmd == "demo":
        return demo(doc, args.output, args.text)
    clips = doc.select(args.select)
    if args.cmd == "list":
        if args.json:
            return emit([c.__dict__ for c in clips])
        for c in clips:
            s = doc.get(c.shot)
            print(f"{tc(c.at)}  {s.n:02}  {s.key:16}  [{c.start:3},{c.end:3})  {s.title}")
        return print(f"{len(clips)} 镜，{clips[-1].until} 帧，{tc(clips[-1].until)}")
    if args.cmd == "srt":
        result = media.srt(doc, clips)
        if not args.output:
            return print(result)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(result, encoding="utf-8")
        return
    store = Store(doc, args.width, args.bare, args.deep)
    keys = list(dict.fromkeys(c.shot for c in clips))
    if args.cmd == "proof":
        from workshop.proof import proof
        require(len(clips) == 1, "校样时请指定单个镜头")
        return proof(doc, doc.get(keys[0]), store, args.frame, args.output, args.fresh)
    if args.cmd == "plan":
        records = {}
        for key in keys:
            tasks = store.plan(key)
            if args.dirty and all(t.valid for t in tasks):
                continue
            if args.json:
                records[key] = {t.layer: {"reuse":t.valid, "blocks":list(t.changed), "reason":t.why} for t in tasks}
            else:
                print(f"{key:16} " + "  ".join(t.describe() for t in tasks))
        if args.json:
            emit(records)
        return
    if args.cmd == "render":
        layers = {"all": ["plate", "picture", "bare", "sound"], "plate": ["plate"],
                  "picture": ["picture", "bare"], "sound": ["sound"]}[args.layer]
        for key in keys:
            tasks = store.produce(key, layers, args.force)
            print(key, *(str(t.path.relative_to(ROOT)) for t in tasks if t.valid and t.layer in layers))
        return
    if args.cmd in ("timeline", "vse"):
        from workshop.interchange import edit
        return edit(doc, clips, store, args.output, args.cmd, split=args.stems)
    if args.cmd == "cut":
        files = store.files(clips, build=args.build)
        title = args.title or doc.data["title"]
        if not args.title and args.select.startswith("edit:") and "," not in args.select:
            title = doc.edit(args.select[5:])["title"]
        print(media.join(doc, clips, files, args.width, args.output, title, args.bare))


def demo(project, output, text=False):
    """样例只含本工程绘制的无声、无字底片，先验指纹，避免掩盖用户改过的摄影机。"""
    store = Store(project, 960, bare=not text, deep=True)
    base = ROOT/"examples"/"plates"
    clips = project.select("edit:workbench")
    index = read(base/"manifest.json")
    for key in dict.fromkeys(c.shot for c in clips):
        t = store.plan(key)[0]
        if t.valid:
            continue
        require(key in index and index[key]["input"] == t.want,
                f"{key} 的三维输入已改变，须先用 render 生成此镜")
        p = base/(key+".mkv")
        require(sha(p) == index[key]["sha256"], f"{p.name} 文件校验失败")
        media.verify(p, 960, project.get(key).frames, "plate")
        store.register(t, p, "example")
    files = store.files(clips, build=True)
    return print(media.join(project, clips, files, 960, output, project.edit("workbench")["title"], not text))


if __name__ == "__main__":
    try:
        run()
    except (KeyError, ValueError, FileNotFoundError, ModuleNotFoundError, sp.CalledProcessError) as exc:
        sys.exit("未完成 · "+str(exc))
