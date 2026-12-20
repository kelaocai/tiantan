"""放映秒、动画时钟与注释使用同一张镜头表。帧号从零开始、出点右开。"""
from dataclasses import dataclass
from pathlib import Path
import re
from research import refs
ROOT=Path(__file__).resolve().parents[1]
FPS=24
@dataclass
class Shot:
    n:int
    begin:int
    sec:int
    base:int
    t0:float
    t1:float
    key:str
    name:str
    age:str
    line:str
    sources:list
    locate:str
    note:str
    tag:str
    @property
    def end(self):return self.begin+self.sec
    @property
    def frames(self):return self.sec*FPS
    @property
    def textsize(self):return len(re.sub('[^\u3000-\u9fff〇]', '',self.line.translate(str.maketrans('。《》、','    '))))
def read():
    import json
    def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
    data=[]
    for key in load('project.json')['shots']:
        d=load('shots/'+key+'/shot.json')
        data.append(Shot(d['slot'],d['anchor']//FPS,d['frames']//FPS,d['base'],*d['clock'],
                         d['id'],d['name'],d['era'],d['narration'],d['sources'],d['locate'],d['note'],d['tag']))
    return data
SHOTS=read()
SHOT={s.key:s for s in SHOTS}
assert len(SHOTS)==len(SHOT)
CUTS=[0]+[s.end for s in SHOTS];AGES=[s.age for s in SHOTS];TITLES=[s.name for s in SHOTS]
DURATION=CUTS[-1]; NF=FPS*DURATION
def stamp(sec):
    return '%02d:%02d'%(int(sec/60),int(sec%60))
