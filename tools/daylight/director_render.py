"""Render one locally directed frame from an exported director-desk shot.

Run inside Blender: blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 -P tools/daylight/director_render.py -- STAGE CONFIG.json
"""
import json
import math
import os
import sys
import time
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "hall")]
from build import digest, save
from director_config import validated
from photo import build_scene, check, configure, expose




def main(argv):
    if len(argv) != 2:
        raise ValueError("Pass the hall build folder and shot JSON")
    stage, config = map(lambda s: Path(s).expanduser().resolve(), argv)
    data = validated(json.loads(config.read_text(encoding="utf-8")))
    if not bpy.app.background:
        raise RuntimeError("Run Blender in background mode")
    base = json.loads((HERE / "shots.json").read_text(encoding="utf-8"))["wide"]["camera"]
    light = dict(base[6])
    light["hidegate"] = True
    distance = math.dist(data["eye"], data["aim"])
    width = 36 * distance / data["lens_mm"]
    view = [data["eye"], data["aim"], width, data["size"], 0, 0, light]
    views = {"director": view}
    if check(stage, "director", views) != "hall":
        raise ValueError("The director desk requires the full hall build")
    args = type("Settings", (), {"stage": stage, "compare": False,
        "device": "CPU", "side": 0, "samples": data["samples"]})()
    scene = build_scene(args, "hall")
    configure(scene, args)
    expose(scene, "director", {}, [], "A", views, 0, None)
    output = stage / "results" / ("director-" + time.strftime("%Y%m%d-%H%M%S") + f"-{os.getpid()}")
    output.mkdir(parents=True, exist_ok=False)
    image = output / "director.png"
    scene.render.filepath = str(image)
    bpy.ops.render.render(write_still=True)
    metadata = {"camera": data, "sensor_width_mm": 36, "lighting": light,
                "sky": "procedural", "image_sha256": digest(image), "blender": bpy.app.version_string}
    save(output / "shot.json", metadata)
    print("Ready:", output, flush=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
