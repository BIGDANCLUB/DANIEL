"""Build the motion edition from the v2 edit and its two finished MP4s."""
import argparse
from functools import lru_cache
from time import monotonic

import av
import cv2

import art
import film
import motion
from film import FPS, starts, WORK
from finish import MAIN, SMALL, OUT, ff

TMP = WORK/'motion'
INTRO = TMP/'opening.mp4'
LIGHT = TMP/'opening_small.mp4'
MASTER = OUT/'ROGO-005_astra_motion.mp4'
RELEASE = OUT/'ROGO-005_astra_motion_release.mp4'
PREVIEW = OUT/'motion_preview_70s.mp4'
BOUNDARY = starts[6]
assert BOUNDARY == 1847 and film.cuts[6]['chapter'] == '税務課の男'


@lru_cache(2)
def background(move, end, n):
    begin, name, a, b, x, y, panel = move
    t = (n-begin)/FPS
    src = art.picture(name)
    tag = name[:3]
    if tag == 'A01':
        pic = motion.island(src, t if begin == 0 else t+1.35)
        if begin:
            # Resolve to v2's exact outgoing painting before the next dissolve.
            k = art.ease((end-1-n)/18)
            pic = cv2.addWeighted(pic, k, src, 1-k, 0)
    elif tag == 'A02':
        pic = motion.waiting(src, t)
    elif tag == 'A03':
        pic = motion.shock(src, t, begin == starts[2])
    elif tag == 'A04':
        pic = motion.desk(src, t)
    elif tag == 'K01':
        pic = motion.writing(src, t)
    elif tag in ('A05', 'A06'):
        pic = motion.wife(src, t, tag == 'A06')
    else:
        raise ValueError(name)
    duration = max(1, min(end-begin-4, 155))
    z = a+(b-a)*art.ease((n-begin)/duration)
    return art.camera(pic, z, x, y, panel)


@lru_cache(1)
def last(i):
    return background(film.scenes(i)[-1], starts[i+1], starts[i+1]-1)


def render():
    tmp = TMP/'drawing.mp4'
    with av.open(str(tmp), 'w') as out:
        s = out.add_stream('libx264', rate=FPS)
        s.width, s.height = art.W, art.H
        s.pix_fmt = 'yuv420p'
        s.options = {'crf': '17', 'preset': 'veryfast', 'g': '600', 'threads': '4'}
        start = monotonic()
        for i in range(6):
            scene = film.Scene(i)
            for n in range(starts[i], starts[i+1]):
                rgb = scene.frame(n, background, last)
                f = av.VideoFrame.from_ndarray(rgb, format='rgb24').reformat(format='yuv420p')
                f.pts = n
                out.mux(s.encode(f))
            print(i, n+1, round(monotonic()-start, 2), flush=True)
        out.mux(s.encode())
    tmp.replace(INTRO)


def nal_types(packet):
    """Lengths are four bytes in both v2 AVC streams."""
    data = bytes(packet)
    pos = 0
    while pos < len(data):
        yield data[pos+4] & 31
        pos += 4 + int.from_bytes(data[pos:pos+4], 'big')
    assert pos == len(data)


def join(original, opening, target, preview=False):
    """Swap the opening up to the chapter's IDR. Copy AAC including priming."""
    tmp = TMP/(target.stem+'.part.mp4')
    with av.open(str(original)) as src, av.open(str(opening)) as head, \
            av.open(str(tmp), 'w', options={'movflags': '+faststart'}) as out:
        v, a = src.streams.video[0], src.streams.audio[0]
        h = head.streams.video[0]
        assert h.frames == BOUNDARY and h.time_base == v.time_base
        # Two-pass x264 selects an initial quantizer per group. Use the new
        # opening's PPS until v2's inline SPS/PPS at the chapter boundary.
        assert h.codec_context.extradata[4] & 3 == v.codec_context.extradata[4] & 3 == 3
        video = out.add_stream_from_template(h)
        audio = out.add_stream_from_template(a)
        packets = head.demux(h)
        i = 0
        for p in src.demux(v, a):
            if p.dts is None:
                continue
            if p.stream == v:
                if preview and i >= 70*FPS:
                    if p.dts*v.time_base > 70.1:
                        break
                    continue
                if i < BOUNDARY:
                    replacement = next(packets)
                    assert p.dts == replacement.dts and p.duration == replacement.duration
                    p = replacement
                elif i == BOUNDARY:
                    assert p.is_keyframe and p.pts*v.time_base*FPS == i
                    assert {7, 8, 5} <= set(nal_types(p))
                if preview:
                    assert p.pts*v.time_base < 70
                p.stream = video
                i += 1
            else:
                if preview:
                    remaining = int(70/a.time_base)-p.pts
                    if remaining <= 0:
                        continue
                    p.duration = min(p.duration, remaining)
                p.stream = audio
            out.mux(p)
        assert i == (70*FPS if preview else v.frames)
    size = tmp.stat().st_size
    if target == RELEASE and size > 86_000_000:
        raise ValueError(f'{size} bytes. Reduce --kbps.')
    tmp.replace(target)
    print(target, size, flush=True)


def compress(kbps):
    # Same two-pass rate control as finish.py. Spend extra search time on motion.
    options = ['-i', INTRO, '-map', '0:v:0', '-frames:v', BOUNDARY, '-c:v', 'libx264',
               '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-b:v', f'{kbps}k', '-g', 600,
               '-x264-params', 'qcomp=0.72:aq-mode=3:subme=8:trellis=2:chroma-qp-offset=2:rc-lookahead=50',
               '-passlogfile', TMP/'rate']
    ff(*options, '-pass', 1, '-f', 'null', '-')
    ff(*options, '-pass', 2, LIGHT)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', nargs='?', choices=['all', 'master', 'release'], default='all')
    parser.add_argument('--kbps', type=int, default=582)
    args = parser.parse_args()
    TMP.mkdir(exist_ok=True)
    if args.stage != 'release':
        render()
        join(MAIN, INTRO, MASTER)
        join(MAIN, INTRO, PREVIEW, preview=True)
    if args.stage != 'master':
        compress(args.kbps)
        join(SMALL, LIGHT, RELEASE)
