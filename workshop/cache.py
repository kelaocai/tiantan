"""四层缓存。底片、印字画面、裸画、声音彼此独立，剪辑顺序从不写进镜头指纹。"""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import os
import shutil
import tempfile

from . import media, world, external, paint
from .project import read, write, digest, sha, require, FPS

SUFFIX = {"plate": ".mkv", "picture": ".mp4", "bare": ".mp4", "sound": ".wav"}
LABEL = {"plate": "三维", "picture": "图文", "bare": "调色", "sound": "声音"}
WEIGHTS = ("Regular", "Normal", "Medium", "Demibold")


@dataclass
class Task:
    key: str
    layer: str
    path: Path
    want: dict
    valid: bool
    changed: tuple = ()
    why: str = ""
    previous: Path | None = None

    @property
    def stamp(self):
        return self.path.with_suffix(".json")

    def describe(self):
        result = "复用" if self.valid else "更新"
        if self.changed:
            result = "修补秒段 " + ",".join(str(k) for k in self.changed)
        return f"{LABEL[self.layer]} {result}"


class Store:
    def __init__(self, project, width=960, bare=False, deep=False):
        require(width in (320, 640, 960, 1280, 1920, 3840), "宽度须为 320、640、960、1280、1920、3840")
        self.project = project
        self.root = project.root
        self.width, self.bare, self.deep = width, bare, deep
        self.cache = self.root / "cache"
        self.engine = world.engine(self.root)
        self.hashes = {}
        self.fonts = Path(os.environ.get("MISANS_DIR", Path.home()/"Library"/"Fonts"))

    def locate(self, key, layer):
        return self.cache / ("pcm" if layer == "sound" else str(self.width)) / key / (layer + SUFFIX[layer])

    def fingerprint(self, path):
        if not path.is_file():
            return None
        sig = (path, path.stat().st_mtime_ns, path.stat().st_size)
        if sig not in self.hashes:
            self.hashes[sig] = sha(path)
        return self.hashes[sig]

    def plate(self, shot):
        ext = external.find(self.project, shot, self.width)
        if ext:
            return dict(version=1, scene="external", source=self.fingerprint(ext), frames=shot.frames)
        engine = self.engine
        samples = paint.layers(self.root, shot)
        if samples:
            engine = dict(engine, paint=paint.signature(samples))
        if shot.scene["parts"]:
            engine = dict(engine, edits=world.version(self.root, ["part_edits.py", "components.py"]))
        return dict(version=1, scene=world.stage_key(shot, engine, self.width),
                    blocks=world.blocks(shot.rows()), frames=shot.frames)

    def picture(self, shot, plate):
        params = {"version": 1, "plate": digest(plate), "grade": shot.scene["grade"],
                  "transform": self.fingerprint(self.root/"src"/"grade.py")}
        if self.width <= 960:
            params["preview_table"] = self.fingerprint(self.root/"examples"/"looks"/(shot.scene["grade"]+".cube"))
        if self.bare:
            return params
        n = shot.n
        names = ["captions", "lettering", "tracing", "cartography"]
        if plate.get("scene") == "external":
            params["projection"] = digest(shot.rows())
        if n in (90,91):
            params["credits"] = self.fingerprint(self.root/"local"/"credits.json")
        if 22 <= n <= 36:
            names.append("arithmetic_stone")
        if 43 <= n <= 59:
            names.append("join_diagrams")
        if 73 <= n <= 77:
            names.extend(["resonance", "cues"])
        if n in (71, 72):
            params["lettering_present"] = (self.root/"local"/"letters"/("祈年殿.png" if n==71 else "皇穹宇.png")).is_file()
        if n in (70, 71):
            params["archive"] = self.fingerprint(self.root/"local"/"archive.jpg")
        params["graphics"] = {k: self.fingerprint(self.root/"src"/(k+".py")) for k in names}
        params["text"] = digest(shot.text)
        # 字体可不随工程分发，文字排印统一由接收者本机 MiSans 完成。
        params["family"] = "MiSans"
        return params

    def audio(self, shot):
        stems = {}
        for lane in media.ENCODE_LAYERS:
            f = media.source_audio(self.project, shot, lane)
            stems[lane] = self.fingerprint(f) if f else None
        return dict(version=1, frames=shot.frames, stems=stems, levels=shot.mix, line=digest(shot.meta["narration"]))

    def valid(self, path, state):
        if not path.is_file() or not state.is_file():
            return None
        try:
            record = read(state)
            if record["bytes"] != path.stat().st_size:
                return None
            if self.deep and sha(path) != record["sha256"]:
                return None
            return record["input"]
        except (OSError, ValueError, KeyError, TypeError):
            return None

    def get(self, shot, layer, want):
        path = self.locate(shot.key, layer)
        have = self.valid(path, path.with_suffix(".json"))
        parent = shot.meta.get("variant_of")
        previous = path
        if not have and parent:
            candidate = self.locate(parent, layer)
            other = self.valid(candidate, candidate.with_suffix(".json"))
            if other == want:
                return Task(shot.key, layer, candidate, want, True, why="继承原镜")
            if other and layer == "plate":
                have, previous = other, candidate
        if have == want:
            return Task(shot.key, layer, path, want, True)
        changes = ()
        if layer == "plate" and have and want.get("blocks") and have.get("scene") == want["scene"] and have.get("frames") == want["frames"]:
            if len(have.get("blocks", [])) == len(want["blocks"]):
                delta = tuple(j for j, pair in enumerate(zip(have["blocks"], want["blocks"])) if pair[0] != pair[1])
                if 0 < len(delta) < len(want["blocks"]):
                    changes = delta
        why = "无有效缓存" if not have else ", ".join(k for k, v in want.items() if v != have.get(k))
        return Task(shot.key, layer, path, want, False, changes, why, previous)

    def plan(self, key):
        shot = self.project.get(key)
        base = self.plate(shot)
        top = self.picture(shot, base)
        return (self.get(shot, "plate", base), self.get(shot, "bare" if self.bare else "picture", top),
                self.get(shot, "sound", self.audio(shot)))

    def commit(self, task, tmp, reason):
        """单文件原子替换。中断后可据回执识别待修的文件，不把半成品当作命中。"""
        p = task.path
        p.parent.mkdir(exist_ok=True, parents=True)
        record = dict(id=task.key, layer=task.layer, input=task.want, sha256=sha(tmp),
                      bytes=tmp.stat().st_size, origin=reason)
        if task.stamp.exists():
            task.stamp.unlink()
        os.replace(tmp, p)
        write(task.stamp, record)
        task.valid = True

    def register(self, task, path, reason="import"):
        require(task.key == task.path.parent.name, "不能覆盖原镜头的缓存")
        p = task.path
        p.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=p.parent) as td:
            q = Path(td)/p.name
            shutil.copyfile(path, q)
            self.commit(task, q, reason)

    def check_fonts(self):
        files = [self.fonts / ("MiSans-"+w+".ttf") for w in WEIGHTS]
        require(all(p.is_file() for p in files),
                "输出图文须安装小米 MiSans 的 Regular、Normal、Medium 和 Demibold。可用 MISANS_DIR 指明目录，或加 --bare 只出画面。")

    def produce(self, key, layers=("plate", "picture", "bare", "sound"), force=False):
        shot = self.project.get(key)
        tasks = self.plan(key)
        for task in tasks:
            if task.layer not in layers or (task.valid and not force):
                continue
            if task.layer in ("picture", "bare"):
                require(tasks[0].valid, "须先完成本镜底片")
                if task.layer == "picture":
                    self.check_fonts()
            if task.path.parent.name != key:
                task.path = self.locate(key, task.layer)
            task.path.parent.mkdir(exist_ok=True, parents=True)
            print(f"  {key} · {task.describe() if not force else '重做'+LABEL[task.layer]}", flush=True)
            with tempfile.TemporaryDirectory(dir=task.path.parent, prefix=".take-") as d:
                tmp = Path(d)/task.path.name
                if task.layer == "plate":
                    external_file = external.find(self.project, shot, self.width)
                    if external_file:
                        shutil.copyfile(external_file, tmp)
                        require(sha(tmp) == task.want["source"], "导入过程中外部底片发生变化")
                    else:
                        world.render(self.project, shot, tmp, self.width, task.previous, task.changed if not force else ())
                elif task.layer == "sound":
                    media.make_sound(self.project, shot, tmp)
                else:
                    media.make_picture(shot, tasks[0].path, tmp, self.width, self.bare)
                if task.layer == "sound":
                    media.validate_sound(tmp, shot.frames)
                else:
                    media.verify(tmp, self.width, shot.frames, task.layer)
                self.commit(task, tmp, "rebuild")
        return tasks

    def files(self, clips, build=False):
        output = {}
        for key in dict.fromkeys(c.shot for c in clips):
            base, picture, sound = self.produce(key) if build else self.plan(key)
            require(picture.valid and sound.valid, f"{key} 有待重做的画面或声音，请先 render 或为 cut 加 --build")
            output[key] = picture.path, sound.path
        return output
