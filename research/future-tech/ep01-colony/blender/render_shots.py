"""blender -b -t 4 -P blender/render_shots.py -- --preview
   For headless hosts without audio, prefix the command with
   env SDL_AUDIODRIVER=dummy SDL_AUDIO_DRIVER=dummy ALSOFT_DRIVERS=null
   blender -b -t 4 -P blender/render_shots.py -- --shot A1 --fps 12 --res 1280x720 --samples 24
   blender -b -t 4 -P blender/render_shots.py -- --part 1/4
Parts are one-based, interleaved across frames (across shots for previews).
"""
import argparse
import json
import os
from pathlib import Path
import sys
import time
import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from shots import SHOTS, OUT
import build_all

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--shot', nargs='+', choices=[s.id for s in SHOTS])
p.add_argument('--fps', type=int, default=12)
p.add_argument('--res', default='1280x720')
p.add_argument('--samples', type=int, default=24)
p.add_argument('--preview', action='store_true')
p.add_argument('--part', default='1/1')
p.add_argument('--force', action='store_true')
p.add_argument('--test', action='store_true', help='Use a separate output tree for checks')
p.add_argument('--ends', action='store_true', help='Check first and last frames only in test tree')
args = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
k, n = map(int, args.part.split('/'))
w, h = map(int, args.res.lower().split('x'))
if not 1 <= k <= n or min(w,h,args.fps,args.samples) < 1:
    p.error('expected 1 <= k <= n and positive settings')
root = OUT/'tests' if args.test or args.ends else OUT
index = 0
for shot in SHOTS:
    if args.shot and shot.id not in args.shot:
        continue
    length = shot.frames(args.fps)
    ready = False
    preview = args.preview and not args.ends
    frames = [length//2] if preview else [0,length-1] if args.ends else range(length)
    for i in frames:
        index += 1
        if (index-1)%n != k-1:
            continue
        path = (root/'shot_previews'/(shot.id+'.png') if preview else
                root/'frames'/shot.id/f'{i+1:04}.png')
        if path.exists() and path.stat().st_size and not args.force:
            continue
        path.parent.mkdir(exist_ok=True,parents=True)
        if not ready:
            scene, animate = build_all.build(shot)
            scene.render.fps = args.fps
            scene.frame_end = length
            scene.render.resolution_x, scene.render.resolution_y = w,h
            scene.cycles.samples = args.samples
            ready = True
        scene.frame_set(i+1)
        animate(i/max(1,length-1))
        tmp = path.with_name(f'.{path.stem}.{os.getpid()}.png')
        scene.render.filepath = str(tmp)
        start = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        elapsed = time.perf_counter()-start
        tmp.replace(path)
        print(f'RENDER {shot.id} {i+1}/{length} {elapsed:.3f}s',flush=True)
        if preview:
            stats = root/'timings'
            stats.mkdir(exist_ok=True)
            (stats/(shot.id+'.json')).write_text(json.dumps(dict(seconds=elapsed, fps=args.fps,
                res=args.res, samples=args.samples, frame=i+1, frames=length)))
