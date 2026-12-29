"""Build and validate both Blender assets, then replace the published pair."""

import argparse
import ctypes as ct
import json
import os
import struct
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
TMP = ROOT / ".tmp"
OUT = ROOT / "out"
for folder in (TMP, OUT):
    folder.mkdir(exist_ok=True)
os.environ.update(TMPDIR=str(TMP), HOME=str(TMP), OPENBLAS_NUM_THREADS="1")
sys.dont_write_bytecode = True
import bpy
import numpy as np

from body import AXLES, RADIUS, shell
from cabin import cabin, seats_data
from geometry import PALETTE, car, linear
from lights import lights
from marking import artwork
from wheels import running_gear


def ambient(points, normals, triangles, samples):
    """Use the minivan's cosine-weighted visibility integral. All writes stay local."""
    src = ROOT.parent / "cars3d/shade.cpp"
    lib = TMP / "shade.so"
    if not lib.exists() or lib.stat().st_mtime < src.stat().st_mtime:
        subprocess.run(
            [
                "g++",
                "-O3",
                "-std=c++17",
                "-fopenmp",
                "-ffast-math",
                "-shared",
                "-fPIC",
                str(src),
                "-o",
                str(lib),
            ],
            check=True,
        )
    native = ct.CDLL(str(lib))
    p, n, f = [
        np.ascontiguousarray(np.concatenate(v), dtype=t)
        for v, t in ((points, "f"), (normals, "f"), (triangles, "i"))
    ]
    count = len(p)
    out = np.zeros((count, 2), "f")
    native.bake.restype = None
    native.bake(count, len(f), *[ct.c_void_p(a.ctypes.data) for a in [p, n, f, out]], samples)
    value = np.clip(out[:, 0] * (4 / samples), 0, 1)
    a, b, c = f.T
    u = np.r_[a, b, c, b, c, a]
    v = np.r_[b, c, a, a, b, c]
    w = 1 / (0.01 + np.linalg.norm(p[u] - p[v], axis=1))
    total = np.maximum(0.0001, np.bincount(u, w, minlength=count))
    for i in range(3):
        value = 0.6 * value + 0.4 * np.bincount(u, w * value[v], minlength=count) / total
    return value


def finish(path, samples):
    """Retain Blender geometry and node transforms. Package PBR, lettering and occlusion."""
    raw = path.read_bytes()
    end = 20 + int.from_bytes(raw[12:16], "little")
    data = json.loads(raw[20:end])
    binary = bytearray(raw[end + 8 :])
    access = data["accessors"]
    views = data["bufferViews"]

    def append(b, **kw):
        binary.extend(bytes((-len(binary)) % 4))
        views.append(dict(buffer=0, byteOffset=len(binary), byteLength=len(b), **kw))
        binary.extend(b)
        return len(views) - 1

    def read(index):
        a = access[index]
        block = views[a["bufferView"]]
        size = 1 if a["type"] == "SCALAR" else 3
        dtype = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}[a["componentType"]]
        return (
            np.frombuffer(
                binary,
                dtype,
                offset=block.get("byteOffset", 0) + a.get("byteOffset", 0),
                count=a["count"] * size,
            )
            .reshape(-1, 3)
            .copy()
        )

    for mat in data["materials"]:
        name = mat["name"]
        color, metal, rough, alpha, coat = PALETTE[name]
        mat.clear()
        mat["name"] = name
        pbr = {
            "metallicFactor": metal,
            "roughnessFactor": rough,
            "baseColorFactor": [*linear(color), alpha],
        }
        mat["pbrMetallicRoughness"] = pbr
        if coat:
            mat["extensions"] = {
                "KHR_materials_clearcoat": {"clearcoatFactor": coat, "clearcoatRoughnessFactor": 0.14}
            }
        if alpha < 1:
            mat["alphaMode"] = "BLEND"
            if name in ("Window", "Windshield"):
                mat["doubleSided"] = True
        if name == "Marking":
            pbr["baseColorTexture"] = {"index": 0}
            mat.update(alphaMode="MASK", alphaCutoff=0.38)
        if name == "Day running":
            mat["emissiveFactor"] = [0.28, 0.31, 0.36]
    data["extensionsUsed"] = ["KHR_materials_clearcoat"]
    data["images"] = [
        {"name": "Original stencil", "bufferView": append(artwork()), "mimeType": "image/png"}
    ]
    data["textures"] = [{"source": 0, "sampler": 0}]
    data["samplers"] = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071}]
    spans = []
    count = 0
    points, normals, triangles = [], [], []
    by_node = {}
    collapsed = opposed = 0
    all_min, all_max = np.full(3, np.inf), np.full(3, -np.inf)
    for node in data["nodes"]:
        name = node["name"]
        if name in car.userdata:
            node["extras"] = car.userdata[name]
        if "mesh" not in node:
            continue
        origin = np.array(car.origins[name], dtype="f")
        by_node[name] = 0
        for prim in data["meshes"][node["mesh"]]["primitives"]:
            m = data["materials"][prim["material"]]["name"]
            attrs = prim["attributes"]
            p = read(attrs["POSITION"]) + origin
            n = read(attrs["NORMAL"])
            f = read(prim["indices"]).astype("i")
            all_min = np.minimum(all_min, p.min(0))
            all_max = np.maximum(all_max, p.max(0))
            by_node[name] += len(f)
            xyz = p[f]
            cross = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
            area = np.linalg.norm(cross, axis=1) / 2
            collapsed += int((area < 1e-12).sum())
            opposed += int(((np.sum(cross * n[f].mean(axis=1), axis=1) < 0) & (area > 1e-12)).sum())
            if m != "Marking":
                attrs.pop("TEXCOORD_0", None)
            if not samples or PALETTE[m][3] < 1 or m == "Marking":
                continue
            points.append(p)
            normals.append(n)
            triangles.append(f + count)
            spans.append((attrs, m, slice(count, count + len(p))))
            count += len(p)
    if samples:
        ao = ambient(points, normals, triangles, samples)
        height = np.concatenate(points)[:, 1]
        for attrs, m, span in spans:
            base = (
                0.32 if m in ("Paint", "Stripe", "Frost", "Chrome", "Alloy", "Satin", "Graphite") else 0.2
            )
            if m in (
                "Lamp core",
                "Flare",
                "Reflector",
                "Brake strip",
                "Headlamp",
                "Stop",
                "Indicator",
                "Prism",
            ):
                base = 0.7
            visibility = base + (1 - base) * ao[span] ** 0.84
            if m == "Plate":
                visibility[:] = 0.98
            if m == "Frost":
                # A soft, milky centre and shaded upper edge on the privacy film.
                h = height[span]
                visibility *= np.interp(
                    h, [1.27, 1.32, 1.49, 1.65, 1.715, 1.78], [0.43, 0.67, 0.87, 0.79, 0.53, 0.4]
                )
            packed = np.full((len(visibility), 4), 255, "u1")
            packed[:, :3] = np.rint(visibility[:, None] * 255)
            idx = append(packed.tobytes(), target=34962)
            attrs["COLOR_0"] = len(access)
            access.append(
                {
                    "bufferView": idx,
                    "componentType": 5121,
                    "normalized": True,
                    "count": len(visibility),
                    "type": "VEC4",
                }
            )
    # Strip unused UV buffers from Blender's mixed-material meshes.
    used = {}
    newviews = {}
    for mesh in data["meshes"]:
        for prim in mesh["primitives"]:
            for obj, key in [(prim, "indices"), *[(prim["attributes"], k) for k in prim["attributes"]]]:
                old = obj[key]
                if old not in used:
                    a = access[old]
                    used[old] = len(used)
                    a["bufferView"] = newviews.setdefault(a["bufferView"], len(newviews))
                obj[key] = used[old]
    data["accessors"] = [access[i] for i in used]
    img = data["images"][0]
    img["bufferView"] = newviews.setdefault(img["bufferView"], len(newviews))
    packed = bytearray()
    for i in newviews:
        block = views[i]
        start = block["byteOffset"]
        block["byteOffset"] = len(packed)
        packed.extend(binary[start : start + block["byteLength"]])
        packed.extend(bytes(-len(packed) % 4))
    data["bufferViews"] = [views[i] for i in newviews]
    data["buffers"][0]["byteLength"] = len(packed)
    meta = json.dumps(data, separators=(",", ":"), ensure_ascii=False).encode()
    meta += b" " * (-len(meta) % 4)
    total = 28 + len(meta) + len(packed)
    path.write_bytes(
        struct.pack("<4sIIII", b"glTF", 2, total, len(meta), 0x4E4F534A)
        + meta
        + struct.pack("<II", len(packed), 0x004E4942)
        + packed
    )
    stats = {
        "triangles": sum(by_node.values()),
        "bytes": total,
        "min": all_min.round(6).tolist(),
        "max": all_max.round(6).tolist(),
        "parts": by_node,
        "ao_samples": samples,
        "degenerateTriangles": collapsed,
        "opposedNormals": opposed,
    }
    print(
        path.name,
        stats["triangles"],
        "triangles,",
        total,
        "bytes, bounds",
        stats["min"],
        stats["max"],
        "degenerate",
        collapsed,
        "opposed",
        opposed,
        flush=True,
    )
    return stats


def generate(name, far, samples):
    car.clear(far)
    shell()
    wheels = running_gear()
    cabin()
    lights()
    seats = seats_data(wheels)
    car.userdata["World"] = {
        "size": seats["size_m"],
        "radius": RADIUS,
        "axles": list(AXLES),
        "far": far,
        "wheelNodes": wheels,
        "driver_hip": seats["driver_hip"],
        "passenger_hip": seats["passenger_hip"],
        "floor_y": seats["floor_y"],
        "steering_center": seats["steering_center"],
        "steering_axis": seats["steering_axis"],
        "steering_radius": seats["steering_radius"],
        "steering_node": seats["steering_node"],
    }
    car.to_blender()
    path = TMP / (name + ".glb")
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format="GLB",
        export_yup=True,
        export_animations=False,
        export_cameras=False,
        export_lights=False,
        export_normals=True,
        export_texcoords=True,
        export_materials="EXPORT",
    )
    stats = finish(path, samples)
    if stats["triangles"] > (20000 if far else 400000) or stats["bytes"] > 40000000:
        raise ValueError(f"Geometry budget exceeded for {path.name}")
    return stats, seats


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--samples", type=int, default=256)
    cli.add_argument("--ready", help="one-line release note")
    args = cli.parse_args()
    stats = {}
    for far in (False, True):
        name = "ambulance_far" if far else "ambulance"
        stats[name], seats = generate(name, far, min(args.samples, 64) if far else args.samples)
    for name, data in [
        (
            "seats",
            {
                "units": "m",
                "up": "+Y",
                "forward": "+Z",
                "left": "+X",
                "right": "-X",
                "origin": "ground at body center",
                "cars": {"ambulance": seats},
            },
        ),
        ("stats", stats),
    ]:
        (TMP / (name + ".json")).write_text(json.dumps(data, indent=2) + "\n")
    subprocess.run(["node", "validate.cjs", str(TMP)], check=True)
    for item in ("seats.json", "stats.json", "ambulance_far.glb", "ambulance.glb"):
        (TMP / item).replace(OUT / item)
    if args.ready:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        with open("READY.md", "a") as f:
            f.write(
                f"- {now}　{args.ready}　通常 {stats['ambulance']['triangles']:,} 面、遠景 {stats['ambulance_far']['triangles']:,} 面\n"
            )


if __name__ == "__main__":
    main()
