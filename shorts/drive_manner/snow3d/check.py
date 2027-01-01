"""Check the actual GLB meshes, controls and supports against the closed car models."""

import sys
from pathlib import Path
import json
import numpy as np
from fit import height_map, panels

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "town3d/.cache/packages"))
from embreex import rtcore_scene, mesh_construction


def read(name):
    data = (here / "out" / (name + ".glb")).read_bytes()
    end = 20 + int.from_bytes(data[12:16], "little")
    doc = json.loads(data[20:end])

    def get(idx):
        a = doc["accessors"][idx]
        v = doc["bufferViews"][a["bufferView"]]
        dt = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}[a["componentType"]]
        return np.frombuffer(
            data,
            dt,
            offset=end + 8 + v.get("byteOffset", 0),
            count=a["count"] * (3 if a["type"] == "VEC3" else 1),
        ).reshape(-1, 3)

    assert len(data) <= 25000000
    names = {n["name"]: n for n in doc["nodes"]}
    assert len(names) == len(doc["nodes"])
    return doc, names, get


def batch(p, f, origin, direction):
    scene = rtcore_scene.EmbreeScene()
    obj = mesh_construction.TriangleMesh(scene, p.astype("f"), f.astype("i"))
    return scene.run(np.ascontiguousarray(origin, "f"), np.ascontiguousarray(direction, "f"), output=1)[
        "tfar"
    ]


def check(van):
    g, n, get = read("vansnow" if van else "compactsnow")
    m = g["meshes"][n["RoofSnow"]["mesh"]]
    assert not any(m["weights"])
    pr = m["primitives"][0]
    p = get(pr["attributes"]["POSITION"])
    f = get(pr["indices"])
    shapes = {k: p + get(t["POSITION"]) for k, t in zip(m["extras"]["targetNames"], pr["targets"])}
    H = height_map(van)

    def height(a, x, z):
        o = np.stack([x, np.zeros_like(x), z], 1)
        d = np.tile([0.0, 1.0, 0.0], (len(x), 1))
        return batch(a, f, o, d), 4 - batch(a, f, o + 4 * d, -d)

    x, z = np.meshgrid(np.linspace(-0.5, 0.5, 41), np.linspace(-1.5 if van else -0.86, 0.15, 62))
    x, z = x.ravel(), z.ravel()
    _, top = height(p, x, z)
    _, thin = height(shapes["thin"], x, z)
    base = H(x, z)
    print(
        "roof depth 1/50/99%, metres",
        np.percentile(top - base, [1, 50, 99]),
        "thin median",
        np.median(thin - base),
    )
    if van:
        assert 0.35 < np.median(top - base) < 0.40
        assert {"GlassFrost", "HeadSnow", "SideSnow", "RoofLeft", "SnowWiper", "WiperTip"} <= n.keys()
        assert n["SnowWiper"]["children"] == [g["nodes"].index(n["WiperTip"])]
        path = [p] + [
            shapes[k] for k in ["creepContact", "creep", "foldContact", "fold", "slideContact", "slide"]
        ]
        samples = []
        for a, b in zip(path, path[1:]):
            for t in [0, 0.25, 0.5, 0.75, 1]:
                q = a * (1 - t) + b * t
                x, z = np.meshgrid(
                    np.linspace(-0.55, 0.55, 31),
                    np.linspace(q[:, 2].min() + 0.225, q[:, 2].max() - 0.25, 74),
                )
                x, z = x.ravel(), z.ravel()
                under, _ = height(q, x, z)
                # Exclude the short rear roof antenna.
                samples.extend((under - H(x, z))[(z > -1.78) | (abs(x) > 0.16)])
        print("support offset 0/1/50/99/100%, metres", np.percentile(samples, [0, 1, 50, 99, 100]))
        assert np.max(np.abs(samples)) < 0.04
        glass = np.vstack([v for o, m, v, _ in panels(True) if m == "Windshield"])
        direction = np.tile([0, 1, 1], (len(glass), 1))
        hit = batch(shapes["slide"], f, glass - 0.16 * direction, direction)
        print("covered windshield vertices", np.sum(hit < 1), len(hit))
        assert np.all(hit < 1)
    assert np.median(thin - base) < 0.1


if __name__ == "__main__":
    check(False)
    check(True)
    _, n, _ = read("town")
    for a in ["Main", "Opposite", "East", "West"]:
        assert all(a + b in n for b in ["Green", "Yellow", "Red"])
    assert np.allclose(
        np.add(n["SnowTree"]["translation"], n["BranchSnow"]["translation"]), [-2, 3.417, -5.99]
    )
    g, n, get = read("props")
    assert {"Brush", "Pile", "ClumpA", "ClumpB", "ClumpC"} <= n.keys()
    for end in "ABC":
        primitive = g["meshes"][n["Clump" + end]["mesh"]]["primitives"][0]
        extent = np.ptp(get(primitive["attributes"]["POSITION"]), 0).max()
        print("Clump" + end, extent)
        assert 0.15 <= extent <= 0.40
