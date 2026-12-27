"""Letter a finished clean cut: captions, tags and figures only, no rendering."""

import subprocess
import cv2
import numpy as np
from script import SHOTS
from overlay import captions

FPS = 24


def letter(n, keys, src, dst):
    a, b = SHOTS[n]
    v = cv2.VideoCapture(str(src), cv2.CAP_FFMPEG, [cv2.CAP_PROP_N_THREADS, 1])
    tmp = dst.with_suffix(".partial.mp4")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pixel_format", "rgb24", "-s", "1080x1920", "-framerate", "24", "-i", "-",
           "-c:v", "libx264", "-threads", "1", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "12", "-video_track_timescale", "24000", str(tmp)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
        for k in keys:
            ok, f = v.read()
            assert ok, (n, k, "clean cut is short")
            t = k / FPS
            pipe.stdin.write(captions(np.ascontiguousarray(f[:, :, ::-1]), t, n, (t - a) / (b - a)).tobytes())
        assert not v.read()[0], (n, "clean cut is long")
        pipe.stdin.close()
        assert pipe.wait() == 0, n
    tmp.replace(dst)
