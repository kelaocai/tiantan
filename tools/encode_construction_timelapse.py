"""Turn Blender's construction snapshots into a short fixed-camera timelapse."""
import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def encode(frames, output, sound=None, seconds_per_frame=None, final_hold=2.8):
    timing=json.loads((frames/'timing.json').read_text())
    seconds_per_frame=seconds_per_frame if seconds_per_frame is not None else timing.get('seconds_per_frame',.4)
    images=[frames/f'{index:04d}.png' for index in range(len(timing['clocks']))]
    missing=[image for image in images if not image.is_file()]
    if missing:
        raise FileNotFoundError(f'Incomplete sequence: {len(missing)} frames missing, first {missing[0]}')
    signature=timing.get('fingerprint')
    if not signature or any(not image.with_suffix('.sha256').is_file()
                            or image.with_suffix('.sha256').read_text() != signature
                            for image in images):
        raise ValueError('Mixed or unverified frames; rerender the construction sequence')
    output.parent.mkdir(parents=True,exist_ok=True)
    playlist=frames/'concat.txt'
    lines=[]
    for index,image in enumerate(images):
        quoted=str(image.resolve()).replace("'","'\\''")
        lines.append(f"file '{quoted}'")
        lines.append(f'duration {final_hold if index==len(images)-1 else seconds_per_frame:.4f}')
    quoted=str(images[-1].resolve()).replace("'","'\\''")
    lines.append(f"file '{quoted}'")
    playlist.write_text('\n'.join(lines)+'\n')
    duration=(len(images)-1)*seconds_per_frame+final_hold
    command=['ffmpeg','-hide_banner','-y','-loglevel','warning','-safe','0','-f','concat','-i',str(playlist)]
    if sound:
        command+=['-i',str(sound),'-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','128k','-af',f'apad=pad_dur={duration}']
    else:
        command+=['-map','0:v:0']
    command+=['-vf','fps=24,format=yuv420p','-c:v','libx264','-preset','medium','-crf','18',
              '-movflags','+faststart','-t',f'{duration:.3f}','-r','24','-pix_fmt','yuv420p',
              str(output)]
    subprocess.run(command,check=True)
    print(f'{output} ({duration:.1f}s; {len(images)} construction states)',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--frames',type=Path,default=ROOT/'renders'/'祈年殿_营造延时帧')
    parser.add_argument('--output',type=Path,default=ROOT/'renders'/'祈年殿_从零营造延时.mp4')
    parser.add_argument('--sound',type=Path,help='Optional original ambience WAV')
    parser.add_argument('--seconds-per-frame',type=float,help='Override sequence pacing')
    args=parser.parse_args()
    encode(args.frames,args.output,args.sound,args.seconds_per_frame)
