"""Rebuild HM-002 geometry at each edit time. Test actual deformed vertices.

A cutaway has no front glass. The wheel test distinguishes the spaces between
rungs from the running surface of the solid version. Whiskers are included.
"""

import argparse
from collections import defaultdict
from multiprocessing import get_context
from timeline import *
import shots, acting_hm, props
from pet import hamster


def pet_mesh(s, *args, **kw):
    v = hamster(s, *args, **kw)
    s.pets = getattr(s, "pets", []) + [v]
    return v


def register(fn, name):
    def wrapper(s, p, *args, **kw):
        mat = s.transform.copy()
        angle = 0
        if name == "wheel":
            radius = args[0] if args else props.SMALL
            wire = args[1] if len(args) > 1 else False
            angle = args[2] if len(args) > 2 else 0
            params = (radius, wire, angle)
        else:
            params = args
        s.obstacles = getattr(s, "obstacles", []) + [
            (name, s.origin + mat @ p, mat, params)
        ]
        return fn(s, p, *args, **kw)

    return wrapper


def rods(s, y, spacing=0.116, center=0, h=0.78, count=5):
    s.obstacles = getattr(s, "obstacles", []) + [
        (
            "bars",
            s.origin + s.transform @ [center, y, 0],
            s.transform,
            (spacing, h, count),
        )
    ]
    return bars(s, y, spacing, center, h, count)


bars = props.bars


def geometry(s, cam, w, ss=None):
    for v in getattr(s, "pets", []):
        if scene not in (
            "emerge",
            "spin",
            "fall",
            "land",
            "solid",
            "free",
            "tunnel",
            "deep",
            "more",
        ):
            log["floor"].append(float(v[:, 2].min()))
        for name, p, mat, params in getattr(s, "obstacles", []):
            x, y, z = ((v - p) @ np.linalg.inv(mat).T).T
            if name == "bars":
                step, h, n = params
                mask = (z >= 0) & (z < h) & (abs(y) < 0.018)
                if mask.any():
                    a = x[mask]
                    d = (
                        np.hypot(a - np.clip(np.round(a / step), -n, n) * step, y[mask])
                        - 0.007
                    )
                    log["bars"].append(float(min(d)))
            elif name == "wheel":
                r, wire, angle = params
                mask = abs(y) < 0.14
                if not mask.any():
                    continue
                X = x[mask]
                Z = r - z[mask]
                dist = np.hypot(X, Z)
                if wire:
                    b = np.round((np.arctan2(X, Z) - angle) * 8 / pi) * pi / 8 + angle
                    d = (
                        np.hypot(
                            X - (r + 0.008) * np.sin(b), Z - (r + 0.008) * np.cos(b)
                        )
                        - 0.008
                    )
                    log["rung"].append(float(d.min()))
                else:
                    d = np.maximum(r - dist, dist - r - 0.02)
                    log["tread"].append(float(d.min()))
            else:

                def box(a, b, c, l, m, n):
                    log["house"].append(
                        float(
                            np.maximum.reduce(
                                [
                                    abs(x - a) - l / 2,
                                    abs(y - b) - m / 2,
                                    abs(z - c) - n / 2,
                                ]
                            ).min()
                        )
                    )

                for i in (-1, 1):
                    box(i * 0.37, 0, 0.156, 0.026, 0.54, 0.312)
                box(0, 0.26, 0.156, 0.74, 0.027, 0.312)
                box(0, -0.26, 0.282, 0.74, 0.027, 0.06)
                for a, l in [(-0.235, 0.27), (0.255, 0.23)]:
                    box(a, -0.26, 0.126, l, 0.027, 0.252)
                box(-0.066, 0.136, 0.156, 0.024, 0.25, 0.312)
                box(0.232, 0.022, 0.156, 0.25, 0.023, 0.312)
                if not params or params[0] == 0:
                    box(0, 0, 0.338, 0.81, 0.57, 0.044)
    return Captions(Image.new("RGB", (27, 48)))


def setup():
    for mod in (props, shots, acting_hm):
        mod.hamster = pet_mesh
        mod.photograph = geometry
        mod.bars = rods
        mod.hide = register(props_hide, "hide")
        mod.wheel = register(props_wheel, "wheel")


props_hide = props.hide
props_wheel = props.wheel


def test(i):
    global scene, log
    t = i / 15
    scene = cue(t)[0]
    log = defaultdict(list)
    acting_hm.draw(t, 27)
    return [i, scene, {name: min(values) for name, values in log.items()}]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--stride", type=int, default=1)
    p.add_argument("--jobs", type=int, default=3)
    args = p.parse_args()
    with get_context("fork").Pool(args.jobs, initializer=setup) as pool:
        results = pool.map(test, range(0, round(15 * D), args.stride), chunksize=10)
    (WORK / f"contacts{args.stride}.json").write_text(json.dumps(results))
    for key in NAMES:
        flags = {}
        for _, k, data in results:
            if k == key:
                for item, d in data.items():
                    if d < -0.0002:
                        flags[item] = round(min(flags.get(item, 0), d), 6)
        if flags:
            print(key, flags)
