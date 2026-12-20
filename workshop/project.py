"""项目目录、局部镜头时码与剪辑单。读写仅用 Python 标准库。"""
from __future__ import annotations
import csv
import hashlib
import json
import math
import os
import re
import tempfile
from bisect import bisect_right
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
FPS, RATE = 24, 48000
CHANNELS = (
    "clock x y z aim_x aim_y aim_z lens focus aperture up_x up_y up_z exposure "
    "sun_x sun_y sun_z key_r key_g key_b ambient_r ambient_g ambient_b environment "
    "rotation sky fog cloud flash rig local span event u"
).split()
ADJUST = set(CHANNELS) - {"rig", "event", "u", "environment", "local"}


def require(condition, description):
    if not condition:
        raise ValueError(description)


def name(s):
    require(isinstance(s, str) and re.fullmatch(r"[a-z][a-z0-9_-]{0,55}", s), f"代号不合法 {s!r}")
    return s


def numeric(x):
    return type(x) in (int, float) and math.isfinite(x)


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def digest(data):
    return hashlib.sha256(canonical(data)).hexdigest()


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def write(path, data):
    path = Path(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    b = (json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(b)
        draft = Path(f.name)
    try:
        os.replace(draft, path)
    finally:
        draft.unlink(missing_ok=True)


def tc(frame):
    seconds, n = divmod(frame, FPS)
    minute, sec = divmod(seconds, 60)
    return f"{minute:02}:{sec:02}:{n:02}"


def sec(frame):
    return frame / FPS


def short(frame):
    return tc(frame)[:-3] if frame % FPS == 0 else tc(frame)


def sentence(s):
    return isinstance(s, str) and "\x00" not in s and "\n" not in s and "\r" not in s


@dataclass(frozen=True)
class Clip:
    shot: str
    start: int
    end: int
    at: int
    chapter: str

    @property
    def frames(self):
        return self.end - self.start

    @property
    def until(self):
        return self.at + self.frames


@dataclass(frozen=True)
class Shot:
    path: Path
    meta: dict
    text: dict
    scene: dict
    mix: dict

    @property
    def key(self):
        return self.meta["id"]

    @property
    def anchor(self):
        return self.meta["anchor"]

    @property
    def n(self):
        return self.meta["slot"]

    @property
    def frames(self):
        return self.meta["frames"]

    @property
    def title(self):
        return self.meta["name"]

    @property
    def cues(self):
        return self.text["subtitles"]

    def validate(self, refs):
        key, d, a, v = self.key, self.meta, self.text, self.scene
        require(name(key) == self.path.name, f"{key} 与目录名不一致")
        require(type(self.frames) is int and 1 <= self.frames <= 86400, f"{key} 帧数越界")
        require(type(self.anchor) is int and self.anchor >= 0 and type(self.n) is int, f"{key} 原始时码无效")
        require(all(sentence(d[k]) for k in ("name", "narration", "era", "note", "locate", "tag")), f"{key} 分镜文字错误")
        require(d["sources"] and set(d["sources"]) <= refs.keys(), f"{key} 引文编号错误 {d['sources']}")
        require(len(a["citation"]) == 3 and all(sentence(x) and x.strip() for x in a["citation"]), f"{key} 出处需有三行")
        require(a["date"] is None or (len(a["date"]) == 2 and all(map(sentence, a["date"]))), f"{key} 纪年格式有误")
        require(type(a["graphics"]) is bool, f"{key} graphics 须为 true 或 false")
        last = 0
        for cue in self.cues:
            l, r = cue["start"], cue["end"]
            require(type(l) is int and type(r) is int and last <= l < r <= self.frames, f"{key} 字幕重叠或越界 {cue}")
            require(sentence(cue["text"]) and cue["text"].strip(), f"{key} 字幕为空或含换行")
            last = r
        require(v["grade"] in ("day", "inside", "storm", "off"), f"{key} 调色表未知")
        require(set(v) == {"grade", "camera", "parts"}, f"{key} scene 字段无效")
        require(isinstance(v["parts"], list) and isinstance(v["camera"], list), f"{key} 场景格式有误")
        seen = set()
        for patch in v["parts"]:
            uid = patch["id"]
            require(isinstance(uid, str) and re.fullmatch(r"p-[a-f0-9]{14}-[0-9]{2,}", uid) and uid not in seen, f"{key} 构件 ID 无效或重复 {uid}")
            seen.add(uid)
            require(set(patch) <= {"id", "hide", "offset", "delay"} and len(patch) >= 2, f"{key} 构件操作无效")
            require(type(patch.get("hide", False)) is bool, f"{key} hide 须为布尔值")
            move = patch.get("offset", [0, 0, 0])
            require(len(move) == 3 and all(map(numeric, move)) and numeric(patch.get("delay", 0)), f"{key} 移动量须为有限数值")
        last = -1
        for curve in v["camera"]:
            frame = curve["frame"]
            require(type(frame) is int and last < frame < self.frames and len(curve) > 1, f"{key} 机位控制点必须递增")
            require(all(k in ADJUST and numeric(x) for k, x in curve.items() if k != "frame"), f"{key} 非法摄影机参数")
            last = frame
        require(set(self.mix) == {"voice_db", "ambience_db", "music_db"}, f"{key} 声轨数有误")
        require(all(numeric(x) and -96 <= x <= 12 for x in self.mix.values()), f"{key} 电平应在 -96 到 12 dB")

    def rows(self):
        """从本镜的坐标重建渲染器参数，剪辑顺序不参与计算。"""
        with (self.path / "camera.csv").open(newline="", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            require(next(reader, []) == ["frame", *CHANNELS], f"{self.key} 机位列顺序已变化")
            data = []
            for j, raw in enumerate(reader):
                require(len(raw) == len(CHANNELS) + 1 and int(raw[0]) == j, f"{self.key} 第 {j} 帧缺行或列数错误")
                data.append([float(x) for x in raw[1:]])
        require(len(data) == self.frames, f"{self.key} 机位应有 {self.frames} 帧，实际 {len(data)}")
        overrides = {}
        for point in self.scene["camera"]:
            for channel, x in point.items():
                if channel != "frame":
                    overrides.setdefault(CHANNELS.index(channel), []).append((point["frame"], x))
        for col, nodes in overrides.items():
            frames = [j for j, x in nodes]
            for j, row in enumerate(data):
                q = bisect_right(frames, j)
                if q == 0 or q == len(nodes):
                    row[col] = float(nodes[0 if q == 0 else -1][1])
                else:
                    a, x = nodes[q-1]
                    b, y = nodes[q]
                    row[col] = x + (y - x) * ((j-a) / (b-a))
        for j, row in enumerate(data):
            valid = (all(map(math.isfinite, row)) and -1 <= row[0] < 125 and row[7] > 0 and
                     row[8] >= 0 and row[9] >= 0 and row[13] > 0 and row[23] in range(4))
            x, y, z = [row[k+3] - row[k] for k in (1, 2, 3)]
            a, b, c = row[10:13]
            area = (y*c-z*b)**2+(z*a-x*c)**2+(x*b-y*a)**2
            require(valid and area > 1e-10 and sum(t*t for t in row[14:17]) > 1e-9,
                    f"{self.key} 第 {j} 帧视线、焦距、天空或光线无效")
            # 最后四列为原镜次、源秒、特效事件和本镜进度。
            row[32:32] = [float(self.n), (self.anchor + j) / FPS]
        return data



class Project:
    """原镜位、衍生镜头和发布版本分别编号。"""

    def __init__(self, root=ROOT):
        self.root = Path(root).resolve()
        self.data = read(self.root / "project.json")
        self.ids = self.data["shots"]
        self.chapters = self.data["chapters"]
        self.refs = read(self.root / "sources.json")
        require((self.data["version"], self.data["fps"], self.data["audio_rate"]) == (1, FPS, RATE),
                "工程需为第 1 版、24 fps、48 kHz")
        for seq in (self.ids, self.chapters):
            require(len(seq) == len(set(map(name, seq))) and len(seq), "代号重复或目录为空")
        for ref, spec in self.refs.items():
            url = urlparse(spec["url"])
            require(url.scheme in ("http", "https") and url.netloc and not url.username and
                    all(sentence(spec[k]) for k in ("short", "title", "section")), f"文献 {ref} 元数据或网址异常")

    @lru_cache(maxsize=None)
    def get(self, key):
        folder = self.root / "shots" / name(key)
        require(folder.is_dir() and not folder.is_symlink(), f"找不到镜头 {key}")
        s = Shot(folder, *(read(folder / (f + ".json")) for f in ("shot", "text", "scene", "mix")))
        s.validate(self.refs)
        require(1 <= s.n <= len(self.ids), f"{key} 原镜次无效")
        if key not in self.ids:
            orig = self.get(self.ids[s.n-1])
            require(s.meta.get("variant_of") == orig.key and (s.anchor, s.frames) == (orig.anchor, orig.frames),
                    f"{key} 衍生镜头应指向 {orig.key}，改长度请用剪辑单")
        return s

    def chapter(self, key):
        doc = read(self.root / "chapters" / (name(key) + ".json"))
        require(sentence(doc["title"]) and doc["title"] and doc["clips"], f"章节 {key} 为空")
        return doc

    def edit(self, key):
        doc = read(self.root / "edits" / (name(key) + ".json"))
        require(doc["sequence"] and sentence(doc["title"]), f"剪辑单 {key} 无效")
        return doc

    def expand(self, sequence):
        clips = []
        at = 0
        for row in sequence:
            if "chapter" in row:
                require(set(row) == {"chapter"}, "章节引用不可同时设置镜头范围")
                key = name(row["chapter"])
                batch = self.chapter(key)["clips"]
            else:
                key, batch = "", [row]
            for entry in batch:
                require(isinstance(entry, dict) and set(entry) <= {"shot", "start", "end"}, f"镜头引用错误 {entry}")
                shot = self.get(entry["shot"])
                l, r = entry.get("start", 0), entry.get("end", shot.frames)
                require(type(l) is int and type(r) is int and 0 <= l < r <= shot.frames, f"{shot.key} 剪接帧越界")
                clips.append(Clip(shot.key, l, r, at, key))
                at += r - l
        require(at > 0, "剪辑单为空")
        return clips

    def select(self, selector="edit:film"):
        seq = []
        for x in selector.split(","):
            token = x.strip()
            if token.startswith("edit:"):
                seq.extend(self.edit(token[5:])["sequence"])
            elif token.startswith("chapter:"):
                seq.append({"chapter": token[8:]})
            elif re.fullmatch(r"\d+(-\d+)?", token):
                pair = list(map(int, token.split("-")))
                require(1 <= pair[0] <= pair[-1] <= len(self.ids), f"镜号越界 {x}")
                seq.extend({"shot": k} for k in self.ids[pair[0]-1:pair[-1]])
            else:
                seq.append({"shot": name(token)})
        return self.expand(seq)

    def validate(self):
        at = count = 0
        for i, key in enumerate(self.ids, 1):
            s = self.get(key)
            require(s.n == i and s.anchor == at, f"{key} 原始时钟断开")
            s.rows()
            count += len(s.cues)
            at += s.frames
        for folder in sorted((self.root / "shots").iterdir()):
            if folder.is_dir() and not folder.name.startswith(".") and folder.name not in self.ids:
                self.get(folder.name).rows()
        for key in self.chapters:
            self.expand([{"chapter": key}])
        for file in sorted((self.root / "edits").glob("*.json")):
            self.select("edit:" + file.stem)
        edit = self.select()
        return dict(shots=len(self.ids), frames=at, subtitles=count, chapters=len(self.chapters),
                    sources=len(self.refs), edit_frames=edit[-1].until)

    def subtitles(self, clips):
        for clip in clips:
            for row in self.get(clip.shot).cues:
                a = max(clip.start, row["start"])
                b = min(clip.end, row["end"])
                if a < b:
                    yield clip.at + a - clip.start, clip.at + b - clip.start, row["text"]

    def variant(self, source, key):
        """从已有镜头派生一个版本，沿用摄影和原始时钟。剪辑单需明确选择新版本。"""
        import shutil
        s = self.get(source)
        dest = self.root / "shots" / name(key)
        require(not dest.exists(), f"{key} 已存在")
        with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".shot-") as tmp:
            temp = Path(tmp) / key
            temp.mkdir()
            for filename in ("text.json", "scene.json", "camera.csv", "mix.json"):
                shutil.copyfile(s.path / filename, temp / filename)
            d = dict(s.meta, id=key, variant_of=self.ids[s.n-1])
            write(temp / "shot.json", d)
            temp.rename(dest)
        return self.get(key)
