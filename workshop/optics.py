"""将 Blender 求值相机映射回摄影参数。保留未改动的双精度通道。"""
from __future__ import annotations
import math
import struct
from .project import CHANNELS, numeric, require


def single(value):
    return struct.unpack("f", struct.pack("f", value))[0]


def diff(a, b):
    return [x-y for x, y in zip(a, b)]


def unit(vector):
    length = math.hypot(*vector)
    require(length > 1e-8, "视线或上方向不可为零")
    return [x / length for x in vector]


def normal_up(up, direction):
    dot = sum(x*y for x, y in zip(up, direction))
    return unit([x-y*dot for x, y in zip(up, direction)])


def camera_values(row, incoming):
    """Blender 只保留正交旋转与单精度位置，不可直接用差分后的注视点替换原始瞄点。"""
    require(all(numeric(v) for v in incoming.values()), "机位含非法数值")
    p = [single(v) for v in row[1:4]]
    vector = diff([single(v) for v in row[4:7]], p)
    f = unit(vector)
    up = normal_up(row[10:13], f)
    pos = [incoming[k] for k in "xyz"]
    aim = [incoming["aim_"+k] for k in "xyz"]
    direction = unit(diff(aim, pos))
    unew = normal_up([incoming["up_"+k] for k in "xyz"], direction)
    # 约 0.0001 度的容差吸收四元数与矩阵往返时的微小舍入。
    turned = math.dist(f, direction) > 2e-6 or math.dist(up, unew) > 2e-6
    out = {"frame": incoming["frame"]}
    oldlen = math.dist(row[1:4], row[4:7])
    for j, k in enumerate("xyz"):
        v = row[1+j] if p[j] == single(pos[j]) else pos[j]
        out[k] = v
        if turned:
            out["aim_"+k] = v + direction[j]*oldlen
            out["up_"+k] = unew[j]
        else:
            out["aim_"+k] = row[4+j] + (v-row[1+j])
            out["up_"+k] = row[10+j]
    out["lens"] = row[7] if single(incoming["lens"]) == single(row[7]) else incoming["lens"]
    distance = row[8] or math.hypot(*vector)
    out["focus"] = row[8] if math.isclose(incoming["focus"], distance, rel_tol=4e-7, abs_tol=1e-7) else incoming["focus"]
    return out
