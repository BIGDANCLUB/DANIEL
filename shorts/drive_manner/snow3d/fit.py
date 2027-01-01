"""Read body panels in the closed pose, in glTF metres."""

import json
from pathlib import Path
import numpy as np


def panels(van):
    path = "cars_v2/out/van_v2.glb" if van else "exit3d/out/mob2_compact.glb"
    data = (Path(__file__).resolve().parents[1] / path).read_bytes()
    end = 20 + int.from_bytes(data[12:16], "little")
    g = json.loads(data[20:end])

    def get(idx):
        a = g["accessors"][idx]
        v = g["bufferViews"][a["bufferView"]]
        w = 3 if a["type"] == "VEC3" else 1
        t = np.dtype({5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}[a["componentType"]])
        return np.ndarray(
            (a["count"], w),
            t,
            data,
            end + 8 + v.get("byteOffset", 0) + a.get("byteOffset", 0),
            (v.get("byteStride", w * t.itemsize), t.itemsize),
        )

    def read(i, p):
        n = g["nodes"][i]
        p = p + np.array(n.get("translation", [0.0, 0.0, 0.0]))
        if "mesh" in n:
            for prim in g["meshes"][n["mesh"]]["primitives"]:
                yield n["name"], g["materials"][prim["material"]]["name"], get(
                    prim["attributes"]["POSITION"]
                ) + p, get(prim["indices"]).reshape(-1, 3)
        for child in n.get("children", []):
            yield from read(child, p)

    for i in g["scenes"][0]["nodes"]:
        yield from read(i, np.zeros(3))


def height_map(van):
    from embreex import rtcore_scene, mesh_construction

    scene = rtcore_scene.EmbreeScene()
    verts, faces = [], []
    base = 0
    for n, m, p, f in panels(van):
        if (
            (
                n in ("Frame", "Nose", "Screen1", "Screen-1", "Liftgate")
                and m in ("Body", "Roof", "Piano", "Windshield", "Seal")
            )
            if van
            else (n == "Greenhouse" and m in ("Paint", "Window", "Tint", "Gasket", "Lacquer"))
        ):
            verts.append(p)
            faces.append(f.astype("i") + base)
            base += len(p)
    mesh = mesh_construction.TriangleMesh(
        scene, np.concatenate(verts).astype("f"), np.concatenate(faces)
    )

    def height(x, z):
        x, z = np.broadcast_arrays(x, z)
        p = np.stack([x, np.full_like(x, 3.0), z], -1).reshape(-1, 3).astype("f")
        d = np.zeros_like(p)
        d[:, 1] = -1
        return (3 - scene.run(p, d, output=1)["tfar"]).reshape(x.shape).clip(0, 3)

    return height
