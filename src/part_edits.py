"""构件改动仅应用于指定机位的时间窗。输入单位为米和工序时钟刻度。"""
from collections import defaultdict
from copy import deepcopy


def apply(item, change):
    it = deepcopy(item)
    if change.get("hide"):
        it[4] = []
        return it
    if "offset" in change:
        for matrix, start in [(it[3], 0)] + [(k, 1) for k in it[5]]:
            for index, amount in zip((3, 7, 11), change["offset"]):
                matrix[start+index] += amount
    if "delay" in change:
        delta = change["delay"]
        for life in it[4]:
            life[0] += delta
            if life[1] < 125:
                life[1] += delta
            if life[1] <= life[0]:
                raise ValueError(change["id"]+" 工序区间已为空")
        for knot in it[5]:
            knot[0] += delta
    return it


def windows(timeline, edits, identifiers):
    """返回以对象索引查找的窗口，使用 0 起计、出点右开。"""
    by_id = {uid: i for i, uid in enumerate(identifiers)}
    changes = defaultdict(list)
    for key, commands in edits.items():
        n = timeline["ids"].index(key)
        start, end = timeline["cuts"][n:n+2]
        for change in commands:
            changes[by_id[change["id"]]].append((start*24, end*24, change))
    return dict(changes)


def animation(clock, item, edits):
    """只为被局部修改的对象求一次完整时序，然后压缩静止关键帧。"""
    import numpy as np
    from retime import visibility, sample

    def poses(source, t):
        base, life, knots, soft = source[3:7]
        on = visibility(t, life)
        if len(knots) > 1:
            values = sample(np.float32(knots), t, soft)
        else:
            values = np.tile(np.float32(knots[0][1:] if knots else base), (len(t), 1))
        return on, values

    live, frames = poses(item, clock)
    for a, b, command in edits:
        live[a:b], frames[a:b] = poses(apply(item, command), clock[a:b])
    edge = np.any(frames[1:] != frames[:-1], axis=1) | (live[1:] != live[:-1])
    keep = np.flatnonzero((np.r_[True, edge] | np.r_[edge, True]) & live)
    return live, (keep, frames[keep]) if len(keep) else (None, None)
