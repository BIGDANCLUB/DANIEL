"""Lettering against the Shorts app's own buttons. Run inside an episode folder.
uicheck.py CUTS_DIR OUT.jpg [relabel|stills|asis] shot[:u] ...   (relabel letters clean cuts, stills letters previews)"""
import sys, os

sys.path.insert(0, os.getcwd())
from script import *
from overlay import captions
import cv2
import numpy as np


def app(f):
    """Translucent boxes where the app draws, and the strips a tall phone crops away."""
    g = f.copy()
    for x0, y0, x1, y1 in ((0, 0, 1080, 88), (90, 140, 1030, 215), (90, 1640, 960, 1720), (90, 1735, 760, 1800), (915, 1020, 1032, 1800), (0, 0, 48, 1920), (1032, 0, 1080, 1920)):
        g[y0:y1, x0:x1] = (190, 60, 220)
    return cv2.addWeighted(f, 0.5, g, 0.5, 0)


W1 = int(os.environ.get("WIDE", 216))
PER = int(os.environ.get("PER", 10))
src, out, mode = sys.argv[1:4]
row = []
for a in sys.argv[4:]:
    n, _, u = a.partition(":")
    u = float(u or 0.6)
    if mode == "stills":  # SHOT_PERCENT.png from look.py
        f = cv2.resize(cv2.imread(f"{src}/{n}_{round(u * 100):02d}.png"), (1080, 1920))
    else:
        v = cv2.VideoCapture(f"{src}/{n}.mp4")
        v.set(cv2.CAP_PROP_POS_FRAMES, int(u * (v.get(cv2.CAP_PROP_FRAME_COUNT) - 1)))
        f = v.read()[1]
    f = np.ascontiguousarray(f[:, :, ::-1])
    s, e = SHOTS[n]
    if mode != "asis":
        f = captions(f, s + (e - s) * u, n, u)
    row.append(cv2.resize(app(f), (W1, W1 * 16 // 9), interpolation=cv2.INTER_AREA))
while len(row) % PER:
    row.append(row[0] * 0)
cv2.imwrite(out, np.vstack([np.hstack(row[i : i + PER]) for i in range(0, len(row), PER)])[:, :, ::-1])
