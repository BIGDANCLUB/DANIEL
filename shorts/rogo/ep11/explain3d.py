"""第11話の冒頭。python -B shorts/rogo/ep11/explain3d.py [MAP9_hikawa] [--offline]
map_route と同じ環境で実行。追加タイルと確認用画像は _work/ep11_3d に保存する。
"""
import argparse
import ctypes as ct
import json
import math
import subprocess
import sys
import time
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
import map_route as m
from map_route import ROOT, W, H, FPS, smooth, over, font, dot, path, xy

WORK = m.WORK.parent / "ep11_3d"
IDS = ("MAP7_cost", "MAP8_count42", "MAP9_hikawa")
VECTOR = "experimental_bvmap"
AREAS = [(10, 905, 399, 10, 6), (12, 3632, 1606, 10, 8),
         (14, 14542, 6435, 10, 8), (16, 58181, 25747, 13, 13),
         (17, 116368, 51505, 12, 13)]


def tile(layer, z, x, y):
    if layer != VECTOR:
        old = m.path_for(layer, z, x, y)
        if old.exists():
            return old
    ext = {m.PHOTO: 'jpg', VECTOR: 'pbf'}.get(layer, 'png')
    return WORK/'tiles'/layer/str(z)/str(x)/f'{y}.{ext}'


def prepare():
    # 既存の地図キャッシュは読み取りのみ。標高は z14 から航空写真の解像度へ補間。
    import requests
    from concurrent.futures import ThreadPoolExecutor
    import threading
    jobs = []
    for z, x, y, w, h in AREAS:
        layers = [m.PHOTO, m.DEM] if z <= 14 else [m.PHOTO]
        if z == 16:
            layers.append(VECTOR)
        jobs.extend(tile(l, z, a, b) for l in layers for b in range(y, y+h) for a in range(x, x+w))
    pending = [p for p in jobs if not p.exists() and not p.with_suffix('.404').exists()]
    lock, local, last = threading.Lock(), threading.local(), 0.

    def get(p):
        nonlocal last
        if not hasattr(local, "client"):
            local.client = requests.Session()
        p.parent.mkdir(exist_ok=True, parents=True)
        for k in range(3):
            with lock:
                time.sleep(max(0., last+.26-time.monotonic()))
                last = time.monotonic()
            try:
                r = local.client.get('https://cyberjapandata.gsi.go.jp/xyz/' +
                                     p.relative_to(WORK/'tiles').as_posix(), timeout=20)
                if r.status_code == 404:
                    p.with_suffix('.404').touch()
                    return
                r.raise_for_status()
                if p.suffix != '.pbf':
                    pic = cv.imdecode(np.frombuffer(r.content, 'u1'), 1)
                    if pic is None or pic.shape != (256, 256, 3):
                        raise ValueError(p)
                tmp = p.with_suffix('.part')
                tmp.write_bytes(r.content)
                tmp.replace(p)
                return
            except (requests.RequestException, ValueError):
                if k == 2:
                    raise
                time.sleep(2**k)
    with ThreadPoolExecutor(4) as pool:
        for i, _ in enumerate(pool.map(get, pending), 1):
            if i % 50 == 0 or i == len(pending):
                print(i, '/', len(pending), flush=True)
