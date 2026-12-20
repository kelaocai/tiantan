#!/usr/bin/env python3
"""在无外部素材的独立工作副本中重拍公开示例。默认只列计划。"""
from pathlib import Path
import argparse
import os
import shutil
import subprocess as sp
import sys
import tempfile

base = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base))
from workshop import world, media
from workshop.cache import Store
from workshop.project import Project, write, sha, require
from boards import make


def produce(apply=False):
    doc=Project()
    doc.validate()
    keys=("boards","dragon","bird")
    for key in keys:
        s=doc.get(key)
        print(s.key,s.frames,"帧")
    print("三维样例与",len(doc.ids),"张取景卡")
    if not apply:
        print("加 --apply 会重建共享场景、重拍三镜并更新 examples/ 目录。")
        return
    require(not (base/"local").exists(),"请用没有 local/ 的独立工作副本")
    require(not any(doc.get(k).scene["parts"] for k in doc.ids),"取景卡要求原镜位无独立构件补丁")
    world.build_world(doc,metal=True,force=True)
    target=base/"examples"
    target.mkdir(exist_ok=True)
    store=Store(doc,960,bare=True,deep=True)
    with tempfile.TemporaryDirectory(dir=base) as temp:
        root=Path(temp)
        plates=root/"plates"
        plates.mkdir()
        index={}
        for key in keys:
            take=store.produce(key,["plate"],True)[0]
            path=plates/(key+".mkv")
            sp.run([*media.FF,"-threads","2","-filter_threads","1","-i",str(take.path),
                    "-an","-sn","-map_metadata","-1","-pix_fmt","bgr24","-c:v","libx264rgb",
                    "-preset","slow","-g","24","-crf","19.25","-x264-params","min-keyint=24:scenecut=0:open-gop=0",
                    "-threads","3","-bitexact","-fflags","+bitexact",str(path)],check=True)
            info=media.verify(path,960,doc.get(key).frames,"plate")
            require(len(info["streams"])==1 and len(world.packets(path))==doc.get(key).frames,"样例不符合要求")
            index[key]=dict(sha256=sha(path),input=take.want)
        write(plates/"manifest.json",index)
        make(root/"stills",960)
        for group in ("plates","stills"):
            (target/group).mkdir(exist_ok=True)
            for file in (root/group).iterdir():
                os.replace(file,target/group/file.name)
    print("已生成。请查看全部画面，核对清单和来源后再决定纳入哪些文件。")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--apply",action="store_true")
    produce(p.parse_args().apply)
