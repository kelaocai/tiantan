"""把明清工序推演映射到影片的整数格。
仿照 frame.mm 使用单精度比较显隐及样条时间，跨工序硬切时从目标工序取样。
"""
import numpy as np
def visibility(t,life):
    live=np.zeros(t.size,bool)
    for a,b in life:live|=(t>=np.float32(a)) & (t<np.float32(b))
    return live
def edges(live):
    return np.r_[0,np.flatnonzero(live[1:]!=live[:-1])+1]
def sample(values,frames,soft):
    # 与三维摄影用的矩阵插值一致。输出 3×4 的仿射变换。
    dates=values[:,0]
    k=np.searchsorted(dates,frames,'right').clip(1,len(dates)-1)
    a=values[k-1];b=values[k]
    v=((frames-a[:,0])/np.maximum(np.float32(.00000001),b[:,0]-a[:,0])).clip(0,1)
    if soft:v=v*v*(3-2*v)
    return a[:,1:]+(b[:,1:]-a[:,1:])*v[:,None]
def keys_for(t,live,keys,soft):
    if len(keys)<2:return None,None
    tr=np.asarray(keys,dtype=np.float32)
    dates=tr[:,0]
    # 仅保留可见区间两端、动段和跳接两端，静止期间不塞满无效关键帧。
    q0=np.maximum(0,np.searchsorted(dates,t,'right')-1)
    active=np.r_[np.any(tr[1:,1:]!=tr[:-1,1:],axis=1),False]
    motion=live & active[q0] & (t>=dates[0])
    new=(live[1:]!=live[:-1]) | (q0[1:]!=q0[:-1]) | (motion[1:]!=motion[:-1])
    selection=np.r_[True,new] | np.r_[new,True] | motion
    keep=np.flatnonzero(live & selection)
    if not len(keep):return None,None
    vals=sample(tr,t[keep],soft)
    if len(keep)>2:
        changes=np.any(vals[1:]!=vals[:-1],axis=1)
        sel=np.r_[True,changes] | np.r_[changes,True]
        keep=keep[sel];vals=vals[sel]
    return keep,vals
def spec():
    import json
    from story import ROOT,SHOTS,CUTS,TITLES,AGES
    B=ROOT/'build'
    d=dict(cuts=CUTS,titles=TITLES,ages=AGES,
           ids=[s.key for s in SHOTS],
           tags=[s.tag for s in SHOTS],sources=[s.sources for s in SHOTS],
           notes=[s.note for s in SHOTS],lines=[s.line for s in SHOTS])
    (B/'timeline.json').write_text(json.dumps(d,ensure_ascii=False,indent=1))
if __name__=='__main__':spec()
