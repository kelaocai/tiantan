"""Run with Blender -b --factory-startup --python-exit-code 1 -P tests/blender_daylight_horizon.py."""
import json
import math
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import bpy

ROOT = Path(__file__).resolve().parents[1] / "tools" / "daylight"
sys.path[:0] = [str(ROOT), str(ROOT / "hall")]


def check():
    if not bpy.app.background:
        raise RuntimeError("Run this check in background mode")
    import looks
    from lighting import _background_branch
    from rig import rig

    views = {k: v["camera"] for k, v in json.loads((ROOT / "shots.json").read_text("utf-8")).items()}
    sc = bpy.context.scene
    image = bpy.data.images.new("Dome", width=16, height=8, float_buffer=True)

    def check_tilt(world, key, level):
        turns = {n.rotation_type: n for n in world.node_tree.nodes if n.type == "VECTOR_ROTATE"}
        preset = views[key][6]
        assert math.isclose(turns["Z_AXIS"].inputs["Angle"].default_value,
                            math.radians(preset["rotate"]), rel_tol=1e-6)
        angle = turns["AXIS_ANGLE"].inputs["Angle"]
        tilt = math.radians(preset["tilt"])
        if not level:
            assert not angle.is_linked and math.isclose(angle.default_value, tilt, rel_tol=1e-6)
            return
        gate = angle.links[0].from_node
        assert gate.operation == "MULTIPLY_ADD"
        ray = gate.inputs[0].links[0]
        assert ray.from_node.type == "LIGHT_PATH" and ray.from_socket.name == "Is Camera Ray"
        # Camera rays use the equator. All other rays retain the calibrated tilt.
        offset = gate.inputs[2].default_value
        assert gate.inputs[1].default_value + offset == 0
        assert math.isclose(offset, tilt, rel_tol=1e-6)

    with patch.object(looks, "imread", return_value=image):
        rig(sc, "wide", views, 64)
        check_tilt(sc.world, "wide", True)
        dest = bpy.data.worlds.new("Copy")
        dest.use_nodes = True
        _background_branch(sc.world, dest)
        check_tilt(dest, "wide", True)
        rig(sc, "wide", views, 64, environment=Path("custom.hdr"))
        check_tilt(sc.world, "wide", False)
        rig(sc, "marble", views, 64)
        check_tilt(sc.world, "marble", False)


if __name__ == "__main__":
    with TemporaryDirectory() as stage, patch.dict(os.environ, TT_STAGE=stage):
        check()
    print("Daylight horizon OK")
