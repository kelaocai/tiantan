#!/usr/bin/env python3
"""Generate and evaluate a disposable G02 proof. No main scene imports."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time

HERE = Path(__file__).resolve().parent
SAMPLES = {
    "correct": ("G02_south", -5.44, 1),
    "wrong_parent": ("Other_gate_north", 5.44, 1),
    "wrong_scale": ("G02_south", -5.44, 0.1),
}


def source(parent, y, scale):
    # Shape, lower shaft length, and joint are illustrative; only the
    # baseline dimensions and positions are inherited from G02.
    profile = [
        (.39, 0), (.39, .04), (.365, .075), (.343, .085),
        (.343, .11), (.312, .135), (.30, .16), (.29, .20),
        (.28, .235), (.28, .26),
    ]
    scaled = [(round(r * scale, 7), round(z * scale, 7)) for r, z in profile]
    lines = ['units("m")', 'smooth(40)']
    for side, x in (("east", 2.95), ("west", -2.95)):
        lines.extend([
            f'base_{side} = revolve({scaled}, segs=96) '
            f'| mat("limestone", color=(0.72,0.68,0.59), roughness=0.85) '
            f'| move({x},{y},0.5905) | group("{parent}")',
            f'shaft_{side} = cyl({.253 * scale},{.9 * scale}, segs=96, '
            f'z0={.5905 + .26 * scale}) '
            f'| mat("red_lacquer", color=(0.42,0.065,0.045), roughness=0.45) '
            f'| move({x},{y},0) | group("{parent}")',
        ])
    return "\n".join(lines) + "\n"


def execute(args, cwd):
    start = time.monotonic()
    result = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=180)
    elapsed = round(time.monotonic() - start, 4)
    if result.returncode:
        raise RuntimeError(f"{args[0]} failed ({result.returncode}): {result.stderr}\n{result.stdout}")
    return result.stdout, elapsed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", default=os.environ.get("BLENDER_BIN", "blender"))
    parser.add_argument("--output", type=Path, default=None, help="new or empty output directory")
    args = parser.parse_args()
    out = (args.output or Path(tempfile.mkdtemp(prefix="sculta-g02-"))).resolve()
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        parser.error("use a new or empty output directory")
    # Pin the npm release; never submit the npm package or generated binaries.
    cli = ["npx", "--yes", "--package=sculta-3d@0.6.0", "sculta"]
    version, _ = execute([*cli, "--version"], out)
    if version.strip() != "sculta 0.6.0":
        raise RuntimeError(f"unexpected Sculta version: {version!r}")
    times = {}
    for name, spec in SAMPLES.items():
        script = out / f"{name}.sculta"
        script.write_text(source(*spec), encoding="utf-8")
        times[name] = {}
        for kind in ("eval", "lint"):
            flags = ["--json"]
            if kind == "eval":
                flags += ["--strict", "--scene", "--out", f"{name}.glb"]
            raw, seconds = execute([*cli, kind, *flags, script.name], out)
            (out / f"{name}.{kind}.json").write_text(raw, encoding="utf-8")
            report = json.loads(raw)
            if kind == "eval":
                if not report["ok"] or report["boolean_approximate"]:
                    raise RuntimeError(f"{name}: rejected geometry")
                parts = report["parts"]
                if len(parts) != 4 or any(
                    not p["watertight"] or p["non_manifold_edges"] or p["boundary_edges"]
                    for p in parts.values()
                ):
                    raise RuntimeError(f"{name}: geometry invariant failed")
            else:
                if not report["clean"]:
                    raise RuntimeError(f"{name}: lint not clean")
                contacts = {frozenset((c["a"], c["b"])): c["kind"] for c in report["contacts"]}
                if any(contacts.get(frozenset((f"base_{s}", f"shaft_{s}"))) != "FlushContact"
                       for s in ("east", "west")):
                    raise RuntimeError(f"{name}: expected flush contact absent")
            times[name][kind] = seconds
    (out / "sculta-times.json").write_text(json.dumps(times, indent=2), encoding="utf-8")
    execute([*cli, "render", "--scene", "--view", "iso", "--size", "1200",
             "--out", "correct-preview.png", "correct.sculta"], out)
    stdout, seconds = execute([
        args.blender, "-b", "--factory-startup", "--python-exit-code", "1",
        "-P", str(HERE / "verify_blender.py"), "--", str(out),
    ], out)
    (out / "blender.log").write_text(stdout, encoding="utf-8")
    print(f"{version.strip()}; Blender import/check incl. startup: {seconds:.2f}s")
    for name, obj in json.loads((out / "assembly-report.json").read_text()).items():
        print(f"{name}: geometry PASS; assembly {'PASS' if obj['pass'] else 'REJECT'}")
    print(f"Proof and reports: {out}")


if __name__ == "__main__":
    main()
