"""Poly Haven（CC0）の木・岩・地面の素材を assets/ に取ってくる。既にあるものは飛ばす。
   python3 tools/fetch_assets.py [--list]   --list は大きさを表示するだけ"""
import json, sys, urllib.request
from pathlib import Path
A = Path(__file__).resolve().parent.parent / "assets"
MODELS = ["tree_small_02", "island_tree_02", "island_tree_01", "boulder_01", "rock_moss_set_01", "shrub_sorrel_01", "grass_medium_01"]
TEXTURES = ["aerial_grass_rock", "rock_face_03", "forest_ground_04", "aerial_rocks_02"]
MAPS = ["Diffuse", "nor_gl", "Rough", "Displacement"]
def get(url, dest=None):
    r = urllib.request.Request(url, headers={"User-Agent": "blender-asset-fetch/1.0"})
    with urllib.request.urlopen(r, timeout=300) as f:
        if dest is None: return json.load(f)
        dest.parent.mkdir(parents=True, exist_ok=True); tmp = dest.with_name("." + dest.name)
        with open(tmp, "wb") as o:
            while (b := f.read(1 << 20)): o.write(b)
        tmp.replace(dest)
todo = []
for m in MODELS:
    x = get(f"https://api.polyhaven.com/files/{m}")["blend"]["1k"]["blend"]
    todo.append((x["url"], A / "models" / m / f"{m}.blend", x["size"]))
    todo += [(v["url"], A / "models" / m / k, v["size"]) for k, v in x.get("include", {}).items()]
for t in TEXTURES:
    d = get(f"https://api.polyhaven.com/files/{t}")
    todo += [(d[k]["2k"]["jpg"]["url"], A / "textures" / t / f"{k}.jpg", d[k]["2k"]["jpg"]["size"]) for k in MAPS if k in d]
by = {}
for u, p, s in todo: by[p.parent.name] = by.get(p.parent.name, 0) + s
print({k: f"{v/1e6:.0f}MB" for k, v in by.items()}, f"計 {sum(by.values())/1e6:.0f}MB")
if "--list" in sys.argv: sys.exit()
for u, p, s in todo:
    if not (p.exists() and p.stat().st_size == s): get(u, p)
print("OK", len(todo), "files")
