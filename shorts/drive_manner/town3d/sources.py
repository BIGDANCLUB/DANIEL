"""Fetch the exact Poly Haven originals that the builder uses. No network at render time."""

import hashlib, json, time, shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests

cache = Path(".cache/polyhaven")
cache.mkdir(parents=True, exist_ok=True)
headers = {"User-Agent": "Haakari-Town/1.0 (short film set, local asset preparation)"}


def get(url):
    assert url.startswith(("https://api.polyhaven.com/", "https://dl.polyhaven.org/"))
    r = requests.get(url, headers=headers, timeout=55)
    r.raise_for_status()
    return r


def files(n):
    p = cache / (n + ".json")
    if not p.exists():
        p.write_bytes(get("https://api.polyhaven.com/files/" + n).content)
    return json.loads(p.read_text())


def download(info):
    url = info["url"]
    f = cache / url.split("/")[-1]
    if f.exists() and hashlib.md5(f.read_bytes()).hexdigest() == info["md5"]:
        return f
    for k in range(3):
        try:
            data = get(url).content
            if hashlib.md5(data).hexdigest() != info["md5"]:
                raise ValueError(f"checksum {f.name}")
            f.write_bytes(data)
            print(f.name, len(data), flush=True)
            return f
        except (requests.RequestException, ValueError) as e:
            if k == 2:
                raise
            time.sleep(0.8 + k)


def grab(n, sz="1k", parts=("Diffuse", "nor_gl", "arm")):
    f = files(n)
    return [download(f[k][sz]["jpg" if k != "hdri" else "hdr"]) for k in parts]


sky = "kloofendal_48d_partly_cloudy"
tex = {
    "clean_asphalt": ("2k", "diff,nor_gl,arm"),
    "asphalt_04": ("1k", "diff"),
    "asphalt_02": ("1k", "diff"),
    "brick_wall_09": ("2k", "diff,nor_gl,arm"),
    "lacquered_cherry_wood": ("2k", "diff,nor_gl,arm"),
    "oak_wood_planks": ("1k", "diff,nor_gl,arm"),
    "wooden_floor_02": ("1k", "diff,nor_gl,arm"),
    "concrete_floor_01": ("1k", "diff,nor_gl,arm"),
    "white_plaster_02": ("1k", "diff,nor_gl,arm"),
    "grey_roof_tiles": ("1k", "diff,nor_gl"),
    "terracotta_floor_tiles": ("1k", "diff,nor_gl,arm"),
    "japanese_zelkova_bark": ("1k", "diff,nor_gl"),
    "concrete_block_wall": ("1k", "diff,nor_gl"),
    "gravel_floor_03": ("1k", "diff"),
}


def fetch(item):
    n, (sz, parts) = item
    grab(n, sz, [k if k != "diff" else "Diffuse" for k in parts.split(",")])


def src(n, kind="diff"):
    res, parts = tex[n]
    return cache / files(n)["Diffuse" if kind == "diff" else kind][res]["jpg"]["url"].split("/")[-1]


if __name__ == "__main__":
    Path("out").mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(fetch, tex.items()))
    shutil.copyfile(grab(sky, "2k", ["hdri"])[0], "out/day.hdr")
