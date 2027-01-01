"""第10話の移動地図。Python 3 + NumPy, OpenCV, Pillow, requests, g++, FFmpeg。
python shorts/rogo/ep10/map_route.py [MAP2_izumo_taxi ...] [--seconds 14] [--offline]
"""
import argparse
import ctypes as ct
import math
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2 as cv
import numpy as np
import requests
from PIL import Image, ImageDraw, ImageFont

cv.setNumThreads(2)
ROOT = Path(__file__).resolve().parent
WORK = ROOT.parents[2] / "_work/ep10_map"
CACHE = WORK / "tiles"
IDS = ["MAP1_route_go", "MAP2_izumo_taxi", "MAP3_ichibata", "MAP4_flight_home"]
DURATION = [22, 14, 12, 11]
SOURCE = "地図：国土地理院（地理院タイル）を加工して作成"
W, H, FPS = 1920, 1080, 30
DEM, PHOTO = "dem_png", "seamlessphoto"

# 地域ごとの (ズーム、左、上、幅、高さ)。詳細図は広域図の上に重ねる。
JAPAN = (8, 220, 98, 10, 6)
RAIL = (9, 443, 200, 14, 6)
WEST = (10, 887, 402, 8, 7)
LAKE = (11, 1776, 806, 8, 5)
LOCAL = (13, 7113, 3230, 13, 7)
IZUMO = (15, 28464, 12936, 8, 6)
TAMA = (15, 28487, 12929, 8, 7)
TAISHA = (15, 28458, 12932, 7, 6)
AREAS = [[JAPAN, RAIL, WEST, LAKE, LOCAL, IZUMO],
         [WEST, LAKE, LOCAL, TAMA], [WEST, LAKE, LOCAL, TAISHA], [JAPAN, RAIL]]


def tiles(area):
    z, x, y, w, h = area
    for b in range(y, y+h):
        for a in range(x, x+w):
            if z == 15:
                yield PHOTO, z, a, b
            else:
                yield DEM, z, a, b
                yield PHOTO, z, a, b


def path_for(layer, z, x, y):
    return CACHE / layer / str(z) / str(x) / f"{y}.{'jpg' if layer == PHOTO else 'png'}"


def prepare(indices):
    jobs = dict.fromkeys(job for i in indices for area in AREAS[i] for job in tiles(area))
    download_tiles(jobs)


def download_tiles(jobs):
    paths = [path_for(*job) for job in jobs]
    CACHE.mkdir(parents=True, exist_ok=True)
    paths = [p for p in paths if not p.exists() and not p.with_suffix(".404").exists()]
    if not paths:
        return
    lock = threading.Lock()
    last, used = 0.0, sum(p.stat().st_size for p in CACHE.rglob("*") if p.is_file())
    local = threading.local()

    def download(p):
        nonlocal last, used
        if not hasattr(local, "client"):
            local.client = requests.Session()
        p.parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(3):
            with lock:
                time.sleep(max(0.0, last + 0.255 - time.monotonic()))
                last = time.monotonic()
            try:
                r = local.client.get(
                    "https://cyberjapandata.gsi.go.jp/xyz/" + p.relative_to(CACHE).as_posix(), timeout=20
                )
                if r.status_code == 404:
                    p.with_suffix(".404").touch()
                    return
                r.raise_for_status()
                if cv.imdecode(np.frombuffer(r.content, np.uint8), 1).shape != (256, 256, 3):
                    raise ValueError("unexpected dimensions")
                with lock:
                    used += len(r.content)
                    if used > 390_000_000:
                        raise OSError("tile budget")
                tmp = p.with_suffix(".part")
                tmp.write_bytes(r.content)
                tmp.replace(p)
                return
            except (requests.RequestException, AttributeError, ValueError) as e:
                if attempt == 2:
                    print("unavailable", p, e, flush=True)
                    return
                time.sleep(2**attempt)

    print(len(paths), "tiles", flush=True)
    with ThreadPoolExecutor(6) as pool:
        for n, _ in enumerate(pool.map(download, paths), 1):
            if n % 50 == 0 or n == len(paths):
                print(n, "/", len(paths), used // 1000000, "MB", flush=True)


def smooth(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


