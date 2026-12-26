"""Captions over preview stills: run inside an episode folder. capstill.py FOLDER (files named shot_PERCENT.png)"""
import sys, os

sys.path.insert(0, os.getcwd())
from script import *
from overlay import process
import numpy as np
from PIL import Image

for f in sorted(Path(sys.argv[1]).glob("*_[0-9]*.png")):
    n, u = f.stem.rsplit("_", 1)
    a, b = SHOTS[n]
    im = np.asarray(Image.open(f).convert("RGB"))
    Image.fromarray(process(im, a + (b - a) * int(u) / 100)).save(f)
