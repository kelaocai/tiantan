"""Independent assembly gate: inspect exported GLB world-space vertices."""
import json
import math
from pathlib import Path
import sys
import time

import bpy

EXPECTED_NAMES = {f"{part}_{side}" for part in ("base", "shaft") for side in ("east", "west")}
TOL = 0.00005  # numerical tolerance only; not historical surveying precision


def validate(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    start = time.monotonic()
    bpy.ops.import_scene.gltf(filepath=str(path))
    elapsed = time.monotonic() - start
    measures = {}
    issues = []
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH":
            continue
        pts = [obj.matrix_world @ v.co for v in obj.data.vertices]
        if not pts or not all(math.isfinite(v) for p in pts for v in p):
            issues.append({"code": "INVALID_VERTICES", "part": obj.name})
            continue
        lo = [min(p[i] for p in pts) for i in range(3)]
        hi = [max(p[i] for p in pts) for i in range(3)]
        parents = []
        parent = obj.parent
        while parent:
            parents.append(parent.name)
            parent = parent.parent
        measures[obj.name] = {
            "bbox_min": lo, "bbox_max": hi,
            "size": [h - l for l, h in zip(lo, hi)],
            "center": [(l + h) / 2 for l, h in zip(lo, hi)],
            "parents": parents,
        }
    if set(measures) != EXPECTED_NAMES:
        issues.append({"code": "PART_SET", "actual": sorted(measures), "expected": sorted(EXPECTED_NAMES)})

    def check(actual, expected, code, part):
        if abs(actual - expected) > TOL:
            issues.append({"code": code, "part": part, "actual": actual, "expected": expected})

    # These baseline values are independent of the source generator.
    for side, x in (("east", 2.95), ("west", -2.95)):
        b = measures.get("base_" + side)
        s = measures.get("shaft_" + side)
        if not b or not s:
            continue
        for name, part, diameter in (("base_" + side, b, .78), ("shaft_" + side, s, .506)):
            if "G02_south" not in part["parents"]:
                issues.append({"code": "PARENT", "part": name, "actual": part["parents"]})
            for axis in (0, 1):
                check(part["size"][axis], diameter, "DIAMETER", name)
            check(part["center"][0], x, "X_CENTER", name)
            check(part["center"][1], -5.44, "Y_CENTER", name)
        check(b["bbox_min"][2], .5905, "PLATFORM", side)
        check(b["size"][2], .26, "BASE_HEIGHT", side)
        check(s["size"][2], .9, "SHAFT_HEIGHT", side)
        check(s["bbox_min"][2], .8505, "JOINT_HEIGHT", side)
        check(s["bbox_min"][2] - b["bbox_max"][2], 0, "JOINT_GAP", side)
    if "base_east" in measures and "base_west" in measures:
        check(measures["base_east"]["center"][0] - measures["base_west"]["center"][0],
              5.9, "AXIS_SPACING", "pair")
    return {"pass": not issues, "issues": issues, "parts": measures,
            "import_seconds": round(elapsed, 4)}


def main(out):
    report = {}
    for name in ("correct", "wrong_parent", "wrong_scale"):
        report[name] = validate(out / f"{name}.glb")
        if name == "correct" and report[name]["pass"]:
            bpy.ops.wm.save_as_mainfile(filepath=str(out / "G02-demo.blend"))
    (out / "assembly-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    if not report["correct"]["pass"]:
        raise RuntimeError("Correct sample rejected")
    codes = {name: {i["code"] for i in obj["issues"]} for name, obj in report.items()}
    if not {"PARENT", "Y_CENTER"} <= codes["wrong_parent"]:
        raise RuntimeError("Wrong assembly control was not rejected for expected reasons")
    if not {"DIAMETER", "BASE_HEIGHT", "JOINT_HEIGHT"} <= codes["wrong_scale"]:
        raise RuntimeError("Wrong scale control was not rejected for expected reasons")


if __name__ == "__main__":
    main(Path(sys.argv[sys.argv.index("--") + 1]).resolve())
