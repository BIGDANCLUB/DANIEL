"""The homecoming is the same 7.75 s in every episode from SKY-003 on, so its frames are drawn once.

starts(END) gives the five cut times; adopt(...) links SKY-003's raw frames under this episode's numbers;
preview(...) does the same for the 8 fps draft.
"""

import math, os
from pathlib import Path

NAMES = ("porch", "react", "chase", "catch", "hug")
FIRST = (1398, 1428, 1464, 1490, 1523)
COUNT = (30, 36, 26, 33, 61)
SKY = Path(__file__).resolve().parents[3] / "_work/mike/skydive"


def starts(end, fps=24):
    e = math.ceil(end * fps - 1e-6)
    return [(e - sum(COUNT[i:]) - 0.5) / fps for i in range(5)]


def adopt(keys, folder):
    """Hard-link finished frames. Returns the shots that are ready."""
    ready = []
    for n, a, c in zip(NAMES, FIRST, COUNT):
        src, dst = SKY / "production" / n, folder / n
        assert len(keys[n]) == c, (n, len(keys[n]), c)
        if (folder / f"{n}.mp4").exists() or not all((src / f"{a + i}.png").exists() for i in range(c)):
            continue
        dst.mkdir(parents=True, exist_ok=True)
        for i, k in enumerate(keys[n]):
            for tail in (".png", ".matte.png"):
                s, d = src / f"{a + i}{tail}", dst / f"{k}{tail}"
                if s.exists() and not d.exists():
                    os.link(s, d)
        ready.append(n)
    return ready


def preview(shots, keys, folder, fps=8):
    """Small copies of the finished frames for the rough film."""
    import cv2

    for n, a, c in zip(NAMES, FIRST, COUNT):
        for j in keys[n]:
            d = folder / f"{j:04}.png"
            if d.exists():
                continue
            k = min(c - 1, max(0, math.ceil((j / fps - shots[n][0]) * 24 - 1e-6)))
            im = cv2.imread(str(SKY / "production" / n / f"{a + k}.png"))
            cv2.imwrite(str(d), cv2.resize(im, (360, 640), interpolation=cv2.INTER_AREA))
