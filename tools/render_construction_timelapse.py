"""Render a fixed-camera construction timelapse from the generated Blender scene."""
import argparse, bpy, hashlib, json, time, re, sys
from bisect import bisect_left
from pathlib import Path


def fingerprint(*paths):
    digest=hashlib.sha256()
    for path in paths:
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024*1024), b""):
                digest.update(block)
    return digest.hexdigest()


root=Path(bpy.data.filepath).parent.parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--profile',choices=('preview','high'),default='preview')
parser.add_argument('--device',choices=('cpu','gpu','auto'),help='High defaults to GPU; preview defaults to CPU')
parser.add_argument('--width',type=int,help='Output width in pixels; height is 9/16 of width')
parser.add_argument('--samples',type=int,help='Cycles samples per construction state')
parser.add_argument('--output',type=Path,help='Separate directory for generated frames')
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
density=4 if args.profile=='high' else 1
width=args.width or (1920 if args.profile=='high' else 960)
samples=args.samples or (48 if args.profile=='high' else 6)
if width<320 or width%16 or samples<1:
    parser.error('Width must be a multiple of 16 and >=320; samples must be >=1')
device=args.device or ('gpu' if args.profile=='high' else 'cpu')
folder=args.output or root/'renders'/('祈年殿_营造高清帧' if args.profile=='high' else '祈年殿_营造延时帧')
if not folder.is_absolute():folder=root/folder
folder.mkdir(parents=True,exist_ok=True)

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
scene.cycles.samples=samples
scene.cycles.max_bounces=4 if args.profile=='high' else 2
scene.cycles.use_denoising=True
scene.cycles.device='CPU'
if device!='cpu':
    preferences=bpy.context.preferences.addons['cycles'].preferences
    for backend in ('OPTIX','CUDA','HIP','METAL','ONEAPI'):
        try:
            preferences.compute_device_type=backend
            preferences.get_devices()
            available=[dev for dev in preferences.devices if dev.type==backend]
            if available:
                for dev in preferences.devices:dev.use=dev in available
                scene.cycles.device='GPU'
                print('GPU:',backend,', '.join(dev.name for dev in available),flush=True)
                break
        except (RuntimeError,TypeError,ValueError):
            continue
    else:
        if device=='gpu':raise RuntimeError('No compatible Cycles GPU; use --device cpu or enable GPU in Blender')
        print('No compatible Cycles GPU; using CPU',flush=True)
scene.render.resolution_x=width
scene.render.resolution_y=width*9//16
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.film_transparent=False
scene.render.threads_mode='FIXED' if args.profile=='preview' else 'AUTO'
if args.profile=='preview':scene.render.threads=2
cameras=json.loads((root/'build'/'cameras.json').read_text())
clocks=[row[0] for row in cameras]
# Exclude the lightning/fire ruin which belongs to the preceding demolition sequence.
ruins=[ob for ob in bpy.data.objects if any(c.name=='光绪 · 雷火后' for c in ob.users_collection)]
posts=[]
for ob in bpy.data.objects:
    if ob.type=='MESH' and re.match(r'^(龙井柱|金柱|檐柱) \d+$',ob.name):
        posts.append(ob)
print('FOUND',len(posts),'columns',len(ruins),'ruins',flush=True)
source_fingerprint=hashlib.sha256((fingerprint(Path(bpy.data.filepath),root/'build'/'cameras.json',Path(__file__))
                                   +json.dumps({'width':width,'samples':samples,'density':density,'device':device},sort_keys=True)).encode()).hexdigest()
timing_file=folder/'timing.json'
timing_file.unlink(missing_ok=True)
progress=[69,69.2,69.4,69.6,69.8,70,70.3,70.6,70.9,71.2,71.5,71.8,72.1,72.4,72.7,73,73.3,73.6,
          73.8,74.5,75.5,76.5,77.5,78.5,79.5,80.5,81.5,82.5,83.5,
          84,84.8,85.5,86.3,87,87.7,88.3,88.9,89.5,90.1,90.7,91.3,91.9,92.5,93.2,94,95,96,98,100,103,107,111,120]
steps=progress
progress=[round(a+(b-a)*step/density,6) for a,b in zip(steps,steps[1:]) for step in range(density)]+[steps[-1]]
seconds_per_frame=.4/density
print('RENDER',args.profile,len(progress),'states',width,'x',width*9//16,'samples',samples,flush=True)
for n,clock in enumerate(progress):
    path=folder/f'{n:04d}.png'
    stamp=path.with_suffix('.sha256')
    if path.is_file() and stamp.is_file() and stamp.read_text()==source_fingerprint:
        print(f'EXIST {n+1}/{len(progress)} {clock}',flush=True)
        continue
    pos=bisect_left(clocks,clock)
    frame=min((max(pos-1,0),min(pos,len(clocks)-1)),key=lambda p:abs(clocks[p]-clock))+1
    scene.frame_set(frame)
    scene.camera=fixed
    for ruin in ruins:ruin.hide_render=True
    # Column visibility and position use their original Guangxu animation.
    scene.cycles.samples=samples*4 if n==len(progress)-1 else samples
    scene.render.filepath=str(path)
    now=time.monotonic()
    bpy.ops.render.render(write_still=True)
    stamp.write_text(source_fingerprint)
    print(f'FRAME {n+1}/{len(progress)} clock={clock:.2f} source={frame} seconds={time.monotonic()-now:.1f}',flush=True)
timing_file.write_text(json.dumps({'clocks':progress,'source':'build/cameras.json','still_frame':13955,'fingerprint':source_fingerprint,'seconds_per_frame':seconds_per_frame,'width':width,'samples':samples},indent=1))
