"""Generate isolated, textured photographs of completed Hall interior mesh prototypes."""
import argparse, bpy, json, re, sys
from pathlib import Path
from mathutils import Vector

root=Path(bpy.data.filepath).parent.parent
if not bpy.data.filepath or not (root/"build"/"scene.json").exists():
    raise RuntimeError("Open the generated renders/tiantan.blend scene first")
parser=argparse.ArgumentParser()
parser.add_argument('--resolution',type=int,default=560)
parser.add_argument('--samples',type=int,default=12)
parser.add_argument('--indices',help='Comma-separated Blender 原型编号 values (1-based)')
parser.add_argument('--output',default='renders/component_catalog/prototypes')
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
out=root/args.output
out.mkdir(parents=True,exist_ok=True)
items=json.loads((root/'build'/'scene.json').read_text())['items']
groups=('龙井柱','金柱','檐柱','井口梁与环枋','四根井口梁','四根弧形梁',
        '八根童柱','内圈上枋','藻井','殿心','神台','隔扇 · 槛墙')
targets=[(i,it) for i,it in enumerate(items) if it[2].startswith('祈年殿 · ')
         and any(word in it[2] for word in groups)
         and any(a<=120<b for a,b in it[4])]
original={ob['原型编号']-1:ob.data for ob in bpy.data.objects
          if ob.type=='MESH' and '原型编号' in ob}
by_type={}
for _,it in targets:
    key=(it[2],re.sub(r'\s+\d{1,3}$','',it[1]))
    by_type.setdefault(key,it[0])
unique=sorted(set(by_type.values()))
if args.indices:
    selected={int(x)-1 for x in args.indices.split(',')}
    if not selected <= set(unique):raise ValueError(f"Unknown Blender prototype numbers: {sorted(x+1 for x in selected-set(unique))}")
    unique=[x for x in unique if x in selected]
scene=bpy.data.scenes.new('单件展柜 · 独立背景')
scene.render.engine='CYCLES';scene.cycles.samples=args.samples;scene.cycles.device='CPU'
scene.cycles.use_denoising=True;scene.render.threads_mode='FIXED';scene.render.threads=2
scene.render.resolution_x=args.resolution;scene.render.resolution_y=args.resolution
scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB';scene.render.film_transparent=False
scene.render.use_motion_blur=False
scene.view_settings.view_transform='AgX'
world=bpy.data.worlds.new('展柜漫反射');world.use_nodes=True
world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.46,.53,.57,1)
world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.85
scene.world=world
camera=bpy.data.cameras.new('单件正交摄影');camera.type='ORTHO'
cam=bpy.data.objects.new('单件正交摄影',camera);scene.collection.objects.link(cam);scene.camera=cam
component=bpy.data.objects.new('逐件展出',original[unique[0]])
scene.collection.objects.link(component)
for name,energy,size,vec in [('主光',1300,9,(-.9,-1.6,1.8)),('补光',850,11,(1.7,-.9,1.4)),('轮廓',1000,9,(.8,1.3,2.0))]:
    light=bpy.data.lights.new(name,'AREA');light.energy=energy;light.shape='DISK';light.size=size
    ob=bpy.data.objects.new(name,light);scene.collection.objects.link(ob)
    ob['方向']=vec
for n,index in enumerate(unique):
    path=out/f'{index:04d}.png'
    component.data=original[index]
    coords=[Vector(p) for p in component.bound_box]
    low=Vector([min(p[k] for p in coords) for k in range(3)])
    high=Vector([max(p[k] for p in coords) for k in range(3)])
    center=(low+high)*.5
    ext=high-low;longest=max(ext)
    component.location=-center
    # Ortho layout always uses local part axes; instances with a shared prototype
    # get one canonical image, while the manifest records their own scene poses.
    cam.location=Vector((longest*1.1,-longest*1.6,longest*.9))
    cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler()
    camera.ortho_scale=max(0.3,longest*1.62)
    camera.clip_end=max(100,longest*20)
    for light in (ob for ob in scene.objects if ob.type=='LIGHT'):
        v=Vector(light['方向']);light.location=v*max(2.0,longest*1.25)
        light.rotation_euler=(-light.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True,scene=scene.name)
    print(f'COMPONENT {n+1}/{len(unique)} mesh={index} {path.name}',flush=True)
