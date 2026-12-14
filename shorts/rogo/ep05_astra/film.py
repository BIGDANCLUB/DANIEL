"""Render resumable scenes or proof sheets. See ASTRA_REPORT.md for usage."""
import argparse
from bisect import bisect_right
from functools import lru_cache
import hashlib
import json
import time
import av
import cv2
import numpy as np
from PIL import Image, ImageDraw

from build import HERE, WORK, OLD
import art
from direction import PLACE, SHOTS

cv2.setNumThreads(2)
FPS = 30
tl = json.loads((WORK/'edit.json').read_text())
cfg = json.loads((HERE/'config.json').read_text())
cuts = tl['cuts']
starts = [0] + [round((c['start']-.42)*FPS) for c in cuts[1:]] + [round(tl['duration']*FPS)]


def scenes(i):
    c = cuts[i]
    if 'slide' in c:
        return []
    assert len(PLACE[i]) == len(c['items']), i
    z = (1, 1.04) if i % 2 == 0 else (1.04, 1)
    moves = []
    for j, it in enumerate(c['items']):
        panel = PLACE[i][j] == 'P'
        if j == 0 or (i, j) in SHOTS or moves[-1][-1] != panel:
            src, a, b, x, y = SHOTS.get((i, j), (i, *z, 50, 40))
            name = cuts[src]['img']
            begin = starts[i] if j == 0 else round((it['t']-.23)*FPS)
            moves.append((begin, name, a, b, x, y, panel))
    return moves


def background(move, end, n):
    begin, name, a, b, x, y, panel = move
    duration = max(1, min(end - begin - 4, 155))
    z = a + (b-a)*art.ease((n-begin)/duration)
    return art.camera(art.picture(name), z, x, y, panel)


@lru_cache(2)
def last(i):
    if 'slide' in cuts[i]:
        from slides import slide
        return slide(cuts[i], len(cuts[i]['items'])-1)
    return background(scenes(i)[-1], starts[i+1], starts[i+1]-1)


def overlay(image, layer, opacity):
    im, x, y = layer
    if opacity <= 0:
        return image
    if opacity < 1:
        im = im.copy()
        im.putalpha(im.getchannel('A').point(lambda v: v*opacity))
    roi = Image.fromarray(image[max(0,y):y+im.height, max(0,x):x+im.width])
    roi.paste(im, (min(0,x), min(0,y)), im)
    result = image.copy()
    result[max(0,y):y+im.height, max(0,x):x+im.width] = np.asarray(roi)
    return result


class Scene:
    def __init__(self, i):
        self.i = i
        self.c = cuts[i]
        self.items = self.c['items']
        self.moves = scenes(i)
        self.text = []
        self.steps = [round(v['t']*FPS)-3 for v in self.items]
        self.ends = self.steps[1:] + [starts[i+1]]
        if self.moves:
            for j, it in enumerate(self.items):
                self.text.append(list(art.letters((i,j), it, PLACE[i][j])))

    @lru_cache(2)
    def slide(self, j):
        from slides import slide
        return slide(self.c, j)

    def hold(self, n):
        if n < starts[self.i]+14 or n >= starts[self.i+1]-10:
            return
        j = bisect_right(self.steps, n)-1
        if j < 0 or n < self.steps[j]+9 or n >= self.ends[j]-12:
            return
        if self.moves:
            move = next(m for m in reversed(self.moves) if m[0] <= n)
            if n-move[0] <= 155 or len(self.text[j]) > 1:
                return
        return j

    def frame(self, n, background=background, last=last):
        i = self.i
        j = bisect_right(self.steps, n)-1
        if not self.moves:
            s = self.slide(max(j, 0))
            if j > 0 and n-self.steps[j] < 7:
                k = art.ease((n-self.steps[j])/7)
                s = cv2.addWeighted(self.slide(j-1), 1-k, s, k, 0)
        else:
            m = bisect_right([x[0] for x in self.moves], n)-1
            move = self.moves[m]
            end = self.moves[m+1][0] if m+1 < len(self.moves) else starts[i+1]
            s = background(move, end, n)
            if m and n-move[0] < 6 and (i, j+1) != (0,1):
                k = art.ease((n-move[0]+1)/6)
                s = cv2.addWeighted(background(self.moves[m-1], move[0], move[0]-1), 1-k, s, k, 0)
            if j >= 0 and (not m or self.steps[j] >= move[0]):
                dt = n-self.steps[j]
                seq = self.text[j]
                idx = bisect_right([r[0]*FPS for r in seq], dt)-1
                t, *layer = seq[idx]
                fade = art.ease((min(self.ends[j], end-3)-n)/4)
                k = art.ease((dt-t*FPS+1)/4)
                if idx and k < 1:
                    s = overlay(s, seq[idx-1][1:], fade)
                s = overlay(s, layer, k*fade)
        xf = round(cfg['xfade']*FPS)
        if i and n-starts[i] < xf and i != 70:
            k = art.ease((n-starts[i]+1)/xf)
            return cv2.addWeighted(last(i-1), 1-k, s, k, 0)
        return s


def segment_path(i):
    # Include the outgoing shot of the previous scene, used by the dissolve.
    h = hashlib.sha256()
    for f in ['art.py', 'film.py'] + (['slides.py'] if i in (63, 64, 65) else []):
        h.update((HERE/f).read_bytes())
    for j in range(max(0, i-1), i+1):
        h.update(str((cuts[j], starts[j:j+2], PLACE.get(j), scenes(j), cfg['xfade'])).encode())
        for _, name, *_ in scenes(j):
            h.update(str((OLD/'images'/(name+'.png')).stat().st_mtime_ns).encode())
    return WORK / 'seg' / f'{i:02}_{h.hexdigest()[:12]}.mp4'


def encode(i):
    path = segment_path(i)
    if path.exists():
        return path
    t0 = time.monotonic()
    scene = Scene(i)
    tmp = path.with_suffix('.part.mp4')
    with av.open(str(tmp), 'w') as out:
        stream = out.add_stream('libx264', rate=FPS)
        stream.width, stream.height = art.W, art.H
        stream.pix_fmt = 'yuv420p'
        stream.options = {'crf': '17', 'preset': 'veryfast', 'g': '600', 'threads': '4'}
        previous = None
        for n in range(starts[i], starts[i+1]):
            # Reuse the YUV frame while the camera and lettering hold.
            key = scene.hold(n)
            if key is None or previous != key:
                a = scene.frame(n)
                frame = av.VideoFrame.from_ndarray(a, format='rgb24').reformat(format='yuv420p')
            previous = key
            frame.pts = n-starts[i]
            out.mux(stream.encode(frame))
        out.mux(stream.encode())
    tmp.replace(path)
    for old in path.parent.glob(f'{i:02}_*.mp4'):
        if old != path:
            old.unlink()
    print(f'{i:02} {starts[i+1]-starts[i]} frames {time.monotonic()-t0:.1f}s', flush=True)
    return path


def proof(indices):
    page = 0
    cells = []
    def save():
        sheet = Image.new('RGB', (3*528, 4*324))
        for k, cell in enumerate(cells):
            sheet.paste(cell, (k%3*528, k//3*324))
        sheet.save(WORK/'preview'/f'p{page:02}.jpg', quality=92)
    for i in indices:
        scene = Scene(i)
        for j, it in enumerate(scene.items):
            n = round((it['t']+it['d']-.32)*FPS)
            im = Image.fromarray(cv2.resize(scene.frame(n), (528, 297), interpolation=cv2.INTER_AREA))
            cell = Image.new('RGB', (528, 324))
            cell.paste(im)
            ImageDraw.Draw(cell).text((6, 300), f'{i}.{j}    {it["t"]:.1f}', font_size=16)
            cells.append(cell)
            if len(cells)==12:
                save()
                page += 1
                cells.clear()
    if cells:
        save()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--proof', action='store_true')
    parser.add_argument('indices', nargs='*', type=int)
    args = parser.parse_args()
    indices = args.indices or range(len(cuts))
    if args.proof:
        proof(indices)
    else:
        paths = [encode(i) for i in indices]
        if not args.indices:
            (WORK/'segments.txt').write_text(''.join(f"file '{p}'\n" for p in paths))
