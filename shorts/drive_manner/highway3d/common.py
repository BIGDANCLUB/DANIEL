"""DM-002. Use the project's GLB writer, metre units and linear vertex colours."""

import sys
from pathlib import Path
from io import BytesIO
from contextlib import redirect_stdout
from io import StringIO
import cv2
from PIL import Image, ImageDraw, ImageFont
import json
import struct

HERE = Path(__file__).resolve().parent
TOWN = HERE.parent / 'town3d'
sys.path[:0] = [str(TOWN), str(TOWN / '.cache/packages')]
from mesh import *  # noqa: F403,E402

cv2.setNumThreads(2)
OUT = HERE / 'out'
OUT.mkdir(exist_ok=True)
CACHE = TOWN / '.cache/polyhaven'


def pic(name, im, quality=92, png=False):
    stream = BytesIO()
    if not isinstance(im, Image.Image):
        im = Image.fromarray(np.clip(im, 0, 255).astype('uint8'))
    if png:
        im.save(stream, 'PNG')
    else:
        im.convert('RGB').save(stream, 'JPEG', quality=quality, subsampling=0)
    return texture(name, stream.getvalue())


def noise(rng, n, m, w, h=None):
    shape = (max(2, round(m / (h or w))), max(2, round(n / w)))
    return cv2.resize(rng.standard_normal(shape, dtype='f'), (n, m), interpolation=cv2.INTER_CUBIC)


def original(name, channel='diff', size=1024):
    file = next(CACHE.glob(f'{name}_{channel}_*k.jpg'))
    with Image.open(file) as im:
        return np.asarray(im.convert('RGB').resize((size, size), Image.Resampling.LANCZOS))


def photo(name, source, tile, tint='ffffff', bump=0.65, size=512):
    mat(
        name,
        tint,
        0.88,
        tile=tile,
        diff=pic(name, original(source, size=size)),
        nor=pic(name + ' normal', original(source, 'nor_gl', size=size)),
        strength=bump,
    )


def save(name, samples, extras=None):
    """Keep per-file metrics and give geometry-only assets a valid empty texture table."""
    path = OUT / (name + '.glb')
    tmp = HERE / '.tmp' / name
    tmp.mkdir(exist_ok=True, parents=True)
    with redirect_stdout(StringIO()):
        export(tmp / path.name, samples)
    b = (tmp / path.name).read_bytes()
    end = 20 + int.from_bytes(b[12:16], 'little')
    a = json.loads(b[20:end])
    a['asset']['generator'] = 'DM-002 | highway3d, town3d mesh'
    for key in ('textures', 'images'):
        if not a[key]:
            del a[key]
    if extras:
        a['nodes'][0]['extras'] = extras
    j = json.dumps(a, separators=(',', ':'), ensure_ascii=False).encode()
    j += b' ' * (-len(j) % 4)
    path.write_bytes(
        struct.pack('<4sIIII', b'glTF', 2, 20 + len(j) + len(b) - end, len(j), 0x4E4F534A) + j + b[end:]
    )
    stats = json.loads((tmp / 'stats.json').read_text())
    stats['bytes'] = path.stat().st_size
    print(name, stats['triangles'], 'triangles,', stats['bytes'], 'bytes', flush=True)
    S.reset()


def lettering(name, words, size, fg, bg, font_size, arrow=False):
    im = Image.new('RGB', size, bg)
    draw = ImageDraw.Draw(im)
    font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', font_size, index=0)
    w, h = size
    draw.text((w * (0.602 if arrow else 0.5), h * 0.475), words, fg, font=font, anchor='mm')
    if arrow:
        draw.rounded_rectangle((14, 14, w - 15, h - 15), 28, outline=fg, width=11)
        draw.polygon(
            [
                (112, 130),
                (282, 130),
                (282, 165),
                (176, 165),
                (313, 302),
                (287, 328),
                (149, 190),
                (149, 295),
                (112, 295),
            ],
            fill=fg,
        )
    pic(name, im, quality=98)


def pipe_arc(m, x, y, z, r, a, b, width, count=18):
    tube(m, [(x + cos(t) * r, y + sin(t) * r, z) for t in np.linspace(a, b, count)], width, 6)
