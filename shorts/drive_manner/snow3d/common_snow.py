"""DM-025. Geometry in metres, Y up. Blender pipeline adapted from ramen3d/street.py."""

import json
import os
import struct
import sys
from pathlib import Path

sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent
os.chdir(here)
for folder in (".tmp", "out"):
    Path(folder).mkdir(exist_ok=True)
for k in ("HOME", "TMP", "TEMP", "TMPDIR", "XDG_CACHE_HOME"):
    os.environ[k] = str(here / ".tmp")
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
from mesh import add, sheet, plane, unit, cube, bez

TMP = here / ".tmp"


def axes(p):
    return np.asarray(p)[..., [0, 2, 1]] * [1, -1, 1]


def scene(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups = {k: flatten(chunks) for k, chunks in S.objects.items()}
    S.objects.clear()
    count = sum(len(b[2]) for b in groups.values())
    print(count, "triangles", flush=True)
    if name == "town":
        occlusion(groups, 16)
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
            doc["scenes"][0]["nodes"].append(len(doc["nodes"]))
            doc["nodes"].append(
                dict(
                    name=name + "_" + str(i + 2),
                    mesh=base["mesh"],
                    translation=[x, y, z],
                    rotation=[0, sin(angle / 2), 0, cos(angle / 2)],
                )
            )
    doc.update(accessors=acc, bufferViews=views, buffers=[{"byteLength": len(buf)}])
    j = json.dumps(doc, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    size = 28 + len(j) + len(buf)
    print(path.name, size, "bytes", flush=True)
    assert size <= 25000000
    path.write_bytes(
        struct.pack("<4sIIII", b"glTF", 2, size, len(j), 0x4E4F534A)
        + j
        + struct.pack("<II", len(buf), 0x004E4942)
        + buf
    )
    path.replace(here / "out" / path.name)


keys, repeats = {}, {}


def palette():
    S.reset()
    keys.clear()
    repeats.clear()
    basics()
    rng = np.random.default_rng(25)
    # Tileable grain. Keep the broad shading in the geometry.
    a = rng.standard_normal((512, 512))
    for i in (4, 16, 64):
        low = rng.normal(125, 17, (512 // i, 512 // i)).astype("uint8")
        a += (
            np.asarray(
                Image.fromarray(np.tile(low, (3, 3))).resize((1536, 1536), Image.Resampling.BICUBIC),
                float,
            )[512:1024, 512:1024]
            - 125
        ) / 12
    im = Image.fromarray(np.uint8(np.clip(231 + 4 * a, 0, 255))).convert("RGB")
    ink("Powder", im, tile=1.22, rough=0.88, both=True)
    mat("Drift", "e0ecfc", rough=0.9, both=True)
    mat("Steel", "768493", 0.4, 0.45)


def ripple(x, z, k=0):
    return (
        np.sin(4.7 * x + 2.67 * z + k) * 0.34
        + np.sin(9.7 * z - 6.25 * x + k) * 0.28
        + np.sin(x * 21.2 + 4.33 * z + k) * 0.155
        + np.sin(24 * z + 11 * x + k) * 0.12
        + np.sin(29.3 * x - 39.1 * z) * 0.09
        + np.sin(64 * x + 51 * z) * 0.04
    )


def shade(t):
    return rgb("96b2d4") + (rgb("f8fcff") - rgb("96b2d4")) * np.clip(0.14 + 0.91 * t, 0, 1)[..., None]


def cap(x, y, z, w, h, d, sub=None, k=None, bottom=None, matname="Powder"):
    """Snow lip. Y is the support, width and depth include the cornice."""
    k = k if k is not None else x + z + S.p[0] * 0.57 + S.p[2]
    if sub is None:
        sub = (max(1, min(19, int(w / 0.4))), 1, max(1, min(19, int(d / 0.4))))
    raw, _, f, ax = cube(sub, True)
    a = np.clip(raw, -1, 1)
    n = unit(raw - a)
    r = np.minimum([w * 0.435, h * 0.49, d * 0.435], h * np.array([1.03, 0.5, 1.03]))
    v = a * ([w / 2, h / 2, d / 2] - r) + n * r
    u, t, l = v.T
    t = t / h + 0.5
    b = ripple(u, l, k)
    edge = np.maximum(abs(u) * 2 / w, abs(l) * 2 / d) ** 5
    u = u + b * r[0] * 0.16 * edge
    l = l + ripple(l, u, k + 3) * r[2] * 0.17 * edge
    base = bottom(u, l) if bottom else 0
    v = np.stack(
        [
            u + x,
            y + base + h * (t + 0.13 * t * b - 0.04 - 0.17 * edge * (1 - t) * (0.7 + b) ** 2),
            l + z,
        ],
        1,
    )
    n = unit(n + np.stack([ripple(u, l, 1), b, ripple(l, u, 2)], 1) * 0.115)
    uv = np.einsum("ijk,ik->ij", ax, v) * [1, -1] / 1.22
    add(matname, v, n, f, uv, shade(t - 0.1 * edge))


def lump(x, y, z, w, h, d, k=0, n=12, matname="Powder"):
    """Wind-shaped, irregular ellipsoid. Dimensions are radii."""
    a, b = np.meshgrid(np.linspace(0, tau, n + 1), np.linspace(-1.57, 1.57, n // 2 + 1))
    q = np.stack([np.sin(a) * np.cos(b), np.sin(b), np.cos(a) * np.cos(b)], 2)
    u, t, l = q.transpose(2, 0, 1)
    noise = ripple(u * 0.45 + t * 0.1, l * 0.55 + t * 0.32, k)
    v = q * (1 + 0.18 * noise[..., None]) * [w, h, d] + [x, y, z]
    surface(matname, v, c=shade(0.55 + 0.63 * t + 0.08 * noise), loop=True)
