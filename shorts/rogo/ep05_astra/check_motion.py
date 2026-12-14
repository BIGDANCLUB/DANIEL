"""Compare finished files with v2. Run with python -B check_motion.py."""
import hashlib
import struct

import av
import numpy as np

import film
from render_motion import (BOUNDARY, FPS, MAIN, MASTER, PREVIEW, RELEASE, SMALL,
                           background, last)

SAMPLES = (BOUNDARY, 1853, 1860, 2099, 2700, 5400, 13500, 24600, 30000, 34337)


def fingerprints(path):
    # Include presentation and decode times as well as packet boundaries.
    audio, tail, initial = (hashlib.sha256() for _ in range(3))
    i = 0
    with av.open(str(path)) as src:
        v, a = src.streams.video[0], src.streams.audio[0]
        assert (v.width, v.height, v.average_rate) == (1920, 1080, FPS)
        assert a.duration*a.time_base == v.duration*v.time_base
        for p in src.demux(v, a):
            if p.dts is None:
                continue
            data = struct.pack('>qqqq', p.pts, p.dts, p.duration, p.size)
            if p.stream == a:
                audio.update(data)
                audio.update(p)
            else:
                if i >= BOUNDARY:
                    tail.update(data)
                    tail.update(p)
                if i < 70*FPS:
                    initial.update(data)
                    initial.update(p)
                i += 1
        assert i == v.frames == (70*FPS if path == PREVIEW else film.starts[-1])
        result = (audio.digest(), tail.digest(), initial.digest(), a.time_base, v.time_base)
    print(path.name, i, audio.hexdigest(), tail.hexdigest(), flush=True)
    return result


def picture_hashes(path):
    with av.open(str(path)) as src:
        v = src.streams.video[0]
        v.thread_type = 'AUTO'
        for n in SAMPLES:
            pts = int(n/v.time_base/FPS)
            src.seek(pts, stream=v)
            frame = next(f for f in src.decode(v) if f.pts >= pts)
            assert frame.pts == pts
            yield hashlib.sha256(frame.to_ndarray(format='yuv420p')).digest()


def check():
    # Regression: drawing in sequence must not accumulate changes to masks.
    for i in (1, 3, 4):
        scene = film.Scene(i)
        n = film.starts[i+1]-31
        sample = scene.frame(n, background, last)
        for j in range(n-4, n):
            scene.frame(j, background, last)
        assert np.array_equal(sample, scene.frame(n, background, last))
    assert np.array_equal(last(5), film.last(5))

    for old, new in ((MAIN, MASTER), (SMALL, RELEASE)):
        before, after = fingerprints(old), fingerprints(new)
        assert before[:2] == after[:2] and before[3:] == after[3:]
        assert before[2] != after[2]
        if new == MASTER:
            assert after[2] == fingerprints(PREVIEW)[2]
        for n, x, y in zip(SAMPLES, picture_hashes(old), picture_hashes(new), strict=True):
            assert x == y, (new, n)
            print(n, x.hex()[:16], flush=True)
    assert RELEASE.stat().st_size <= 86_000_000


if __name__ == '__main__':
    check()
