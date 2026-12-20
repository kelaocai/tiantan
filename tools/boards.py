#!/usr/bin/env python3
"""批量重拍每镜一张的无字分镜卡。默认写入 renders/stills/，不覆盖仓库示例。"""
import argparse
import os
from pathlib import Path
import shutil
import sys
import tempfile
import subprocess as sp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from workshop.project import Project, write, require, sha, digest
from workshop import world, media, paint

# 镜内选帧优先避开叠化与尚未落位的遮挡。
PICKS = {1:42,2:65,3:91,5:112,9:110,10:107,14:96,16:134,17:85,18:60,19:134,
         21:98,24:105,25:64,29:92,34:80,36:96,38:106,39:75,40:62,41:74,42:125,
         46:93,48:88,52:91,53:106,56:74,57:29,59:93,61:126,63:91,64:44,65:79,
         66:76,67:90,69:118,71:121,72:78,75:87,78:114,80:94,83:81,85:123,
         87:120,88:129,89:108,90:80,91:46}


def make(out, width):
    doc = Project()
    os.chdir(ROOT)
    directory = world.build_world(doc,metal=True)
    out.mkdir(exist_ok=True,parents=True)
    batches, index = {}, {}
    for n,key in enumerate(doc.ids,1):
        s = doc.get(key)
        require(not paint.layers(ROOT, s), f"{s.key} 有单镜彩样，请用 proof 单独取样")
        require(not s.scene["parts"], f"{s.key} 有独立构件变更，请用 proof 单独取样")
        frame = min(s.frames-2, PICKS.get(n, round(.562*s.frames)))
        grade = s.scene["grade"]
        rows = s.rows()[frame:frame+2]
        batches.setdefault(grade, []).append((s.key, rows))
        index[key] = dict(frame=frame, camera=digest(rows), grade=grade)
    with tempfile.TemporaryDirectory(dir=directory) as td:
        base = Path(td)
        for grade, entries in batches.items():
            request = base/"rows.json"
            write(request, [row for _, pair in entries for row in pair])
            render = [str(directory/"render"), str(width), str(width*9//16), "12", "1",
                      str(request.relative_to(directory)), str(len(entries)), "0", "2"]
            lut = media.table(grade,width)
            save = [*media.FF, "-f","rawvideo","-pixel_format","bgra","-video_size",f"{width}x{width*9//16}",
                    "-framerate","24","-i","pipe:0","-vf",lut,"-start_number","0","-q:v","3",
                    "-threads","2","-pix_fmt","yuvj444p","-map_metadata","-1",str(base/"%04d.jpg")]
            with sp.Popen(render,stdout=sp.PIPE) as proc:
                try:
                    sp.run(save,stdin=proc.stdout,check=True)
                finally:
                    proc.stdout.close()
                require(proc.wait()==0,"取样渲染失败")
            for j,(key,_) in enumerate(entries):
                file=base/f"{j:04d}.jpg"
                index[key]["sha256"]=sha(file)
                shutil.move(file,base/(key+".jpg"))
        for key in index:
            shutil.copyfile(base/(key+".jpg"),out/(key+".jpg"))
        write(out/"index.json", index)
    print(len(index), "张校样", out)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=ROOT/"renders"/"stills")
    parser.add_argument("-w","--width",choices=[640,960,1280,1920],type=int,default=960)
    opts=parser.parse_args()
    make(opts.out.resolve(),opts.width)
