"""Read the shipped buffers, including all shared wheel instances and shape keys."""

import json
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent


class Model:
    def __init__(self, name):
        b = (here / "out" / (name + ".glb")).read_bytes()
        end = 20 + int.from_bytes(b[12:16], "little")
        self.d = json.loads(b[20:end])
        self.raw = b[end + 8 :]
        self.nodes = {n["name"]: n for n in self.d["nodes"]}

    def array(self, i):
        a = self.d["accessors"][i]
        v = self.d["bufferViews"][a["bufferView"]]
        dim = {"SCALAR": 1, "VEC3": 3}[a["type"]]
        typ = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        assert "byteStride" not in v
        return np.frombuffer(
            self.raw, typ, a["count"] * dim, v.get("byteOffset", 0) + a.get("byteOffset", 0)
        ).reshape(-1, dim)

    def visit(self, index, offset):
        n = self.d["nodes"][index]
        offset = offset + n.get("translation", [0, 0, 0])
        if "mesh" in n:
            for prim in self.d["meshes"][n["mesh"]]["primitives"]:
                pts = self.array(prim["attributes"]["POSITION"])
                if "rotation" in n:
                    assert n["rotation"] == [0, 1, 0, 0]
                    pts = pts * [-1, 1, -1]
                yield n["name"], pts + offset, self.array(prim["indices"]).reshape(-1, 3)
        for c in n.get("children", []):
            yield from self.visit(c, offset)

    def read(self):
        for n in self.d["scenes"][0]["nodes"]:
            yield from self.visit(n, np.zeros(3))


def run():
    car = Model("../../cars_v2/out/van_v2")
    van = list(car.read())
    p = np.vstack([p for _, p, _ in van])
    print("Van bounds", p.min(0), p.max(0))
    hw = p[:, 0].max()
    assert hw < 1.18 and p[:, 1].max() < 1.97
    assert {"SignQueue", "Diner", "Chopsticks", "Kaisendon", "Mooring"} <= Model("port").nodes.keys()
    assert {"Timetable", "Office"} <= Model("island").nodes.keys()
    assert {"Wand", "Toothpick", "Slip", "Goat", "Gull"} <= Model("props").nodes.keys()
    ship = Model("ship")
    assert {"CarDeck", "SunDeck", "Ramp", "StairSpeaker"} <= ship.nodes.keys()
    ramp = ship.nodes["Ramp"]
    angle = ramp["extras"]["open"]
    run = 6 * np.cos(angle)
    rise = -6 * np.sin(angle)
    print("run and rise", run, rise)
    floor = -1
    ceiling = 10
    shoulder = 12
    for name, p, f in ship.read():
        t = p[f]
        lo, hi = t.min(1), t.max(1)
        center = (lo[:, 0] < hw) & (hi[:, 0] > -hw) & (lo[:, 2] < 48)
        if name == "Ramp":
            if center.any():
                floor = max(floor, hi[center, 1].max())
            shoulder = min(shoulder, np.min(np.abs(t[hi[:, 1] > 0.03, :, 0]), initial=12))
            continue
        high = center & (hi[:, 1] > 0.05)
        if high.any():
            ceiling = min(ceiling, lo[high, 1].min())
        if center.any():
            floor = max(floor, hi[center & ~high, 1].max(initial=-1))
    print("entry half-width", shoulder, "floor fittings <=", floor, "overhead >=", ceiling)
    assert shoulder > 3 and floor < 0.022 and ceiling > 4.2
    # Lower envelope of the body every centimetre, excluding rolling tyres.
    body = np.vstack([p for n, p, _ in van if not n.startswith("Wheel")])
    idx = np.floor(body[:, 2] * 100).astype(int) + 300
    y = np.full(601, 8.0)
    np.minimum.at(y, idx, body[:, 1])
    z = (np.arange(601) - 299.5) * 0.01

    for slope in [1, -1]:

        def road(t):
            return np.clip(slope * t / run, 0, 1) * rise

        low = 10
        roof = 0
        for s in np.arange(-13, 13, 0.01):
            a = 0
            for i in range(4):
                back = road(s - 1.465 * np.cos(a))
                a = -np.arcsin((road(s + 1.535 * np.cos(a)) - back) / 3)
            b = back - 1.465 * np.sin(a) + 0.013
            low = min(
                low,
                (b + np.cos(a) * y - np.sin(a) * z - road(s + z * np.cos(a) + y * np.sin(a))).min()
                - floor
                - 0.001,
            )
            roof = max(roof, b + 1.963 + 2.55 * abs(np.sin(a)) - rise)
        print("slope", slope, "belly margin", low, "roof margin", ceiling - roof)
        assert low > 0.03 and ceiling - roof > 2
    for m, k in [("Goat", "graze"), ("Gull", "flap")]:
        model = Model("props")
        mesh = model.d["meshes"][model.nodes[m]["mesh"]]
        assert mesh["extras"]["targetNames"] == [k]
        for a in (0, 1) if m == "Goat" else (-1, 0, 1):
            p = np.vstack(
                [
                    model.array(o["attributes"]["POSITION"]) + a * model.array(o["targets"][0]["POSITION"])
                    for o in mesh["primitives"]
                ]
            )
            print(m, a, "bounds", p.min(0), p.max(0))


if __name__ == "__main__":
    run()
