"""DM-026. Geometry in metres, Y up. Blender pipeline adapted from snow3d/common_snow.py."""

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
        occlusion(groups, 16 if name == "yard" else 24)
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
limits = dict(yard=22000000, truck=14000000, truck_far=3000000, props=5000000)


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
