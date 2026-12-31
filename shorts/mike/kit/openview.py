"""Stills with the finishing effects, lettering and app buttons. Run inside an episode folder.
openview.py STILLS_DIR OUT.jpg shot:u ..."""
import sys, os
sys.path.insert(0, os.getcwd())
from script import *
from overlay import process
import cv2, numpy as np
src, dst = sys.argv[1:3]
W1, PER = int(os.environ.get("WIDE", 300)), int(os.environ.get("PER", 8))
row = []
for a in sys.argv[3:]:
    n, u = a.split(":")
    s, e = SHOTS[n]
    im = cv2.imread(f"{src}/{n}_{int(float(u) * 100):02d}.png")[:, :, :3]
    f = process(cv2.cvtColor(cv2.resize(im, (720, 1280), interpolation=cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB), s + (e - s) * float(u), False)
    row.append(cv2.resize(f, (W1, W1 * 16 // 9), interpolation=cv2.INTER_AREA))
while len(row) % PER:
    row.append(row[0] * 0)
cv2.imwrite(dst, np.vstack([np.hstack(row[i : i + PER]) for i in range(0, len(row), PER)])[:, :, ::-1])
