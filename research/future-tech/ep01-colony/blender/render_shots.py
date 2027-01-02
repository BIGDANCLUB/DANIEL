"""blender -b -t 4 -P blender/render_shots.py -- --preview --res 640x360 --samples 8
   For headless hosts without audio, prefix the command with
   env SDL_AUDIODRIVER=dummy SDL_AUDIO_DRIVER=dummy ALSOFT_DRIVERS=null
   blender -b -t 4 -P blender/render_shots.py -- --shot A01 --fps 12 --res 1280x720 --samples 24
   blender -b -t 4 -P blender/render_shots.py -- --gpu --denoise --part 1/4
Run python3 blender/shots.py after all previews for the storyboard and contact sheets.
Use --force when changing settings on an existing output tree.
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
p.add_argument('--gpu', action='store_true', help='Try OptiX, CUDA, then CPU')
p.add_argument('--denoise', action=argparse.BooleanOptionalAction, default=True)
p.add_argument('--preview', action='store_true')
p.add_argument('--part', default='1/1')
p.add_argument('--force', action='store_true')
p.add_argument('--test', action='store_true', help='Use a separate output tree for checks')
p.add_argument('--ends', action='store_true', help='Check first and last frames only in test tree')
args = p.parse_args(sys.argv[sys.argv.index('--') + 1 :] if '--' in sys.argv else [])
k, n = map(int, args.part.split('/'))
w, h = map(int, args.res.lower().split('x'))
if not 1 <= k <= n or min(w, h, args.fps, args.samples) < 1:
    p.error('expected 1 <= k <= n and positive settings')
root = OUT / 'tests' if args.test or args.ends else OUT


def choose_device():
    if args.gpu:
        pref = bpy.context.preferences.addons['cycles'].preferences
        for backend in ('OPTIX', 'CUDA'):
            try:
                pref.compute_device_type = backend
                pref.refresh_devices()
                devices = [d for d in pref.devices if d.type == backend]
                if devices:
                    for d in pref.devices:
                        d.use = d.type == backend
                    print(backend, ', '.join(d.name for d in devices), flush=True)
                    return 'GPU'
            except (RuntimeError, TypeError, ValueError) as err:
                print(backend, err)
    print('Cycles CPU', flush=True)
    return 'CPU'


device = choose_device()
index = 0
for shot in SHOTS:
    if args.shot and shot.id not in args.shot:
        continue
    length = shot.frames(args.fps)
    ready = False
    preview = args.preview and not args.ends
    frames = [length // 2] if preview else [0, length - 1] if args.ends else range(length)
    for i in frames:
        index += 1
        if (index - 1) % n != k - 1:
            continue
        path = (
            root / 'shot_previews' / (shot.id + '.png')
            if preview
            else root / 'frames' / shot.id / f'{i + 1:04}.png'
        )
        if path.exists() and path.stat().st_size and not args.force:
            continue
        path.parent.mkdir(exist_ok=True, parents=True)
        if not ready:
            scene, animate = build_all.build(shot)
            scene.render.fps = args.fps
            scene.frame_end = length
            scene.render.resolution_x, scene.render.resolution_y = w, h
            scene.cycles.samples = args.samples
            scene.cycles.use_denoising = args.denoise
            scene.cycles.device = device
            ready = True
        scene.frame_set(i + 1)
        animate(i / max(1, length - 1))
        tmp = path.with_name(f'.{path.stem}.{os.getpid()}.png')
        scene.render.filepath = str(tmp)
        start = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        elapsed = time.perf_counter() - start
        tmp.replace(path)
        print(f'RENDER {shot.id} {i + 1}/{length} {elapsed:.3f}s', flush=True)
        if sys.platform.startswith('linux') and shot.scene == 'estuary':
            import resource
            print('Process peak RSS %.1f MiB' % (resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), flush=True)
        if preview:
            stats = root / 'timings'
            stats.mkdir(exist_ok=True)
            (stats / (shot.id + '.json')).write_text(
                json.dumps(
                    dict(
                        seconds=elapsed,
                        fps=args.fps,
                        res=args.res,
                        samples=args.samples,
                        frame=i + 1,
                        frames=length,
                    )
                )
            )
