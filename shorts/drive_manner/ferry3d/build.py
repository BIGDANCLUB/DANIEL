"""DM-027. Geometry in metres, Y up. Blender pipeline adapted from snow3d/common_snow.py."""

import atexit
import json
import os
import struct
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent
os.chdir(here)
Path("out").mkdir(exist_ok=True)
_work = tempfile.TemporaryDirectory(prefix=".build-", dir=here)
TMP = Path(_work.name)
# town3d creates a relative material cache on import. Keep it in the same sandbox.
os.chdir(TMP)
atexit.register(os.chdir, here)
for k in ("HOME", "TMP", "TEMP", "TMPDIR", "XDG_CACHE_HOME"):
    os.environ[k] = str(TMP)
os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", OMP_THREAD_LIMIT="1")
import bpy

sys.path.insert(0, str(here.parent / "hoso3d"))
from common import (
    Image,
    ImageDraw,
    Random,
    S,
    V,
    X,
    Y,
    Z,
    basics,
    beam,
    box,
    cos,
    cyl,
    disc,
    ell,
    flatten,
    font,
    ink,
    mat,
    node,
    np,
    occlusion,
    panel,
    photo,
    pi,
    pose,
    rgb,
    ring,
    rx,
    ry,
    rz,
    sin,
    surface,
    tau,
    tube,
)
from mesh import torus, lathe, quad, add, sheet, plane, unit, cube, bez


def axes(p):
    return np.asarray(p)[..., [0, 2, 1]] * [1, -1, 1]


def scene(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups = {k: flatten(chunks) for k, chunks in S.objects.items()}
    S.objects.clear()
    count = sum(len(b[2]) for b in groups.values())
    print(count, "triangles", flush=True)
    if name == "props":
        for obj in S.pivots:
            occlusion({k: b for k, b in groups.items() if k[0] == obj}, 32)
    else:
        occlusion(groups, 16 if name != "props" else 24)
    palette = {k: bpy.data.materials.new(k) for k in S.materials}
    objects = {}
    for o in ["World", *S.pivots]:
        parts = [(m, b) for (obj, m), b in groups.items() if obj == o]
        mesh = None
        pivot = S.pivots.get(o, V([0, 0, 0]))
        if parts:
            mesh = bpy.data.meshes.new(o)
            pos, norm, faces, uv, col, slots = [], [], [], [], [], []
            offset = 0
            for j, (m, (p, n, f, u, c, _)) in enumerate(parts):
                mesh.materials.append(palette[m])
                pos.append(p - pivot)
                norm.append(n)
                faces.append(f + offset)
                offset += len(p)
                uv.append(u * [1, -1] + [0, 1])
                col.append(np.clip(c, 0, 1))
                slots.append(np.full(len(f), j, "i"))
            tris = np.concatenate(faces)
            mesh.from_pydata(axes(np.concatenate(pos)).tolist(), [], tris.tolist(), shade_flat=False)
            mesh.polygons.foreach_set("material_index", np.concatenate(slots))
            if any(S.bind[k] for k, b in parts):
                uvmap = mesh.uv_layers.new(name="UVMap")
                uvmap.data.foreach_set("uv", np.concatenate(uv)[tris].astype("f").ravel())
            colors = mesh.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
            rgba = np.ones((offset, 4), "f")
            rgba[:, :3] = np.concatenate(col)
            colors.data.foreach_set("color", rgba.ravel())
            mesh.update()
            if o not in keys:
                mesh.normals_split_custom_set_from_vertices(axes(np.concatenate(norm)).tolist())
        ob = objects[o] = bpy.data.objects.new(o, mesh)
        bpy.context.collection.objects.link(ob)
        parent = S.parents.get(o)
        if parent:
            ob.parent = objects[parent]
        if o in keys:
            ob.shape_key_add(name="Basis")
            for key, coords in keys[o].items():
                target = ob.shape_key_add(name=key)
                target.value = 0
                assert len(target.data) == len(coords)
                target.data.foreach_set("co", axes(coords - pivot).astype("f").ravel())
        ob.location = axes(pivot - S.pivots.get(parent, 0))
    file = TMP / (name + ".glb")
    bpy.ops.export_scene.gltf(
        filepath=str(file),
        export_format="GLB",
        export_yup=True,
        export_animations=False,
        export_morph=True,
        export_morph_normal=True,
        export_try_sparse_sk=False,
        export_lights=False,
        export_cameras=False,
        export_vertex_color="ACTIVE",
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
    )
    package(file)


def package(path):
    """Keep Blender's accessors, transforms and hierarchy. Bind town3d PBR and pack vertex tints."""
    raw = path.read_bytes()
    end = 20 + int.from_bytes(raw[12:16], "little")
    doc = json.loads(raw[20:end])
    src = raw[end + 8 :]
    buf = bytearray()
    views, acc, tex, ext = [], [], {}, set()

    def append(b, **kw):
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(b), **kw))
        buf.extend(b)
        buf.extend(bytes(-len(buf) % 4))
        return len(views) - 1

    for i, material in enumerate(doc["materials"]):
        m = material["name"]
        doc["materials"][i] = S.materials[m]
        ext.update(S.materials[m].get("extensions", {}))
        for loc, key in S.bind[m]:
            if key not in tex:
                tex[key] = len(tex)
                b = S.maps[key]
                doc.setdefault("images", []).append(
                    {
                        "name": key,
                        "bufferView": append(b),
                        "mimeType": "image/png" if b.startswith(b"\x89PNG") else "image/jpeg",
                    }
                )
                doc.setdefault("textures", []).append({"source": tex[key]})
            loc["index"] = tex[key]
    if ext:
        doc["extensionsUsed"] = sorted(ext)
    linked = {}
    for mesh in doc["meshes"]:
        for prim in mesh["primitives"]:
            attrs = prim["attributes"]
            assert "COLOR_0" in attrs
            if not S.bind[doc["materials"][prim["material"]]["name"]]:
                attrs.pop("TEXCOORD_0", None)
            for obj, k in [(prim, "indices")] + [
                (a, k) for a in [attrs, *prim.get("targets", [])] for k in a
            ]:
                index = obj[k]
                if index not in linked:
                    item = doc["accessors"][index].copy()
                    v = doc["bufferViews"][item["bufferView"]]
                    start = v.get("byteOffset", 0)
                    b = src[start : start + v["byteLength"]]
                    assert not item.get("byteOffset") and "byteStride" not in v
                    if k == "COLOR_0":
                        t = item["componentType"]
                        col = (
                            np.frombuffer(b, {5126: "<f4", 5123: "<u2", 5121: "u1"}[t])
                            / {5126: 1, 5123: 65535, 5121: 255}[t]
                        )
                        b = (col.clip(0, 1) * 255).round().astype("u1").tobytes()
                        item.update(componentType=5121, normalized=True)
                    item["bufferView"] = append(b, target=34963 if k == "indices" else 34962)
                    linked[index] = len(acc)
                    acc.append(item)
                obj[k] = linked[index]
    # Mesh instances share the same baked geometry.
    for name, transforms in repeats.items():
        base = next(n for n in doc["nodes"] if n["name"] == name)
        for i, (x, y, z, angle) in enumerate(transforms):
            owner = next(n for n in doc["nodes"] if n["name"] == S.parents[name])
            owner["children"].append(len(doc["nodes"]))
            doc["nodes"].append(
                dict(
                    name=name + "_" + str(i + 2),
                    mesh=base["mesh"],
                    translation=[x, y, z],
                    rotation=[0, sin(angle / 2), 0, cos(angle / 2)],
                )
            )
    for item in doc["nodes"]:
        if item["name"] in extras:
            item["extras"] = extras[item["name"]]
    doc.update(accessors=acc, bufferViews=views, buffers=[{"byteLength": len(buf)}])
    j = json.dumps(doc, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    size = 28 + len(j) + len(buf)
    print(path.name, size, "bytes", flush=True)
    assert size <= limits[path.stem]
    path.write_bytes(
        struct.pack("<4sIIII", b"glTF", 2, size, len(j), 0x4E4F534A)
        + j
        + struct.pack("<II", len(buf), 0x004E4942)
        + buf
    )
    path.replace(here / "out" / path.name)


keys, repeats, extras = {}, {}, {}
limits = dict(port=20000000, ship=20000000, island=16000000, props=12000000)


def start():
    S.reset()
    keys.clear()
    repeats.clear()
    extras.clear()
    basics()


def instances(name, positions, make):
    x, y, z, a = positions[0]
    with node(name, (x, y, z), ry(a)):
        make()
    repeats[name] = [(u, v, w, b - a) for u, v, w, b in positions[1:]]


from common import pot, texture
from math import sqrt, atan2

E, P, N, K, B, W, G, D = (
    "Enamel",
    "Powder coat",
    "Nickel",
    "Graphite",
    "Rubber",
    "Plank",
    "Glass",
    "Concrete",
)
navy, teal, red, gold, ivory, orange = "112e50", "008d99", "ca3626", "ffb725", "f7faf5", "ff531b"
sides = [-1, 1]


def setup():
    start()
    photo(W, "lacquered_cherry_wood", 640, 1.45, 0.44)
    photo(D, "concrete_floor_01", 768, 4.5, 0.87)
    mat(G, "14334b", 0.145, 0.32, coat=0.5)
    mat("Light", "fff7dd", 0.22, em="fff3c4", glow=3, ao=0)
    mat("Rope", "ceb285", 0.93)
    mat("Chrome", "d9e3ec", 0.19, 0.84)
    mat("Paint", rough=0.33, metal=0.08, coat=0.23)
    mat("Livery", rough=0.42, both=True)
    mat("Ruby", "ec2415", 0.21, em="ff1c05", glow=2)


def art(name, w, h, bg, lines, border=None, **kw):
    im = Image.new("RGB", (w, h), "#" + bg)
    d = ImageDraw.Draw(im)
    if border:
        k = max(3, int(min(w, h) * 0.025))
        d.rounded_rectangle((k, k, w - k, h - k), k * 2, outline="#" + border, width=k)
    for x, y, s, t, c in lines:
        d.text((w * x, h * y), t, "#" + c, font(s, "Black"), anchor="mm")
    ink(name, im, **kw)


def board(m, x, y, z, w, h, a=pi, c=navy, d=0.06):
    with pose((x, y, z), ry(a)):
        box(P, 0, 0, -d / 2, w + 0.04, h + 0.04, d, min(0.018, d * 0.25), c)
        panel(m, 0, 0, max(0.002, w * 0.001), w, h)


def rod(a, b, r, c=1, m=P, n=8):
    tube(m, [a, b], r, n, c)


def bollard(x, z):
    box(K, x, 0.052, z, 0.69, 0.104, 0.6, 0.035)
    for i in sides:
        for j in sides:
            cyl(N, x + i * 0.25, 0.114, z + j * 0.21, 0.035, 0.036, 6)
    lathe(
        P,
        x,
        0,
        z,
        [
            (0.244, 0.098),
            (0.18, 0.17),
            (0.15, 0.451),
            (0.244, 0.479),
            (0.246, 0.535),
            (0.217, 0.56),
            (0, 0.56),
        ],
        20,
        gold,
    )
    torus(K, x, 0.22, z, 0.17, 0.02, 20)


def pier(x0, x1, z, d):
    box(D, (x0 + x1) / 2, -2.5, z, (x1 - x0), 5, d, 0.02, "a6aaab")
    for s in sides:
        for i in range(int(d / 2)):
            box(
                P,
                x0 + 0.1 if s < 0 else x1 - 0.1,
                0.09,
                z - d / 2 + 1 + 2 * i,
                0.2,
                0.18,
                1.98,
                c=[gold, "323338"][i % 2],
            )
        for i in range(int(d / 6)):
            with pose((x0 if s < 0 else x1, -1.45, z - d / 2 + 3 + i * 6), ry(pi / 2 * s)):
                ring(B, 0, 0, 0.14, 0.52, 0.17, n=18)
                for j in sides:
                    rod((j * 0.4, 0.34, 0.16), (j * 0.56, 1.4, 0), 0.032, m=K)


def buoy(x, y, z, a=pi):
    with pose((x, y, z), ry(a)):
        ring(E, 0, 0, 0, 0.31, 0.088, orange)
        ring("Rope", 0, 0, -0.02, 0.435, 0.012)
        for j in range(4):
            with pose(r=rz(pi * 0.5 * j + pi / 4)):
                t = np.linspace(-0.18, 0.18, 6)
                tube(E, np.stack([0.31 * np.sin(t), 0.31 * np.cos(t), 0 * t], 1), 0.091, 10, ivory)
                for s in sides:
                    rod((0.046 * s, 0.38, 0), (0.046 * s, 0.446, -0.02), 0.014, ivory)
