"""Verify swept plate volume, wheel positions and clearance during the slow turn."""

import sys

sys.dont_write_bytecode = True
import json
from itertools import product
from pathlib import Path

import numpy as np

sys.path[:0] = ["../town3d", "../town3d/.cache/packages"]
from beginner import array, read_glb
from parking_checks import van_floor

town = Path("../town3d/out")
layout = json.loads((town / "layout.json").read_text())
seats = json.loads(Path("../cars3d/out/seats.json").read_text())["cars"]["van"]
bounds = json.loads(Path("../cars3d/out/geometry_checks.json").read_text())
edit = "_b" if sys.argv[1:] == ["final_b"] else ""
timeline = json.loads(Path("shots" + edit + ".json").read_text())
mark = layout["blocking"]["straddle"]
wheels = seats["wheels"]
rear = mark["position"][2] + wheels["centers"]["RR"][2] + wheels["radius"]
front = mark["position"][2] + wheels["centers"]["FR"][2] - wheels["radius"]
doc, buf = read_glb(town / "town.glb")
results = {}
for bay in layout["bays"][2:4]:
    lock = bay["lock"]
    node = next(n for n in doc["nodes"] if n["name"] == lock["flap"])
    xyz = np.concatenate(
        [
            array(doc, buf, p["attributes"]["POSITION"])
            for p in doc["meshes"][node["mesh"]]["primitives"]
        ]
    )
    dx, dy, dz = xyz.T
    x, y, z = lock["pivot"]
    angle = np.linspace(lock["down"], lock["up"], 101)[:, None]
    high = (y + dy * np.cos(angle) - dz * np.sin(angle)).max()
    depth = z + dy * np.sin(angle) + dz * np.cos(angle)
    assert rear < depth.min() < depth.max() < front
    floor = van_floor(mark, [x + dx.min(), depth.min()], [x + dx.max(), depth.max()])
    assert floor > high
    results[lock["flap"]] = {
        "peakM": round(float(high), 5),
        "gapMM": round(float(floor - high) * 1000, 3),
        "zM": [round(float(v), 4) for v in [depth.min(), depth.max()]],
    }
assert timeline["release"] + 0.325 < timeline["park"]
assert layout["blocking"]["corrected"]["position"] == layout["bays"][3]["center"]


def smooth(t):
    t = max(0, min(t, 1))
    return t * t * (3 - 2 * t)


v_front = mark["position"][2] + bounds["van"]["world_bounds_m"][1][2]
lo, hi = bounds["kei_yellow"]["world_bounds_m"]
turn = layout["blocking"]["turning"]
turn_end = timeline.get("tap", timeline["watch"])
sep = []
for i in range(int(np.ceil(timeline["turn"] * 30)), int(np.ceil(turn_end * 30))):
    u = (i / 30 - timeline["turn"]) / (turn_end - timeline["turn"])
    a = smooth(u / 0.4)
    b = smooth((u - 0.61) / 0.39)
    z = turn["position"][2] - 0.36 * (0.69 * a - 0.55 * b)
    theta = np.deg2rad(turn["yaw"]) + 0.14 * (a + b)
    sep.append(
        min(
            z + np.cos(theta) * dz - np.sin(theta) * dx - v_front
            for dx, dz in product([lo[0], hi[0]], [lo[2], hi[2]])
        )
    )
assert min(sep) > 0
results.update(
    wheelInnerLimitsZ=[round(rear, 4), round(front, 4)],
    checkedAngles=101,
    turnFrames=len(sep),
    turnGapLowerBoundM=round(float(min(sep)), 4),
)
print(results)
Path("geometry" + edit + "_checks.json").write_text(
    json.dumps(results, indent=2) + "\n"
)
