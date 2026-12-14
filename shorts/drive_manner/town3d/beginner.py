"""Append two shaped, conformal reflective sheets to the supplied kei. Units are metres."""

import json
import struct
import sys
from math import cos, pi, radians, sin, tan
from pathlib import Path

import numpy as np

from mesh import gridfaces, rgb, unit

SOURCE = Path("../cars3d/out/kei_yellow.glb")
OUTPUT = Path("out/kei_yellow_beginner.glb")


def read_glb(path):
    data = path.read_bytes()
    magic, version, size, n, kind = struct.unpack_from("<4sIII4s", data)
    assert (magic, version, size, kind) == (b"glTF", 2, len(data), b"JSON")
    return json.loads(data[20 : 20 + n]), bytearray(data[28 + n :])


def array(doc, binary, index):
    a = doc["accessors"][index]
    v = doc["bufferViews"][a["bufferView"]]
    assert "byteStride" not in v
    length = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
    return np.frombuffer(
        binary,
        {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]],
        a["count"] * length,
        offset=v.get("byteOffset", 0) + a.get("byteOffset", 0),
    ).reshape(-1, length)


def silhouette(inset):
    # Half of the 116 x 185 mm die, from the central notch down the right edge.
    # Arcs meet the two sloping tangents and the vertical shoulder. Offset the
    # radii instead of scaling the outline to keep an even rim on the diagonals.
    a = radians(38)
    tip, shoulder, notch, foot = 15, 26, 6, 18
    top = tip + (58 - tip) / tan(a) - (tip + notch) / sin(a)
    side = 185 - foot - (58 - shoulder) / tan(a) + (foot - shoulder) / sin(a)
    path = []

    def arc(x, y, r, f, t, n):
        points = [(x + r * cos(k), y + r * sin(k)) for k in np.linspace(f, t, n)]
        if path:
            path.extend(tuple(p) for p in np.linspace(path[-1], points[0], 25)[1:-1])
        path.extend(points)

    arc(0, top, notch + inset, pi / 2, a, 12)
    arc(58 - tip, tip, tip - inset, pi + a, 2 * pi, 33)
    arc(58 - shoulder, side, shoulder - inset, 0, a, 10)
    # A line 38 degrees from the vertical has its normal 38 degrees from X.
    arc(0, 185 - foot, foot - inset, a, pi / 2, 15)
    return (np.array(path) - [0, 92.5]) * [0.001, -0.001]


def sheet(scene, direction, cx, cy):
    # The rear die is reversed in car space so yellow is always the viewer's left.
    pieces = []
    for hand, color in [(-1, "ffe000"), (1, "009557")]:
        edge = [silhouette(d) * [hand * direction, 1] for d in (0, 0.36, 5, 8)]

        def strip(rows, depths, paint, wall=False, hand=hand):
            p = np.array(rows)
            h, w = p.shape[:2]
            x, y = p.reshape(-1, 2).T
            origins = np.array([x + cx, y + cy, np.full_like(x, 2 * direction)]).T
            rays = np.zeros_like(origins)
            rays[:, 2] = -direction
            distance = scene.run(np.ascontiguousarray(origins, dtype="f"), rays.astype("f"), output=1)[
                "tfar"
            ]
            assert np.all((distance > 0.28) & (distance < 0.5))
            pos = origins + (distance - np.repeat(depths, w))[:, None] * rays
            rows = pos.reshape(h, w, 3)
            f = gridfaces(h, w, hand == 1).copy()
            if wall:
                a, b = np.gradient(rows, axis=(0, 1))
                n = unit(np.cross(b, a)).reshape(-1, 3) * (-hand)
            else:
                # Obtain smooth local normals across the contour and the split.
                delta = 0.001
                norm = []
                for axis in (0, 1):
                    points = np.array([origins + np.eye(3)[axis] * k for k in (-delta, delta)])
                    dist = scene.run(
                        points.reshape(-1, 3).astype("f"), np.tile(rays, (2, 1)).astype("f"), output=1
                    )["tfar"]
                    norm.append(np.diff(dist.reshape(2, -1), axis=0)[0] / (2 * delta))
                n = unit(np.column_stack([*norm, np.full(len(pos), direction)]))
            pieces.append((pos, n, f, np.tile(rgb(paint), (len(pos), 1))))

        strip([edge[0], edge[0]], [-0.0001, 0.00078], "1c2021", True)
        strip(edge[:2], [0.00078, 0.0011], "f2f5f5")
        strip(edge[1:3], [0.0011, 0.0011], "ffffff")
        strip(edge[2:], [0.0011, 0.0011], "101317")
        # A fan in each half is subdivided before casting onto the paint.
        rows = np.linspace(edge[-1], np.broadcast_to([0, -0.004], edge[-1].shape), 19)
        strip(rows, [0.0011] * len(rows), color)
    p, n, f, c = zip(*pieces)
    faces = np.concatenate([a + k for a, k in zip(f, np.cumsum([0] + [len(a) for a in p]))])
    points = np.concatenate(p)
    a, b, d = points[faces].transpose(1, 0, 2)
    keep = np.linalg.norm(np.cross(b - a, d - a), axis=1) > 1e-12
    return points, np.concatenate(n), faces[keep], np.concatenate(c)


def build():
    sys.path.insert(0, ".cache/packages")
    from embreex import mesh_construction, rtcore_scene

    doc, binary = read_glb(SOURCE)

    def append(a, idx=False, pos=False):
        data = a.astype("<u2" if idx else "<f4")
        doc["bufferViews"].append(
            {
                "buffer": 0,
                "byteOffset": len(binary),
                "byteLength": data.nbytes,
                "target": 34963 if idx else 34962,
            }
        )
        binary.extend(data.tobytes())
        binary.extend(bytes(-len(binary) % 4))
        info = {
            "bufferView": len(doc["bufferViews"]) - 1,
            "componentType": 5123 if idx else 5126,
            "count": len(a),
            "type": "SCALAR" if idx else "VEC3",
        }
        if pos:
            info.update(min=data.min(0).tolist(), max=data.max(0).tolist())
        doc["accessors"].append(info)
        return len(doc["accessors"]) - 1

    nodes = {n["name"]: n for n in doc["nodes"]}
    body = next(
        p
        for p in doc["meshes"][nodes["Frame"]["mesh"]]["primitives"]
        if doc["materials"][p["material"]]["name"] == "Body"
    )
    scene = rtcore_scene.EmbreeScene()
    _shape = mesh_construction.TriangleMesh(
        scene,
        array(doc, binary, body["attributes"]["POSITION"]).copy(),
        array(doc, binary, body["indices"]).reshape(-1, 3).astype("i"),
    )
    doc["materials"].append(
        {
            "name": "Reflective sheeting",
            "pbrMetallicRoughness": {"metallicFactor": 0.035, "roughnessFactor": 0.38},
            "extensions": {
                "KHR_materials_clearcoat": {"clearcoatFactor": 0.34, "clearcoatRoughnessFactor": 0.21}
            },
        }
    )
    for key, direction, x, y in [("Front", 1, -0.192, 0.708), ("Rear", -1, 0.387, 0.788)]:
        name = "Wakaba_" + key
        p, n, f, c = sheet(scene, direction, x, y)
        center = (p.max(0) + p.min(0)) * 0.5
        prim = {
            "attributes": {
                "POSITION": append(p - center, pos=True),
                "NORMAL": append(n),
                "COLOR_0": append(c),
            },
            "indices": append(f.ravel(), True),
            "material": len(doc["materials"]) - 1,
        }
        nodes["Car"]["children"].append(len(doc["nodes"]))
        doc["nodes"].append({"name": name, "mesh": len(doc["meshes"]), "translation": center.tolist()})
        doc["meshes"].append({"name": name, "primitives": [prim]})
        print(name, len(f), "triangles", center.round(4))
    doc["buffers"][0]["byteLength"] = len(binary)
    header = json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode()
    header += b" " * (-len(header) % 4)
    with OUTPUT.open("wb") as fp:
        fp.write(struct.pack("<4sIII4s", b"glTF", 2, 28 + len(header) + len(binary), len(header), b"JSON"))
        fp.write(header)
        fp.write(struct.pack("<I4s", len(binary), b"BIN\0"))
        fp.write(binary)


if __name__ == "__main__":
    build()
