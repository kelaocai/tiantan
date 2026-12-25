"""Render a fixed-camera construction timelapse from the generated Blender scene."""
import bpy, json, time, re
from bisect import bisect_left
from pathlib import Path

root=Path(bpy.data.filepath).parent.parent
folder=root/'renders'/'祈年殿_营造延时帧'
folder.mkdir(exist_ok=True)
scene=bpy.context.scene
scene.frame_set(13955)
reference=next(o for o in bpy.data.objects if o.type=='CAMERA' and o.get('镜头号')==89)
fixed_data=bpy.data.cameras.new('营造延时 · 固定机位')
fixed_data.lens=reference.data.lens
fixed_data.sensor_width=reference.data.sensor_width
fixed_data.clip_end=4300
fixed_data.dof.use_dof=False
fixed=bpy.data.objects.new('营造延时 · 固定机位',fixed_data)
scene.collection.objects.link(fixed)
fixed.matrix_world=reference.matrix_world.copy()
for marker in scene.timeline_markers:marker.camera=None
scene.camera=fixed
# Construction is replayed under steady daylight instead of the documentary's fire/night lighting.
scene.world.node_tree.animation_data_clear()
for ob in bpy.data.objects:
    if ob.type=='LIGHT':
        ob.animation_data_clear()
        ob.data.animation_data_clear()
scene.render.engine='CYCLES'
scene.cycles.samples=6
scene.cycles.max_bounces=2
scene.cycles.use_denoising=True
scene.render.resolution_x=960
scene.render.resolution_y=540
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.film_transparent=False
scene.render.threads_mode='FIXED'
scene.render.threads=2
cameras=json.loads((root/'build'/'cameras.json').read_text())
clocks=[row[0] for row in cameras]
# Exclude the lightning/fire ruin which belongs to the preceding demolition sequence.
ruins=[ob for ob in bpy.data.objects if any(c.name=='光绪 · 雷火后' for c in ob.users_collection)]
posts=[]
for ob in bpy.data.objects:
    if ob.type=='MESH' and re.match(r'^(龙井柱|金柱|檐柱) \d+$',ob.name):
        posts.append(ob)
posts.sort(key=lambda x:(0 if x.name.startswith('龙井') else 1 if x.name.startswith('金柱') else 2,int(x.name.split()[-1])))
print('FOUND',len(posts),'columns',len(ruins),'ruins',flush=True)
progress=[69,69.2,69.4,69.6,69.8,70,70.3,70.6,70.9,71.2,71.5,71.8,72.1,72.4,72.7,73,73.3,73.6,
          73.8,74.5,75.5,76.5,77.5,78.5,79.5,80.5,81.5,82.5,83.5,
          84,84.8,85.5,86.3,87,87.7,88.3,88.9,89.5,90.1,90.7,91.3,91.9,92.5,93.2,94,95,96,98,100,103,107,111,120]
for n,clock in enumerate(progress):
    path=folder/f'{n:04d}.png'
    if path.is_file():
        print(f'EXIST {n+1}/{len(progress)} {clock}',flush=True)
        continue
    pos=bisect_left(clocks,clock)
    frame=min((max(pos-1,0),min(pos,len(clocks)-1)),key=lambda p:abs(clocks[p]-clock))+1
    scene.frame_set(frame)
    scene.camera=fixed
    for ruin in ruins:ruin.hide_render=True
    # The source timeline keeps the 28 main columns across historical eras.
    # For this single construction narrative, reveal them successively from a bare platform.
    for ordinal,ob in enumerate(posts):
        start=69.25+(ordinal/len(posts))*4.15
        if clock<start:
            ob.hide_render=True
        else:
            ob.hide_render=False
            phase=min(1,max(0,(clock-start)/.45))
            ob.location.z-=(1-phase)*min(6,ob.dimensions.z*.7)
    scene.cycles.samples=24 if n==len(progress)-1 else 6
    scene.render.filepath=str(path)
    now=time.monotonic()
    bpy.ops.render.render(write_still=True)
    print(f'FRAME {n+1}/{len(progress)} clock={clock:.2f} source={frame} seconds={time.monotonic()-now:.1f}',flush=True)
(folder/'timing.json').write_text(json.dumps({'clocks':progress,'source':'build/cameras.json','still_frame':13955},indent=1))
