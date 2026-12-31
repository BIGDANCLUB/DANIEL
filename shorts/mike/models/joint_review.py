"""Replay frozen BUS-001 transforms in a common studio for side-by-side inspection."""

import gallery
from gallery import *

J = ROOT / 'joints'
groups = {
    'stage1_mike': [73.0, 81.0, 83.0, 103.5],
    'stage2_emily': [99.5, 101.0, 103.5],
    'stage2_npc': [27.5, 57.5, 65.0, 79.8, 87.0, 92.5],
    'coat': [59.8, 90.0],
    'seated': [1.0, 20.5, 41.5, 46.0],
    'support': [62.5, 83.6],
}
# Portrait crop bounds as fractions of the height. Keep the lens and parallax.
bounds = {
    1.0: (0.24, 0.90),
    20.5: (0.08, 0.69),
    41.5: (0.11, 0.69),
    46.0: (0.27, 0.90),
    62.5: (0.19, 0.89),
    83.6: (0.16, 0.84),
    73.0: (0.21, 0.86),
    81.0: (0.46, 1),
    83.0: (0.12, 0.79),
    103.5: (0.41, 0.96),
    99.5: (0.26, 0.9),
    101.0: (0.075, 0.66),
    27.5: (0.12, 0.69),
    57.5: (0.24, 0.8),
    65.0: (0.21, 0.86),
    79.8: (0.17, 0.73),
    87.0: (0.17, 0.84),
    92.5: (0.22, 0.91),
    59.8: (0.2, 0.85),
    90.0: (0.19, 0.81),
}


def restore(c):
    r = load(c['actor'])
    r.matrix_world = Matrix(c['world'])
    for name, m in c['bones'].items():
        r.pose.bones[name].matrix_basis = Matrix(m)
    for k, v in c['face'].items():
        if (
            k not in ('Basis', 'Flex.Left', 'Flex.Right')
            and part(r, 'Skin').data.shape_keys
            and k in part(r, 'Skin').data.shape_keys.key_blocks
        ):
            part(r, 'Skin').data.shape_keys.key_blocks[k].value = v
    for o in r.children:
        if o.get('part', '').split('.')[0] in ('Briefcase', 'Brass', 'Flap', 'Handle'):
            o.hide_render = True
    return r


def frame(t, old):
    path = TMP / f'joint_{t}_{old}.jpg'
    gallery.OUT = J / 'old_models' if old else OUT
    s = reset()
    d = json.loads((J / f'pose_{t}.json').read_text())
    actors = [restore(c) for c in d['cast']]
    cam = studio()
    cam.matrix_world = Matrix(d['camera'])
    for k, v in d['lens'].items():
        setattr(cam.data, k, v)
    cam.data.clip_start = 0.012
    # Lights follow the lens for comparable illumination on the inverted bus.
    for o in s.objects:
        if o.type == 'LIGHT':
            v = o.location.copy()
            o.location = cam.matrix_world @ Vector((v.x, v.z - 1.3, -v.y - 1.7))
            aim(o, cam.matrix_world @ Vector((0, 0, -1.65)))
            o.data.energy *= 1.65
    s.render.threads = 4
    s.render.use_border = s.render.use_crop_to_border = True
    lo, hi = bounds[t]
    s.render.border_min_y = 1 - hi
    s.render.border_max_y = 1 - lo
    s.cycles.max_bounces = 1
    s.cycles_curves.subdivisions = 0
    bpy.context.view_layer.update()
    dt = render(path, 648, 1152, 4)
    with (J / 'times.tsv').open('a') as log:
        print(t, old, round(dt, 4), file=log, sep='\t')
    return path


def sheet(name):
    ts = groups[name]
    w, h = 648, 800
    heights = [min(h, 44 + Image.open(TMP / f'joint_{t}_0.jpg').height) for t in ts]
    sheet = Image.new('RGB', (2 * w + 4, sum(heights)), (26, 37, 48))
    pen = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 23)
    for i, t in enumerate(ts):
        for col, key in enumerate([1, 0]):
            im = Image.open(TMP / f'joint_{t}_{key}.jpg')
            im.thumbnail((w, h - 43))
            x = col * (w + 4)
            y = sum(heights[:i])
            sheet.paste(im, (x + (w - im.width) // 2, y + 41))
            pen.text(
                (x + 16, y + 5),
                f'{t:.1f} s     ' + ('BEFORE' if key else 'AFTER'),
                font=font,
                fill='#ffcf93' if key else '#83eedf',
            )
    sheet.save(J / (name + '.jpg'), quality=96, subsampling=0)


if __name__ == '__main__':
    paired = set()
    for name in sys.argv[2:]:
        if sys.argv[1] == 'sheet':
            sheet(name)
        elif sys.argv[1] == 'pair':
            for idx, t in enumerate(groups[name]):
                if t in paired:
                    continue
                paired.add(t)
                for old in ([1, 0] if idx % 2 == 0 else [0, 1]):
                    frame(t, old)
            sheet(name)
        else:
            for t in groups[name] if name in groups else [float(name)]:
                frame(t, int(sys.argv[1]))
