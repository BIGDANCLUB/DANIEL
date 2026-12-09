"""B案：紙の水無瀬（three.js）を1コマずつ書き出し、Blender の背景に重ねる。
usage: python3 b_capture.py 背景フォルダ(cam.json と f_####.png) 出力フォルダ  [--cue JSON]
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))       # リポジトリのいちばん上（ページとスキルの lib を配る）
W, H = 1080, 1920


def sun_dir(rx=50, ry=0, rz=55):
    """stage.lights() の太陽（オイラー角）→ 物から光への向き（three 座標）。"""
    a, b, c = (math.radians(v) for v in (rx, ry, rz))
    Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    d = Rz @ Ry @ Rx @ np.array([0, 0, -1.0])
    to = -d
    return [float(to[0]), float(to[2]), float(-to[1])]


def main(bg, out, cue, mask=None):
    import subprocess
    data = json.load(open(os.path.join(bg, "cam.json")))
    data["cue"] = cue
    data["sunDir"] = sun_dir()
    run = os.path.join(HERE, "_cam_run.json")
    json.dump(data, open(run, "w"))
    ovd = os.path.join(out, "_ov")
    os.makedirs(ovd, exist_ok=True)
    if not os.environ.get("SKIP_OV"):
        subprocess.run(["node", os.path.join(HERE, "b_render.cjs"), os.path.relpath(run, ROOT), ovd, str(W), str(H)], check=True)
    composite(bg, out, ovd, data, mask)


def composite(bg, out, ovd, data, mask=None):
    """紙の水無瀬を背景に重ねる。男のほうがカメラに近いコマは、男の形で紙を隠す。"""
    man = json.load(open(os.path.join(mask, "man.json")))["man"] if mask else None
    for f in range(1, data["nf"] + 1):
        ov = Image.open(os.path.join(ovd, f"ov_{f:04d}.png")).convert("RGBA")
        if man:
            c = data["cams"][f - 1]
            cp, hp, mp = np.array(c["pos"]), np.array(c["root"]), np.array(man[f - 1])
            if np.linalg.norm((mp - cp)[:2]) < np.linalg.norm((hp - cp)[:2]) - 0.2:
                mk = Image.open(os.path.join(mask, f"mask_{f:04d}.png")).getchannel("A").resize((W, H), Image.LANCZOS)
                a_ = np.array(ov.getchannel("A")).astype(float) * (1 - np.array(mk).astype(float) / 255)
                ov.putalpha(Image.fromarray(a_.astype(np.uint8)))
        bgp = os.path.join(bg, f"f_{f:04d}.png")
        base = Image.open(bgp).convert("RGBA").resize((W, H), Image.LANCZOS) if os.path.exists(bgp) else Image.new("RGBA", (W, H), (0, 0, 0, 255))
        base.alpha_composite(ov)
        base.convert("RGB").save(os.path.join(out, f"f_{f:04d}.png"))


if __name__ == "__main__":
    bg, out = sys.argv[1], sys.argv[2]
    cue = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {
        "shots": [{"from": 0.0, "view": "back"}, {"from": 1.55, "view": "side", "flip": True}], "push": 2.807}
    main(bg, out, cue, os.environ.get("MASK"))
