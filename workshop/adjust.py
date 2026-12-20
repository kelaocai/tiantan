"""在镜内取一个区间微调焦距、位置、曝光。给改动的通道烘焙原值，保持区间外的样点。"""
from dataclasses import replace
import math
from .project import CHANNELS, digest, numeric, require, write
from .world import blocks


def adjust(shot, start, end, lens=0., offset=(0.,0.,0.), stops=0., ramp=4):
    require(0 <= start < end <= shot.frames, "镜内区间超出当前镜头范围")
    require(ramp >= 0 and all(map(numeric,(lens,*offset,stops))), "缓入缓出长度或偏移无效")
    require(abs(stops)<=8, "曝光调整范围为正负 8 档")
    shifts={}
    if lens:
        shifts["lens"]=lens
    for name,value in zip("xyz",offset):
        if value:
            shifts[name]=shifts["aim_"+name]=value
    if stops:
        shifts["exposure"]=stops
    require(shifts, "须给出一项非零的焦距、平移或曝光增量")
    nodes={r["frame"]:dict(r) for r in shot.scene["camera"]}
    rows=shot.rows()
    for j,row in enumerate(rows):
        values=nodes.setdefault(j,dict(frame=j))
        w=0.
        if start<=j<end:
            distance=min(j-start+1,end-j)
            w=.5-.5*math.cos(math.pi*min(1.,distance/min(ramp,(end-start+1)//2))) if ramp else 1.
        for field,amount in shifts.items():
            base=row[CHANNELS.index(field)]
            values[field]=base*2**(w*amount) if field=="exposure" else base+w*amount
    return replace(shot,scene=dict(shot.scene,camera=[nodes[i] for i in range(shot.frames)]))


def review(doc, shot, updated, apply=False):
    updated.validate(doc.refs)
    before, after=blocks(shot.rows()),blocks(updated.rows())
    print(shot.key, "涉及秒段", [j for j,(a,b) in enumerate(zip(before,after)) if a!=b])
    if before==after:
        print("机位没有变化，保留原始参数。")
        return
    if apply:
        backup=doc.root/"local"/"history"/shot.key/(digest(shot.scene)+".json")
        if not backup.exists():
            write(backup, shot.scene)
        write(shot.path/"scene.json",updated.scene)
        print("旧机位可从以下位置恢复", backup)
    else:
        print("仅预览。加 --apply 后写入本镜的 scene.json。")
