"""Render the four camera views of 円筒の街 with Cycles on the CPU."""
import argparse
import sys
import time
from pathlib import Path
import bpy

SHOTS = ('ext_wide', 'ext_mirror', 'int_enter', 'int_ground')
p = argparse.ArgumentParser()
p.add_argument('--shots', nargs='+', choices=['all', *SHOTS], default=['all'])
p.add_argument('--samples', type=int, default=48)
p.add_argument('--percent', type=int, default=100, help='Preview resolution in percent')
p.add_argument('--dir', type=Path, default=Path(bpy.data.filepath).parent / 'blender_stills')
args = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
args.dir.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
scene.cycles.denoising_use_gpu = False
scene.render.resolution_percentage = args.percent
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.frame_set(1)
for name in SHOTS if 'all' in args.shots else args.shots:
    inside = name.startswith('int')
    for group in ('Interior','Exterior'):
        bpy.data.collections[group].hide_render = (group == 'Interior') != inside
    scene.camera = bpy.data.objects[name]
    scene.cycles.max_bounces = 1
    scene.render.filepath = str(args.dir.resolve() / (name + '.png'))
    start = time.perf_counter()
    print(f'Start {name} ({args.samples} samples)', flush=True)
    bpy.ops.render.render(write_still=True)
    print(f'{name}: {time.perf_counter()-start:.2f} s', flush=True)
