"""从磁盘重新打开 .blend 后验证时间标记、机位、装配、对象显隐和贴图。"""
from pathlib import Path
import bpy,json,sys
from mathutils import Vector
import numpy as np
s=bpy.context.scene
root=Path(__file__).resolve().parent.parent;out=root/'qa';out.mkdir(exist_ok=True)
def read(x):return json.loads((root/'build'/x).read_text())
g=read('scene.json');cams=read('cameras.json');tl=read('timeline.json')
assert len(s.timeline_markers)==91
assert (s.frame_start,s.frame_end,s.render.fps)==(1,len(cams),24)
assert (s.render.resolution_x,s.render.resolution_y)==(3840,2160)
pics=[m for m in bpy.data.images if m.source=='FILE' and m.type=='IMAGE']
assert len(pics)>=44 and all(m.packed_file and m.packed_file.size>0 for m in pics)
print('复开检查',s.name,'物件',len(s.objects),'图像',len(pics),'镜头',len(s.timeline_markers),'曲线组',len(bpy.data.actions),flush=True)
ns={};ids=[]
for m,name,group,base,life,keys,sm,light,lod in g['items']:
    idx=ns.get(group,0);ns[group]=idx+1
    obj=bpy.data.collections[group].objects[idx]
    assert obj['构件编号']==len(ids)+1,(obj.name,name)
    ids.append(obj)
    for r in keys:r[0]=float(np.float32(r[0]))
sys.path.insert(0,str(root/'src'))
from components import addresses
assert [obj['构件ID'] for obj in ids]==list(addresses(g['items']))
from part_edits import windows,apply
changes=windows(tl,read('edits.json'),addresses(g['items']))
def TF(m):
    return np.array((m[3],m[7],m[11]))
def expected(K,b,sec,smooth):
    if not K:return TF(b)
    if sec<=K[0][0]:return TF(K[0][1:])
    for x,y in zip(K,K[1:]):
        if sec<=y[0]:
            a=(sec-x[0])/(y[0]-x[0]);a=a*a*(3-2*a) if smooth else a
            return TF(x[1:])*(1-a)+TF(y[1:])*a
    return TF(K[-1][1:])
saved=[]
# 除各镜首中末外，额外抽查宝顶、石作和换匾的过渡帧。
extra=[round(t*24) for t in (1.2,4.77,7.08,20.71,37.33,39.77,58.88,74.32,87.619,102.24,110.18,114.47,120.461,121.158,124.75,125.04,157.7,160.854,161.55,168.34,176.44,181.5,188.446,204.81,245.187,247.,248.153,249.81,267.331,269.72,283.252,288.045,288.79,292.927,308.448,310.561,316.773,332.793,347.996,348.554,348.983,350.35,351.437,353.12,354.445,356.169,363.315,369.831,373.562,376.272,389.229,396.256,402.25,404.15,405.91,407.16,412.53,418.644,428.525,431.139,432.651,438.517,455.46,455.557,458.113,461.66,469.124,479.96,483.65,487.241,510.12,516.37,527.98,535.99,544.582,558.343,563.862,571.72,574.455,582.04)]
for n,(a,b) in enumerate(zip(tl['cuts'],tl['cuts'][1:]),1):
    for j in sorted(set([a*24,(a+b)*12,b*24-1]+[j for j in extra if a*24<=j<b*24])):
        s.frame_set(j+1);cam=s.camera;row=cams[j]
        assert cam['镜头ID']==tl['ids'][n-1]
        for key,active in [('井心 · 侧上光',(62,63,64,65,66)),('藻井 · 下反光',(60,61,62,63,64,65,66,91)),('殿内 · 东南天光',(60,61,82,83,84,91))]:
            assert (bpy.data.lights[key].energy>.01)==(n in active),(n,key)
        if n!=39:assert bpy.data.lights['火光'].energy<.001
        if n not in (38,39,40,41):assert bpy.data.lights['雨夜天光'].energy<.001
        if n==39 and j==247*24:assert bpy.data.lights['火光'].energy>1000
        assert cam['镜头号']==n, (j,n,cam.name)
        assert np.allclose(cam.location,row[1:4],atol=.0004) and abs(cam.data.lens-row[7])<.0003
        ori=(cam.matrix_world.to_quaternion()@Vector((0,0,-1))).normalized()
        assert ori.dot((Vector(row[4:7])-cam.location).normalized())>.999998
        vis=0;worst=0.;errors=[];sec=float(np.float32(row[0]))
        for index,(o,it) in enumerate(zip(ids,g['items'])):
            changed=False
            if index in changes:
                for aa,bb,command in changes[index]:
                    if aa<=j<bb:
                        it=apply(it,command)
                        changed=True
                        break
            should=any(float(np.float32(u))<=sec<float(np.float32(v)) for u,v in it[4])
            if (not o.hide_render)!=should or (not o.hide_viewport)!=should:
                errors.append((o.name,sec,it[4],o.hide_viewport,o.hide_render));continue
            if not should:continue
            vis+=1
            if changed and not it[5] and np.linalg.norm(np.array(o.location[:])-TF(it[3]))>.004:
                errors.append((o.name,sec,'局部位置'))
            if it[5] and len(it[5])>=2:
                e=np.linalg.norm(np.array(o.location[:])-expected(it[5],it[3],sec,it[6]))
                worst=max(worst,e)
                if e>.004:errors.append((o.name,sec,e))
        if errors:print('异常',len(errors),errors[:3],flush=True)
        saved.append([j+1,cam.name,vis,len(errors),round(float(worst),7)])
    print(n,cam.name,vis,'可见，最大位移偏差',round(float(worst),6),flush=True)
(out/'blender_validation.json').write_text(json.dumps(dict(geometry=len(g['items']),images=len(pics),frames=saved),ensure_ascii=False,indent=1))
assert not sum(s[3] for s in saved)
print('全部关键节点通过',flush=True)
if '--stills' in sys.argv:
    s.cycles.device='CPU';s.cycles.samples=4;s.render.resolution_percentage=16;s.cycles.max_bounces=3;s.render.use_motion_blur=False
    for j in (13970,7033,9896,8473,11402,9228,9600,14328,1897,8712,12840):
        s.frame_set(j);s.render.filepath=str(root/'stills'/f'blender{j}.png')
        bpy.ops.render.render(write_still=True)
