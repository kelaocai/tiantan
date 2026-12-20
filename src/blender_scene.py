"""由几何母版生成 Blender 场景。物件、灯光、过场用原生关键帧，无驱动器，无运行时脚本。"""
from pathlib import Path
import json,sys,math,os,collections,time
import bpy
import numpy as np
from mathutils import Matrix,Vector,Quaternion
from math import pi,sin,cos,atan2
ROOT=Path(__file__).resolve().parent.parent
BUILD=ROOT/'build'
sys.path.insert(0,str(ROOT/'src'))
from retime import visibility,edges,keys_for
FPS=24
t0=time.time()
def note(*s):
    print('〔%6.1fs〕'%(time.time()-t0),*s,flush=True)
def read(filename):
    return json.loads((BUILD/filename).read_text())
def linearlight(rgb):
    return [c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in rgb]
def v3(M):
    return Matrix((M[:4],M[4:8],M[8:12],(0.,0.,0.,1.)))
def continuous(q,prev):
    if prev is not None and q.dot(prev)<0:q.negate()
    return q
def four(xs):
    return (*xs,1.)
def camera_axes(row):
    P=Vector(row[1:4]);D=Vector(row[4:7])-P
    f=D.normalized();r=f.cross(Vector(row[10:13])).normalized();u=r.cross(f)
    return P,Matrix((r,u,-f)).transposed().to_quaternion(),D.length
def mapped(title):
    if title.startswith(('天坛','坛域','地景','远景','终景','廊院','长廊','丹陛桥','神厨')):return '08　坛域与轴线'
    if title.startswith(('天地坛','大祀殿')):return '01　永乐 · 天地坛'
    if title.startswith('圜丘'):return '02　圜丘坛'
    if title.startswith('皇穹'):return '03　皇穹宇'
    if title.startswith('祈谷坛'):return '04　祈谷坛'
    if title.startswith(('光绪','大享殿')):return '05　大享殿与火后遗址'
    if title.startswith('工地'):return '07　营造现场'
    if title.startswith(('祈年殿 · 藻井','祈年殿 · 宝顶','祈年殿 · 匾额','祈年殿 · 彩画')):return '09　祈年殿 · 细部'
    return '06　祈年殿 · 木作与瓦作'
def group(title):
    if title in groups:return groups[title]
    root=mapped(title)
    c=bpy.data.collections.new(title)
    if root not in groups:
        h=groups[root]=bpy.data.collections.new(root);scene.collection.children.link(h)
    groups[root].children.link(c);groups[title]=c
    return c

class Action:
    """用独立 F-Curve 保存动画，只为发生变化的通道写入关键帧。"""
    def __init__(self,id):self.id=id;self.bag=None
    def get(self):
        if self.bag is None:
            obj=self.id
            act=bpy.data.actions.new(obj.name+' · 关键帧')
            slot=act.slots.new(id_type=obj.id_type,name=obj.name)
            anim=obj.animation_data_create()
            anim.action=act;anim.action_slot=slot
            self.bag=act.layers.new('时间').strips.new(type='KEYFRAME').channelbags.new(slot)
        return self.bag
    def curve(self,path,index,times,values,smooth='LINEAR'):
        keys={round(float(t),5):float(v) for t,v in zip(times,values)}
        if len(keys)<2 or max(keys.values())-min(keys.values())<.0000006:return
        rows=sorted(keys.items())
        curve=self.get().fcurves.new(data_path=path,index=index)
        curve.keyframe_points.add(len(rows))
        curve.keyframe_points.foreach_set('co',[q for pair in rows for q in pair])
        for i,k in enumerate(curve.keyframe_points):
            k.interpolation=smooth
            if smooth=='BEZIER':
                x,y=rows[i];dt0=x-rows[i-1][0] if i else 1;dt1=rows[i+1][0]-x if i+1<len(rows) else 1
                k.handle_left_type='FREE';k.handle_right_type='FREE'
                k.handle_left=(x-dt0/3,y);k.handle_right=(x+dt1/3,y)
        curve.update_autoflags(self.id);curve.update()
    def vector(self,name,times,values,smooth='LINEAR'):
        data=list(values);setattr(self.id,name,data[0])
        for i,seq in enumerate(zip(*data)):self.curve(name,i,times,seq,smooth)
    def scalar(self,name,times,vals,smooth='LINEAR'):
        data=list(vals);setattr(self.id,name,data[0]);self.curve(name,0,times,data,smooth)
    def life(self,live):
        hit=edges(live)
        vals=np.logical_not(live[hit]).tolist()
        for channel in ('hide_viewport','hide_render'):
            self.scalar(channel,hit+1,vals,'CONSTANT')
    def tr(self,M,keys,sm,live,custom=None):
        o=self.id;o.rotation_mode='QUATERNION'
        frames,pose=custom if custom is not None else keys_for(clock,live,keys,sm)
        if frames is None or len(frames)<2:
            o.matrix_world=v3(pose[0] if pose is not None else keys[0][1:] if keys else M)
            return
        frames=frames+1
        # 绝大多数石件和瓦件沿直线落位，朝向和缩放恒定。钢索、滑车等另分解。
        if np.all(pose[:,(0,1,2,4,5,6,8,9,10)]==pose[0,(0,1,2,4,5,6,8,9,10)]):
            o.matrix_world=v3(pose[0])
            self.vector('location',frames,pose[:,(3,7,11)])
            return
        seq=[];quat=None
        for a in pose:
            v,q,z=v3(a).decompose()
            quat=continuous(q,quat);seq.append((v,quat,z))
        for key,arr in zip(('location','rotation_quaternion','scale'),zip(*seq)):
            self.vector(key,frames,arr)
def packed(path):
    path=Path(path)
    if path.name not in pics:
        m=bpy.data.images.load(str(path),check_existing=True)
        m.pack()
        m.filepath='//textures/'+path.name
        pics[path.name]=m
    return pics[path.name]
def newnode(nodes,kind,x,y,name=None):
    n=nodes.new(kind);n.location=(x,y)
    if name:n.label=name
    return n
def color_mix(tree,mode,x,y,f=1.):
    a=newnode(tree.nodes,'ShaderNodeMixRGB',x,y)
    a.blend_type=mode;a.inputs[0].default_value=f
    return a
def material(row):
    title,rgb,rough,metal,key,bump,shine,sp=row
    ma=bpy.data.materials.new(title);ma.use_nodes=True
    tree=ma.node_tree;nodes=tree.nodes;wire=tree.links.new
    out=nodes.get('Material Output');out.location=(520,220)
    sd=nodes.get('Principled BSDF');sd.location=(120,210)
    sd.inputs['Roughness'].default_value=rough;sd.inputs['Metallic'].default_value=metal
    c=linearlight(rgb);base=four(c)
    im=newnode(nodes,'ShaderNodeTexImage',-1050,220,'手绘纹样与材质')
    im.image=packed(BUILD/'textures'/(key+'.png'))
    swatch=linearlight(tuple(v/255 for v in {'beam':(30,97,114),'panel':(26,109,117),'dragonpost':(182,56,26),'coffer':(62,118,104),'ceiling':(24,68,108),'tablet':(23,51,126),'ds':(34,59,121),'dx':(24,52,124),'hq':(32,59,131),'window':(85,42,36),'gong':(32,96,127)}[key])) if key in ('beam','panel','dragonpost','coffer','ceiling','tablet','ds','dx','hq','window','gong') else c
    # 工作台视口也区分设色。使用纹理平均色，几何金饰沿用金色材质。
    if key.startswith('hx') or key in ('cloudpost','cliff','rimwood','cscroll','deepflower'):
        swatch=linearlight((.137,.288,.374) if key.startswith('hx') else (.431,.129,.088))
    ma.diffuse_color=four(swatch);ma.roughness=rough;ma.metallic=metal
    mul=color_mix(tree,'MULTIPLY',-750,260);mul.inputs[2].default_value=base;wire(im.outputs['Color'],mul.inputs[1])
    attr=newnode(nodes,'ShaderNodeAttribute',-728,-25,'明暗变化');attr.attribute_name='Tone'
    tint=color_mix(tree,'MULTIPLY',-465,225);wire(mul.outputs[0],tint.inputs[1]);wire(attr.outputs['Fac'],tint.inputs[2])
    obj=newnode(nodes,'ShaderNodeObjectInfo',-465,-64)
    m3=color_mix(tree,'MULTIPLY',-191,202)
    wire(tint.outputs[0],m3.inputs[1]);wire(obj.outputs['Color'],m3.inputs[2]);wire(m3.outputs[0],sd.inputs['Base Color'])
    if shine>0:
        wire(m3.outputs[0],sd.inputs['Emission Color']);sd.inputs['Emission Strength'].default_value=shine
    if sp==10:
        # 分离彩枋上的金线和蓝绿底色，使金饰在掠射光下高光更集中。
        ch=newnode(nodes,'ShaderNodeSeparateColor',-544,-386,'彩画 · 红色通道')
        wire(im.outputs['Color'],ch.inputs[0])
        step=newnode(nodes,'ShaderNodeMapRange',-277,-431,'金线遮罩')
        step.interpolation_type='SMOOTHSTEP'
        step.inputs['From Min'].default_value=.119;step.inputs['From Max'].default_value=.56
        step.inputs['To Min'].default_value=.021;step.inputs['To Max'].default_value=.64
        wire(ch.outputs[0],step.inputs['Value']);wire(step.outputs[0],sd.inputs['Metallic'])
        rougher=newnode(nodes,'ShaderNodeMath',-24,-405,'漆面与金线');rougher.operation='MULTIPLY_ADD'
        rougher.inputs[1].default_value=-.327;rougher.inputs[2].default_value=.567
        wire(step.outputs[0],rougher.inputs[0]);wire(rougher.outputs[0],sd.inputs['Roughness'])
    if sp==2:
        cut=newnode(nodes,'ShaderNodeMath',-168,-367);cut.operation='GREATER_THAN';cut.inputs[1].default_value=.106
        wire(im.outputs[0],cut.inputs[0]);wire(cut.outputs[0],sd.inputs['Alpha'])
    elif bump>.061:
        height=newnode(nodes,'ShaderNodeBump',-190,-258)
        height.inputs['Strength'].default_value=min(.44,bump*.31)
        height.inputs['Distance'].default_value=min(.012,bump*.020)
        wire(im.outputs['Color'],height.inputs['Height']);wire(height.outputs['Normal'],sd.inputs['Normal'])
    return ma
def mesh_table():
    ms=[]
    with (BUILD/'scene.bin').open('rb') as stream:
        for i,record in enumerate(geo['meshes']):
            name,n,l,c,r=record;polyn=l//3
            ar=np.fromfile(stream,dtype='<f4',count=n*10).reshape(-1,10)
            face=np.fromfile(stream,dtype='<i4',count=l)
            m=bpy.data.meshes.new(name)
            m.vertices.add(n);m.loops.add(l);m.polygons.add(polyn)
            m.vertices.foreach_set('co',ar[:,:3].copy().ravel())
            m.loops.foreach_set('vertex_index',face)
            m.polygons.foreach_set('loop_start',np.arange(0,l,3,dtype='i'))
            m.update(calc_edges=True)
            ids,rev=np.unique(ar[face[::3],8].astype('i'),return_inverse=True)
            for j in ids:m.materials.append(mats[j])
            m.polygons.foreach_set('material_index',rev.astype('i'))
            m.polygons.foreach_set('use_smooth',np.ones(polyn,dtype=bool))
            m.uv_layers.new(name='纹理').uv.foreach_set('vector',ar[face,6:8].astype('f').ravel())
            att=m.attributes.new(name='Tone',type='FLOAT',domain='POINT')
            att.data.foreach_set('value',ar[:,9].copy())
            normal=ar[:,3:6].copy()
            d=np.linalg.norm(normal,axis=1)
            normal/=np.maximum(1e-10,d[:,None])
            normal[d<1e-9]=[0,0,1]
            m.normals_split_custom_set_from_vertices(normal.tolist())
            m.update()
            ms.append(m)
            if i%200==0:note('几何',i,len(geo['meshes']))
        assert stream.read(1)==b''
    return ms

def assemble():
    from components import addresses
    from part_edits import windows,animation
    keys_locked=list(addresses(geo['items']))
    changes=windows(tl,read('edits.json'),keys_locked)
    assert len(set(keys_locked))==len(keys_locked)
    for i,(idx,name,grp,M,life,keys,sm,light,lod) in enumerate(geo['items']):
        m=meshes[idx]
        o=bpy.data.objects.new(name,m);group(grp).objects.link(o)
        o.color=(light,light,light,1.)
        act=Action(o)
        if i in changes:
            live,custom=animation(clock,geo['items'][i],changes[i])
        else:
            live,custom=visibility(clock,life),None
        act.tr(M,keys,sm,live,custom)
        act.life(live)
        o['构件ID']=keys_locked[i]
        o['原型编号']=idx+1
        o['构件编号']=i+1
        if lod:o['影片细节显示距离']=float(lod)
        if i%3600==0:note('装配',i,len(geo['items']))
def environment():
    # 四套天空内嵌在文件中，按镜头切换。阴晴与太阳也有原生关键帧。
    world=bpy.data.worlds.new('北京 · 四时天光');world.use_nodes=True;scene.world=world
    tree=world.node_tree;nd=tree.nodes;nd.clear();wire=tree.links.new
    t=newnode(nd,'ShaderNodeTexCoord',-1540,300)
    mp=newnode(nd,'ShaderNodeMapping',-1300,295);wire(t.outputs['Generated'],mp.inputs[0])
    act=Action(tree);times=list(range(1,len(cams)+1))
    rot=mp.inputs['Rotation'];rot.default_value[2]=(.25-cams[0][24])*2*pi
    act.curve(rot.path_from_id('default_value'),2,times,[(.25-row[24])*2*pi for row in cams])
    sources=['morning','clear','dusk','noon']
    for i,hdr in enumerate(sources):
        im=newnode(nd,'ShaderNodeTexEnvironment',-990,700-i*394,hdr.split('_')[0])
        im.image=packed(BUILD/'skies'/(hdr+'.hdr'))
        wire(mp.outputs[0],im.inputs['Vector'])
        if i==0:prev=im.outputs[0]
        else:
            blend=color_mix(tree,'MIX',-685+((i-1)*225),500-i*163)
            control=blend.inputs[0];switch=[int(row[23]==i) for row in cams]
            control.default_value=switch[0]
            act.curve(control.path_from_id('default_value'),0,times,switch,'CONSTANT')
            wire(prev,blend.inputs[1]);wire(im.outputs['Color'],blend.inputs[2]);prev=blend.outputs[0]
    strength=newnode(nd,'ShaderNodeValue',-228,-211,'天空亮度')
    coef=[.89,1.37,.59,2.65]
    vals=[coef[int(a[23])]*a[25]*max(.078,1-a[27])**1.6*(1+8*a[28]) for a in cams]
    strength.outputs[0].default_value=vals[0];act.curve(strength.outputs[0].path_from_id('default_value'),0,times,vals)
    ray=newnode(nd,'ShaderNodeLightPath',-227,-382)
    ambient=newnode(nd,'ShaderNodeMath',65,-321);ambient.operation='MULTIPLY_ADD'
    ambient.inputs[1].default_value=.584;ambient.inputs[2].default_value=.416
    wire(ray.outputs['Is Camera Ray'],ambient.inputs[0])
    prod=newnode(nd,'ShaderNodeMath',296,-136);prod.operation='MULTIPLY'
    wire(strength.outputs[0],prod.inputs[0]);wire(ambient.outputs[0],prod.inputs[1])
    bg=newnode(nd,'ShaderNodeBackground',508,204);wire(prev,bg.inputs['Color']);wire(prod.outputs[0],bg.inputs['Strength'])
    wire(bg.outputs[0],newnode(nd,'ShaderNodeOutputWorld',745,249).inputs[0])
    dat=bpy.data.lights.new('日光 · 日照时序','SUN');dat.angle=.0118
    sol=bpy.data.objects.new('日光',dat);rig.objects.link(sol);sol.rotation_mode='QUATERNION';sol.location=(24,-73,77)
    seq=[];cols=[];intensity=[];q=None
    for a in cams:
        v=Vector(a[14:17])
        q=continuous(v.to_track_quat('Z','Y'),q);seq.append(q)
        energy=max(a[17:20]);cols.append([v/energy for v in a[17:20]])
        intensity.append(pi*(energy*.91+a[28]*4.1))
    Action(sol).vector('rotation_quaternion',times,seq)
    s=Action(dat);s.vector('color',times,cols);s.scalar('energy',times,intensity)
    from studiolights import animate
    animate(rig,Action,cams)
def shot_cameras():
    seq=[]
    for j,(mark,title,era) in enumerate(zip(tl['cuts'],tl['titles'],tl['ages'])):
        a,b=mark*FPS,tl['cuts'][j+1]*FPS
        cue='%02d  %s · %s'%(j+1,era,title)
        dat=bpy.data.cameras.new(cue)
        dat.sensor_width=36;dat.sensor_fit='HORIZONTAL';dat.clip_start=.0625;dat.clip_end=4300
        dat.passepartout_alpha=1;dat.display_size=.69;dat.dof.use_dof=True
        dat.dof.aperture_blades=8
        o=bpy.data.objects.new(cue,dat);rig.objects.link(o)
        o.rotation_mode='QUATERNION'
        times=range(a+1,b+1)
        xyz=[];qseq=[];lenses=[];fd=[];aps=[]
        q=None
        for row in cams[a:b]:
            p,q1,distance=camera_axes(row);q=continuous(q1,q)
            xyz.append(p);qseq.append(q);lenses.append(row[7])
            fd.append(row[8] or distance);aps.append(max(.9,row[7]*row[7]/max(.01,37.5*row[9])) if row[9] else 256.)
        ac=Action(o);ac.vector('location',times,xyz);ac.vector('rotation_quaternion',times,qseq)
        ad=Action(dat);ad.scalar('lens',times,lenses)
        for pname,vals in [('focus_distance',fd),('aperture_fstop',aps)]:
            setattr(dat.dof,pname,vals[0]);ad.curve('dof.'+pname,0,times,vals)
        mk=scene.timeline_markers.new(cue,frame=a+1);mk.camera=o
        o['镜头号']=j+1;o['首帧']=a+1;o['末帧']=b;o['年代']=str(era)
        o['镜头ID']=tl['ids'][j]
        o['工程目录']='shots/'+tl['ids'][j]+'/'
        o['资料索引']=' '.join(tl['sources'][j])
        o['构造校注']=tl['notes'][j]
        o['旁白']=tl['lines'][j]
        seq.append(o)
    return seq
def settings():
    scene.name='天坛营造记 · 木石与天光';scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1.
    scene.render.engine='CYCLES';scene.cycles.samples=56;scene.cycles.use_denoising=True
    scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2
    scene.cycles.transparent_max_bounces=6
    scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.039
    scene.render.fps=24;scene.render.fps_base=1.;scene.render.resolution_x=3840;scene.render.resolution_y=2160
    scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
    scene.frame_start=1;scene.frame_end=14400;scene.sync_mode='FRAME_DROP';scene.render.filepath='//renders/天坛_'
    scene.view_settings.view_transform='AgX'
    try:scene.view_settings.look='AgX - Medium High Contrast'
    except TypeError:pass
    scene.view_settings.exposure=.125
    scene.render.film_transparent=False
    scene.render.use_motion_blur=True;scene.render.motion_blur_shutter=.415
    if hasattr(scene.cycles,'motion_blur_position'):scene.cycles.motion_blur_position='START'
def author_notes():
    memo=bpy.data.texts.new('请先读我 · 工程索引')
    body=['天坛营造记','', '单位为米。北坛祈年殿中心为平面坐标原点，X 轴向东，Y 轴向北。','帧率 24 fps。帧 1 对应 00:00:00。数字键盘 0 切换相机，拖动底部时间线可跨越朝代。','场景含 91 个带机位的标记，14400 帧，10 分钟。打开时停在第 89 镜的落成全景。','选择相机可以查看旁白、资料索引与构造注记。更改共用网格会影响同一原型的所有实例。','查看材质时建议用渲染预览，也可以先保存副本并将分辨率百分比改为 25。','影片和此场景使用同一批网格、纹理、时序和镜头数据。影片由离线 Metal 程序渲染。','本工程使用 Cycles 和原生光照。雨、火焰、星轨、图解、字幕和声音由独立程序合成。','第 70、71 镜保留三维机位。档案照片、匾额字样和声音由使用者自备。','动画随影片分段放慢或加快，05 组为拆殿及火后遗址。详见 sources.json 和各镜的 shot.json。','','镜头　起止帧　　　年代　　　　 内容']
    body.insert(1,'每个摄影机的自定义属性包含起止帧、镜头ID和相对目录。每件构件带有可检索的构件ID。')
    body.insert(2,'在时间线上切换到一镜，按这台相机的首帧和末帧设置预览范围即可单独复看。不要整体挪动构件动画。')
    body+=[f'{i+1:02}  {tl["ids"][i]:14}  {24*a+1:04}—{24*b:04}　 {age}　 {name}' for i,(a,b,age,name) in enumerate(zip(tl['cuts'],tl['cuts'][1:],tl['ages'],tl['titles']))]
    memo.write('\n'.join(body))
    scene['镜头表']='project.json'
    scene['镜头来源']='shots/<镜头ID>/camera.csv'
    scene['复原范围']='明永乐至今日，天坛主要祭祀建筑的变迁与营造工序推演'
    scene['关键约定']='1 米／Blender 单位，24 帧／秒，起始帧 1。F12 使用 Cycles，特效和声音见成片。'
def view():
    scene.camera=shots[88];scene.frame_set(13970)
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                s=a.spaces.active;s.clip_start=.061;s.clip_end=4300
                s.overlay.show_overlays=False;s.show_gizmo=False
                s.shading.type='SOLID';s.shading.light='STUDIO';s.shading.color_type='MATERIAL'
                s.shading.show_cavity=True;s.shading.cavity_type='WORLD';s.shading.curvature_ridge_factor=1.23
                s.shading.background_type='VIEWPORT';s.shading.background_color=(.23,.319,.467)
                s.region_3d.view_distance=78;s.region_3d.view_location=(0.,0.,15.)
                s.region_3d.view_rotation=scene.camera.rotation_quaternion.copy()
                s.region_3d.view_perspective='CAMERA';s.region_3d.view_camera_zoom=7.2
            elif a.type=='TEXT_EDITOR':
                a.spaces.active.text=bpy.data.texts.get('请先读我 · 工程索引')
if __name__=='__main__':
    dst=Path(sys.argv[sys.argv.index('--')+1]).resolve() if '--' in sys.argv else ROOT/'天坛营造记·木石与天光.blend'
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene;settings();note('载入场景原型')
    geo=read('scene.json');cams=read('cameras.json');tl=read('timeline.json')
    clock=np.asarray(cams,dtype='f')[:,0].copy()
    assert len(clock)==14400 and len(tl['titles'])==91
    groups={};pics={}
    rig=bpy.data.collections.new('00　镜头与光照');scene.collection.children.link(rig)
    mats=[material(a) for a in geo['materials']];note('材质',len(mats))
    meshes=mesh_table();note('几何体',len(meshes))
    assemble();note('光照');environment();shots=shot_cameras()
    author_notes();view()
    note('写入',dst,len(scene.objects),'件')
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
    note('打包完成')
