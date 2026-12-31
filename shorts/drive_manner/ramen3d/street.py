"""DM-022. Geometry in metres, Y up. Blender pipeline adapted from hoso3d/build.py."""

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
    lathe,
    mat,
    node,
    np,
    occlusion,
    panel,
    photo,
    pi,
    pose,
    pot,
    rgb,
    ring,
    rx,
    ry,
    rz,
    sin,
    surface,
    tau,
    torus,
    tube,
)
from mesh import add, sheet

TMP = here / ".tmp"


def axes(p):
    return np.asarray(p)[..., [0, 2, 1]] * [1, -1, 1]


def scene(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups = {k: flatten(chunks) for k, chunks in S.objects.items()}
    S.objects.clear()
    count = sum(len(b[2]) for b in groups.values())
    print(count, "triangles", flush=True)
    assert count <= 500000
    # A shorter occlusion radius keeps the food highlights clean.
    for food in (True, False):
        batches = {}
        for (o, m), (p, n, f, u, c, _) in groups.items():
            if (o in ("Ramen", "EmptyBowl", "Steam")) == food:
                batches[o, m] = (p * 8 if food else p, n, f, u, c, None)
        if batches:
            occlusion(batches, 40 if food else 20)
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
            mesh.normals_split_custom_set_from_vertices(axes(np.concatenate(norm)).tolist())
        ob = objects[o] = bpy.data.objects.new(o, mesh)
        bpy.context.collection.objects.link(ob)
        parent = S.parents.get(o)
        if parent:
            ob.parent = objects[parent]
        ob.location = axes(pivot - S.pivots.get(parent, 0))
    file = TMP / (name + ".glb")
    bpy.ops.export_scene.gltf(
        filepath=str(file),
        export_format="GLB",
        export_yup=True,
        export_animations=False,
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
            for obj, k in [(prim, "indices")] + [(attrs, k) for k in attrs]:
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
    doc.update(accessors=acc, bufferViews=views, buffers=[{"byteLength": len(buf)}])
    j = json.dumps(doc, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    size = 28 + len(j) + len(buf)
    print(path.name, size, "bytes", flush=True)
    assert size <= 30000000
    path.write_bytes(
        struct.pack("<4sIIII", b"glTF", 2, size, len(j), 0x4E4F534A)
        + j
        + struct.pack("<II", len(buf), 0x004E4942)
        + buf
    )
    path.replace(here / "out" / path.name)


wood = "Wood"
dark = "3d2924"
red = "b82017"
cream = "ffedc1"
rim = "253339"
M = "Enamel"
N = "Nickel"
C = "Stone"
rng = Random(22)


def materials():
    basics()
    for name, src, side, tile, rough in [
        ("Asphalt", "clean_asphalt", 1024, 5, 0.86),
        ("Lot", "asphalt_02", 768, 5, 0.86),
        (C, "concrete_floor_01", 512, 2, 0.78),
        ("Masonry", "concrete_block_wall", 512, 2, 0.9),
        ("Roof", "grey_roof_tiles", 512, 2.2, 0.7),
        ("Floor", "wooden_floor_02", 768, 3, 0.47),
        (wood, "oak_wood_planks", 768, 2.5, 0.47),
        ("Bar", "lacquered_cherry_wood", 1024, 2, 0.32),
        ("Lime", "white_plaster_02", 512, 2, 0.8),
        ("Brick", "brick_wall_09", 512, 3, 0.7),
    ]:
        photo(name, src, side, tile, rough)
    mat("Pane", "bcdde0", 0.11, 0.23, alpha=0.13, both=True)
    mat("Skyglass", rough=0.23, metal=0.33)
    mat("Lamp", em="ffd597", glow=2.0)
    mat("Silk", rough=0.86, em="a81603")
    mat("China", rough=0.19, coat=0.38)
    mat("Broth", rough=0.16, coat=0.55, cr=0.13)
    mat("Oil", rough=0.162, coat=0.46, cr=0.12)
    mat("Glint", em="ffdda4", rough=0.14)
    yy, xx = np.mgrid[-1:1:128j, -1:1:128j]
    rgba = np.zeros((128, 128, 4), "uint8")
    rgba[:, :, 3] = (245 * np.exp(-4.3 * (xx**2 + yy**2))).astype("uint8")
    ink("Contact", Image.fromarray(rgba), png=True, alpha=0.8, ao=0)
    mat("Deli", rough=0.39)
    mat("Seaweed", rough=0.55, both=True)
    mat("Paint", rough=0.79)
    signs()


def lettering(im, text, rect, col, weight="Black", outline=0):
    x, y, w, h = rect
    d = ImageDraw.Draw(im)
    f = font(100, weight)
    a, b, c, e = d.textbbox((0, 0), text, font=f)
    f = font(max(1, round(100 * min(w / (c - a), h / (e - b)))), weight)
    a, b, c, e = d.textbbox((0, 0), text, font=f)
    d.text(
        (x - (a + c) / 2, y - (b + e) / 2),
        text,
        font=f,
        fill="#" + col,
        stroke_width=outline,
        stroke_fill="#fff6ce",
    )


def card(name, w, h, lines, bg="fff2cc", border="a82a14", **kw):
    im = Image.new("RGB", (w, h), "#" + bg)
    d = ImageDraw.Draw(im)
    if border:
        for a, t in [(9, 6), (21, 2)]:
            d.rectangle((a, a, w - a - 1, h - a - 1), None, "#" + border, t)
    for line, x, y, b, k, col in lines:
        lettering(im, line, (x * w, y * h, b * w, k * h), col)
    ink(name, im, **kw)


def signs():
    card(
        "Hinata",
        2048,
        396,
        [("麺屋", 0.176, 0.5, 0.215, 0.58, red), ("ひなた", 0.63, 0.5, 0.599, 0.76, dark)],
        "ffdda0",
        dark,
        em="6b512e",
    )
    card(
        "Lunch",
        896,
        580,
        [("ランチ", 0.5, 0.285, 0.67, 0.32, red), ("11時〜14時", 0.5, 0.7, 0.89, 0.33, dark)],
    )
    card(
        "Price",
        896,
        560,
        [("ラーメン", 0.5, 0.29, 0.78, 0.32, dark), ("1,000円", 0.5, 0.69, 0.85, 0.37, red)],
    )
    for key, t, bg, fg in [("Open", "営業中", red, cream), ("Closed", "準備中", "172f40", cream)]:
        card(key, 768, 312, [(t, 0.5, 0.5, 0.83, 0.64, fg)], bg, fg)
    card(
        "Ban",
        1024,
        700,
        [("右折での入店", 0.5, 0.26, 0.89, 0.28, "131b29"), ("禁止", 0.5, 0.684, 0.72, 0.455, "dc0011")],
        "fffefd",
        "da0012",
    )
    card("Parking", 320, 320, [("P", 0.5, 0.5, 0.6, 0.68, "ffffff")], "164880", "ffffff")
    card(
        "Special",
        480,
        896,
        [("麺", 0.5, 0.26, 0.73, 0.38, dark), ("屋", 0.5, 0.71, 0.73, 0.38, dark)],
        "ffe7b7",
        red,
    )
    for i, (t, col) in enumerate(
        [
            ("青果", "246b52"),
            ("クリーニング", "13688b"),
            ("喫茶", "82391a"),
            ("生花", "bd5063"),
            ("米穀", "434376"),
        ]
    ):
        card("Shop" + str(i), 768, 164, [(t, 0.5, 0.5, 0.8, 0.68, "fff7db")], col, None)
    for i, t in enumerate("ひなた"):
        im = Image.new("RGB", (384, 432), "#aa1814")
        d = ImageDraw.Draw(im)
        for y in [18, 26, 395, 409]:
            d.line((0, y, 384, y), "#f2b86e", 3)
        lettering(im, t, (192, 214, 285, 272), cream)
        ink("Cloth" + str(i), im)
    im = Image.new("RGB", (384, 768), "#ea2a0d")
    for j, t in enumerate("らあめん"):
        lettering(im, t, (192, 137 + j * 166, 176, 137), "211615", outline=5)
    ink("Lantern", im, em="aa431a")
    dial = Image.new("RGB", (768, 768), "#fffae8")
    d = ImageDraw.Draw(dial)
    for i in range(60):
        a = tau * i / 60

        def at(r, a=a):
            return (384 + r * sin(a), 384 - r * cos(a))

        d.line([at(358), at(326 if i % 5 == 0 else 341)], "#22221e", 10 if i % 5 == 0 else 4)
        if i % 5 == 0:
            lettering(dial, str(i // 5 or 12), (*at(267), 127, 73), "222321")
    ink("Dial", dial)
    # Japanese regulatory sign 312. White outer keyline, arrow under the red band.
    im = Image.new("RGB", (1200, 1200), "white")
    d = ImageDraw.Draw(im)
    for r, col in [(580, "#dc0020"), (480, "white")]:
        d.ellipse((600 - r, 600 - r, 600 + r, 600 + r), col)
    d.polygon(
        [
            (360, 938),
            (360, 365),
            (687, 365),
            (687, 235),
            (990, 437),
            (687, 639),
            (687, 509),
            (504, 509),
            (504, 938),
        ],
        "#004da8",
    )
    d.line((226, 226, 974, 974), "#dc0020", 100)
    ink("Cross312", im.resize((768, 768), Image.Resampling.LANCZOS), ao=0)


def roundprint(name, r, z):
    ang = np.arange(65) * tau / 64
    pts = np.column_stack((np.cos(ang), np.sin(ang)))
    add(
        name,
        np.column_stack((r * pts, np.full(len(pts), z))),
        Z,
        [(0, i, i + 1) for i in range(1, 63)],
        pts * [0.5, -0.5] + 0.5,
    )


def board(name, x, y, z, w, h, color=dark, d=0.06):
    box(M, x, y, z, w + 0.04, h + 0.04, d, 0.008, color)
    panel(name, x, y, z + d / 2 + 0.004, w, h)


def traffic():
    with node("NoCrossing312", (0.35, 2.72, -3.43), ry(-pi / 2 + 0.12)):
        cyl("Powder coat", 0, -1.18, -0.107, 0.038, 2.884, 20, "eceee6")
        cyl(C, 0, -2.55, -0.107, 0.106, 0.15, 16)
        for y in [-0.137, 0.137]:
            box(N, 0, y, -0.054, 0.462, 0.036, 0.059)
            cyl(N, 0, y, -0.107, 0.045, 0.042)
        disc(N, 0, 0, -0.014, 0.303, 0.03, n=64)
        roundprint("Cross312", 0.3, 0.002)
    with node("EntryBan", (-0.04, 0, 5.703), ry(-2.63)):
        for x in [-0.84, 0.84]:
            cyl("Powder coat", x, 1.06, -0.071, 0.046, 2.12, 12, "545963")
            cyl(C, x, 0.15, -0.071, 0.12, 0.3, 12)
        board("Ban", 0, 1.643, 0, 2.29, 1.565, rim)
    with node("ParkingSign", (8.88, 0, 5.85), ry(2.66)):
        cyl(N, 0, 1.037, -0.106, 0.051, 2.074)
        cyl(C, 0, 0.14, -0.106, 0.125, 0.28)
        board("Parking", 0, 2.23, 0, 0.78, 0.78, rim, 0.13)
        with pose((0, 0, -0.169), ry(pi)):
            panel("Parking", 0, 2.23, 0, 0.78, 0.78)
        box(M, 0, 2.23, -0.112, 0.812, 0.812, 0.106, c=rim)


def road():
    # One continuous asphalt surface. Flush across the drive, radiused corners at the lane.
    with node("MainRoad"):
        sheet("Asphalt", (0, 0, 0), 320 * X, -6 * Z, (160, 6))
        for i in range(-16, 16):
            box("Paint", i * 10 + 5, 0.0018, 0, 5, 0.004, 0.12, c="f0eee1")
        for s, lo, hi in [(-1, -10.05, -0.75), (1, 1.3, 7.7)]:
            for a, b in [(-160, lo), (hi, 160)]:
                box("Paint", (a + b) * 0.5, 0.0018, s * 2.876, b - a, 0.004, 0.09, c="e5e5db")
                if s == 1:
                    sidewalk(a, b, s)
        for x in range(-152, 160, 16):
            for s in [-1, 1]:
                if abs(x - 4 * s) < 7:
                    continue
                box(N, x, 0.003, 2.68 * s, 0.47, 0.008, 0.248, c="555c59")
                for i in range(12):
                    box(M, x - 0.204 + i * 0.037, 0.008, 2.68 * s, 0.021, 0.004, 0.20, c="1d282d")
        for x in range(-140, 150, 29):
            cyl("Powder coat", x, 0.001, 1.83, 0.306, 0.006, 32, "424948")
            torus(M, x, 0.005, 1.83, 0.27, 0.007, 32, 4, "24292a")
            for i in range(-4, 5):
                box(
                    M,
                    x,
                    0.005,
                    1.83 + 0.055 * i,
                    2 * (0.062 - (0.055 * i) ** 2) ** 0.5,
                    0.004,
                    0.008,
                    c="313937",
                )
    with node("SideRoad"):
        sheet("Asphalt", (-5.4, 0, -24), 6 * X, -42 * Z, (6, 25))
        for s in [-1, 1]:
            a, b = (-160, -10.05) if s == -1 else (-0.75, 160)
            sidewalk(a, b, -1)
            # Corner centres +/-4.65, -4.65. Each radial band has continuous UVs.
            x = -5.4 + s * 4.65
            with pose((x, 0, -4.65)):
                t = np.linspace(0, pi / 2, 13)
                for r1, r2, y, m in [
                    (0, 1.49, 0.11, C),
                    (1.49, 1.65, 0.128, C),
                    (1.65, 2.34, 0, "Asphalt"),
                ]:
                    p = V([[[-s * r * sin(v), y, r * cos(v)] for v in t] for r in [r1, r2]])
                    if m == "Asphalt":
                        p[1] = p[0] * (1 / np.maximum(np.sin(t), np.cos(t)))[:, None]
                    surface(m, p, uv=p[:, :, [0, 2]] / S.tiles[m], rev=s < 0, norm=Y)
                for r, y in [(1.49, 0.11), (1.65, -0.02)]:
                    p = V([[[-s * r * sin(v), k, r * cos(v)] for v in t] for k in [y, 0.128]])
                    surface(C, p, rev=(s > 0) == (r > 1.5))
            box(C, x - s * 0.825, 0.045, -4.925, 1.65, 0.13, 0.55)
            box(C, -5.4 + s * 3.825, 0.045, -25.1, 1.65, 0.13, 39.8)
            box(C, -5.4 + s * 3.08, 0.054, -24.825, 0.16, 0.148, 40.35)
            box("Paint", -5.4 + s * 2.87, 0.002, -25, 0.089, 0.004, 40, c="edece2")
    with node("ParkingLot"):
        sheet(C, (4.5, 0, 4.1), 6.4 * X, -2.2 * Z, (8, 3))
        sheet("Lot", (4.5, 0, 10.85), 20.2 * X, -11.3 * Z, (28, 16))
        for s in [-1, 1]:
            x = 4.5 + s * 6.55
            for j in range(4):
                box("Paint", x, 0.002, 6.4 + 2.8 * j, 5.5, 0.005, 0.103, c="fffdf4")
            for j in range(3):
                z = 7.8 + 2.8 * j
                for offset in [-0.78, 0.78]:
                    box(C, x + s * 1.88, 0.052, z + offset, 0.17, 0.104, 0.62, 0.022)
                    box(M, x + s * 1.88, 0.105, z + offset, 0.107, 0.006, 0.2, c="ffbf3b")
            box("Paint", 4.5 + s * 9.3, 0.002, 10.6, 0.098, 0.005, 8.3, c="fffdf4")
            box("Masonry", 4.5 + s * 10, 0.35, 10.85, 0.2, 0.7, 11.3)
            box(C, 4.5 + s * 10, 0.74, 10.85, 0.24, 0.08, 11.3)
            box(C, 4.5 + s * 7.88, 0.075, 5.31, 4.04, 0.15, 0.21)
        box(C, 4.5, 0.061, 15.73, 11, 0.122, 1.54, 0.016)
    box(C, 0, -0.19, 0, 365, 0.3, 126, c="aaaba2")


def sidewalk(a, b, s):
    x = (a + b) / 2
    box(C, x, 0.045, s * 4.1, b - a, 0.13, 2.2, step=3)
    box(C, x, 0.054, s * 3.08, b - a, 0.148, 0.16)
    for i in range(int(a) + 1, int(b), 2):
        box(M, i, 0.129, s * 3.08, 0.012, 0.003, 0.157, c="777876")
        box(M, i, 0.111, s * 4.18, 0.009, 0.003, 2.03, c="99978f")


def garden(x, z, size):
    # Branches bearing irregular bunches of foliage.
    with pose((x, 0, z), scale=size):
        tube(wood, [(0, 0, 0), (0.05, 1, 0.035), (0, 2, 0)], [0.11, 0.075, 0.045], 7, "756151")
        for j in range(6):
            a = j * 2.4
            p = V([0.62 * sin(a), 1.75 + 0.16 * j, 0.62 * cos(a)])
            beam(wood, (0, 0.94 + j * 0.13, 0), p, 0.065, c="684831")
            for k in range(3):
                q = p + [rng.uniform(-0.36, 0.36), k * 0.41, rng.uniform(-0.32, 0.32)]
                r = rng.uniform(0.48, 0.83)
                ell(
                    "Leaf",
                    *q,
                    r,
                    r * 0.93,
                    r * 0.88,
                    7,
                    4,
                    rng.choice(["517832", "809838", "729448", "406537", "94aa43"]),
                )


def building(x, z, w, facing, storey, kind):
    # Street frontage is local +Z. Base of all plots lines up with the pavement.
    with pose((x, 0, z), ry(facing)):
        h = storey * 2.94 + 0.21
        shop = kind >= 0
        tile = not shop and storey <= 2
        wall = rng.choice(["Lime", "Lime", "Lime", "Brick"])
        paint = rng.choice(["f2e5cc", "cec4a9", "a7bcc3", "ebeee9", "e1cfb5", "bab3a6"])
        trim = rng.choice(["454849", "463936", "434e53", "615e57"])
        box(C, 0, 0.03, -6, w, 0.16, 12)
        f = w - rng.uniform(1.3, 2.05)
        box(wall, 0, h / 2 + 0.1, -6.2, f, h, 8.6, c=paint)
        box(C, 0, 0.26, -6.17, f + 0.07, 0.36, 8.62)
        if tile:
            slope = 0.34
            for s in [-1, 1]:
                with pose((0, h + 0.76, -6.2 + s * 2.39), rx(s * slope)):
                    box(
                        "Roof",
                        0,
                        0,
                        0,
                        f + 0.85,
                        0.22,
                        5.15,
                        c=rng.choice(["626971", "656d79", "706e6b"]) if s == 1 else "686a71",
                    )
                    box(M, 0, -0.057, 2.54 * s, f + 0.89, 0.19, 0.12, c=trim)
                with pose((s * f / 2, h, -6.2), ry(s * pi / 2)):
                    add(
                        wall,
                        [[-4.3, 0, 0], [4.3, 0, 0], [0, 1.59, 0]],
                        Z,
                        [0, 1, 2],
                        [[0, 0], [3, 0], [1.5, 1]],
                        paint,
                    )
            box(M, 0, h + 1.68, -6.2, f + 0.9, 0.18, 0.24, c=trim)
        else:
            box(C, 0, h + 0.17, -6.2, f + 0.33, 0.19, 8.91)
            box(M, 0, h + 0.3, -6.2, f + 0.36, 0.11, 8.93, c=trim)
            box(M, 1, h + 0.8, -6.4, 2.05, 1.15, 2, c="d3d5d0")
            for j in range(4):
                box(M, 1, h + 0.53 + j * 0.15, -5.39, 1.8, 0.071, 0.04, c=trim)
        for floor in range(storey):
            y = 1.67 + floor * 2.94
            if floor == 0 and shop:
                for j in range(5):
                    u = f * (j - 2) / 5
                    box("Skyglass", u, 1.42, -1.858, f * 0.193, 2.35, 0.11, c="3b505a")
                    box(M, u, 1.05, -1.794, f * 0.197, 0.084, 0.03, c="939d9a")
                board("Shop" + str(kind), 0, 2.69, -1.51, 4.5, 0.96, trim, 0.26)
                box(M, 0, 2.6, -1.74, f, 0.81, 0.36, c=trim)
                for j in range(17):
                    with pose((f * (j - 8) / 17, 2.13, -1.295), rx(0.31)):
                        col = (
                            "fff3d8"
                            if j % 3 == 0
                            else ["428873", "568db3", "884634", "be5065", "384269"][kind]
                        )
                        box(M, 0, 0, 0, f / 17, 0.065, 1.39, c=col)
                        box(M, 0, -0.078, 0.679, f / 17, 0.17, 0.04, c=col)
                continue
            for j in [-1, 0, 1]:
                u = j * f * 0.319
                if j == 0 and floor == 0:
                    box(wood, 0, 1.28, -1.82, 1.17, 2.27, 0.19, c="865d45", vertical=True)
                    box(N, 0.4, 1.24, -1.69, 0.04, 0.45, 0.07)
                    box(C, 0, 0.17, -1.47, 1.63, 0.18, 0.85)
                    box(M, 0, 2.53, -1.47, 1.71, 0.126, 1.15, c=trim)
                    continue
                fw = f * 0.235
                box(M, u, y, -1.857, fw + 0.14, 1.42, 0.122, c=trim)
                box(
                    "Skyglass",
                    u,
                    y,
                    -1.79,
                    fw,
                    1.285,
                    0.027,
                    c=rng.choice(["425660", "93a9b4", "667f8a", "59717e"]),
                )
                box(M, u, y, -1.749, 0.046, 1.32, 0.06, c=trim)
                box(M, u, y + 0.77, -1.718, fw + 0.31, 0.092, 0.42, c=trim)
                if floor and (j == -1 or storey > 2):
                    box(C, u, y - 0.98, -1.476, fw + 0.5, 0.159, 0.96)
                    box(M, u, y - 0.56, -1.044, fw + 0.5, 0.78, 0.1, c="939e99")
                    for a in [-1, 1]:
                        box(M, u + a * (fw / 2 + 0.2), y - 0.56, -1.45, 0.1, 0.78, 0.81, c="92978f")
            for side in [-1, 1]:
                with pose((side * f / 2, y, -6.2), ry(side * pi / 2)):
                    for q in [-2, 1.65]:
                        box(M, q, 0, 0.02, 1.5, 1.3, 0.08, c=trim)
                        panel("Skyglass", q, 0, 0.066, 1.39, 1.17, "637585")
                        box(M, q, 0, 0.083, 0.042, 1.22, 0.043, c=trim)
                        box(M, q, -0.663, 0.09, 1.67, 0.087, 0.222, c="e4e4d9")
                        box(M, q, 0.69, 0.146, 1.72, 0.072, 0.38, c=trim)
                    if abs(x) < 24:
                        box(M, 0, -0.27, 0.157, 1.02, 0.672, 0.346, c="d5d7ce")
                        with pose((-0.122, -0.273, 0.341)):
                            disc(M, 0, 0, 0, 0.257, 0.035, "5a6266", 20)
                            for j in range(-4, 5):
                                box(M, 0, j * 0.054, 0.025, 0.522, 0.016, 0.024, c="dad9d0")
                        for j in range(7):
                            box(M, 0.312, -0.46 + 0.064 * j, 0.337, 0.189, 0.019, 0.019, c="646865")
                        cyl(M, 0.702, -0.185, 0.115, 0.041, 2.94, 8, "dbd5be")
                        box(M, 0.555, -0.275, 0.126, 0.287, 0.082, 0.089, c="dfd6c8")
        for s in [-1, 1]:
            cyl(M, s * (f / 2 - 0.11), h * 0.5, -1.82, 0.051, h, 8, trim)
        if not shop:
            box("Masonry", f * 0.295, 0.47, -0.29, f * 0.36, 0.83, 0.16)
            box(C, f * 0.295, 0.913, -0.29, f * 0.36 + 0.06, 0.08, 0.214)
            box(C, -f * 0.31, 0.285, -0.57, f * 0.34, 0.36, 0.97)
            for j in range(6):
                ell(
                    "Leaf",
                    -f * (0.446 - j * 0.055),
                    0.652,
                    -0.57,
                    0.397,
                    0.39,
                    0.44,
                    7,
                    4,
                    rng.choice(["60863b", "83a643", "4a723b"]),
                )
            if rng.random() < 0.67:
                garden(f * 0.33, -1.02, rng.uniform(0.74, 1.17))


def district():
    for s, intervals in [(-1, [(-160, -10.05), (-0.75, 160)]), (1, [(-160, -5.6), (14.6, 160)])]:
        with node("NorthBlock" if s < 0 else "SouthBlock"):
            for a, b in intervals:
                n = round((b - a) / 10.35)
                w = (b - a) / n
                for i in range(n):
                    x = a + w * (i + 0.5)
                    shop = (i + int(s)) % 4 == 0 or abs(x) < 12
                    building(
                        x,
                        s * 5.2,
                        w,
                        0 if s < 0 else pi,
                        rng.choice([2, 2, 2, 3, 4]),
                        rng.randrange(5) if shop else -1,
                    )
            for j in range(31):
                x = -155 + j * 10
                if s < 0 and abs(x + 5) < 23:
                    continue
                z = s * (32 if abs(x - 4) < 15 else 24)
                h = rng.uniform(7, 18) if abs(x - 4) > 16 else rng.uniform(4, 6.2)
                box(
                    "Lime",
                    x,
                    h / 2 - 0.05,
                    z,
                    9,
                    h,
                    10,
                    c=rng.choice(["dbd8cd", "b7bab9", "cbbda5", "d8e3e6"]),
                )
                for k in range(1, int(h / 2.9) + 1):
                    box("Skyglass", x, k * 2.9 - 1, z - s * 5.03, 7.8, 1.23, 0.092, c="6c8592")
                box(C, x, h, z, 9.38, 0.25, 10.36)
    with node("LaneHouses"):
        for s in [-1, 1]:
            for j in range(3):
                building(-5.4 + s * 4.65, -21.8 - j * 9.2, 9.2, -s * pi / 2, 2, -1)
    with node("Utilities"):
        for s, start in [(1, 18), (-1, 10)]:
            for i in range(-6, 6):
                x = start + i * 28
                if abs(x) > 160:
                    continue
                with pose((x, 0, s * 3.53)):
                    lathe(C, 0, 0, 0, [(0.18, 0.1), (0.117, 10.4), (0, 10.4)], 12)
                    for y in [1.6, 5.8, 7, 8.72, 9.47, 10.08]:
                        cyl(N, 0, y, 0, 0.185 if y < 2 else 0.156, 0.07, 12)
                    for k in range(7):
                        cyl(M, 0, 0.38 + 0.14 * k, 0, 0.187, 0.14, 12, "edb326" if k % 2 else rim)
                    box(N, 0, 9.5, 0, 0.142, 0.155, 2.46)
                    for a in [-1, 0, 1]:
                        cyl(M, 0, 9.78, a * 1.08, 0.089, 0.3, 8, "eff4ee")
                        cyl(N, 0, 9.925, a * 1.08, 0.084, 0.067, 8)
                    if i % 2 == 0:
                        box(N, 0, 7.23, 0, 0.29, 0.16, 1.54)
                        cyl(M, 0, 7.85, 0.51 * s, 0.33, 1.16, 12, "899797")
                        cyl(N, 0, 8.43, 0.51 * s, 0.36, 0.072, 12)
                        beam(N, (0, 6, 0), (0, 6.55, -1.36 * s), 0.07)
                        box(M, 0, 6.55, -1.4 * s, 0.3, 0.108, 0.73, c="636969")
                        box(M, 0, 6.491, -1.4 * s, 0.24, 0.024, 0.59, c="fffcef")
                    if x + 28 > 160:
                        continue
                    for z, y in [(-1.08, 9.93), (0, 9.93), (1.08, 9.93), (0.14, 6.71), (-0.14, 6.43)]:
                        tube(
                            M,
                            [(28 * t, y - 2.36 * t * (1 - t), z) for t in np.linspace(0, 1, 10)],
                            0.017 if y > 8 else 0.029,
                            5,
                            "292732",
                        )


def lantern(x, y, z, r=0.225):
    with pose((x, y, z), scale=r):
        tube(N, [(-0.21, 1.56, 0), (-0.19, 1.8, 0), (0, 1.98, 0), (0.19, 1.8, 0), (0.21, 1.56, 0)], 0.03)
        cyl(N, 0, 2.07, 0, 0.032, 0.28)

        # Squashed paper shade with a printed sector wrapped around the front.
        def radius(h):
            return 0.995 * (1 - (h / 1.62) ** 4) ** 0.5

        heights = np.linspace(-1.39, 1.39, 29)
        lathe("Silk", 0, 0, 0, [(radius(h), h) for h in heights], 40, "fa3a16")
        for k in [-1, 1]:
            cyl(M, 0, 1.475 * k, 0, 0.68, 0.202, 32, "251f1f", 0.04)
            cyl(M, 0, 1.414 * k, 0, 0.701, 0.047, 32, "d49946")
        a, h = np.meshgrid(np.linspace(-0.94, 0.94, 17), heights)
        r = radius(h) + 0.006
        surface(
            "Lantern",
            np.stack([r * np.sin(a), h, r * np.cos(a)], 2),
            np.stack([0.5 + a / 1.88, 0.5 - h / 2.78], 2),
        )
        for b in heights[1:-1]:
            torus("Silk", 0, b, 0, radius(b), 0.014, 32, 4, "c22611")


def clock():
    with node("Clock", (1.93, 2.19, 0.181)):
        disc(M, 0, 0, -0.043, 0.402, 0.127, dark, 64, 0.015)
        ring(M, 0, 0, 0.02, 0.379, 0.019, "ad834f", 64)
        roundprint("Dial", 0.367, 0.022)
        for name, z, l, w, angle, col in [
            ("HourHand", 0.041, 0.209, 0.042, 40, "221e1c"),
            ("MinuteHand", 0.059, 0.297, 0.026, 120, "1b2933"),
        ]:
            with node(name, (0, 0, z), rz(-angle * pi / 180)):
                box(M, 0, l / 2 - 0.024, 0, w, l + 0.048, 0.012, 0.005, col)
        disc(M, 0, 0, 0.079, 0.032, 0.036, red, n=32)
    with node("ServiceTag", (1.93, 1.36, 0.56)):
        box(wood, 0, 0, 0, 0.956, 0.436, 0.05, 0.01, "bb8551")
        panel("Open", 0, 0, 0.026, 0.896, 0.365)
        with pose(r=ry(pi)):
            panel("Closed", 0, 0, 0.026, 0.896, 0.365)
        for s in [-1, 1]:
            cyl(N, 0, s * 0.22, 0, 0.017, 0.045)
    # Journal bearings in a projecting bracket. Clearance for a full half turn.
    for y in [1.11, 1.61]:
        box(M, 1.93, y, 0.329, 0.045, 0.034, 0.526, c=rim)
        cyl(N, 1.93, y, 0.56, 0.032, 0.036)


def facade():
    with node("Store", (4.5, 0, 16.5), ry(pi)):
        box("Floor", 0, 0.032, -3.7, 10.6, 0.18, 7.4, step=1)
        box("Lime", 0, 1.85, -7.35, 10.6, 3.5, 0.15, c="ffe5b8", step=1)
        for s in [-1, 1]:
            box("Lime", 5.2 * s, 1.85, -3.7, 0.2, 3.5, 7.31, c="fff0cc", step=0.9)
            box(wood, 5.073 * s, 0.6, -3.67, 0.07, 0.96, 7.19, c="c38751")
            for j in range(55):
                box(wood, 5.032 * s, 0.599, -0.18 - j * 0.128, 0.027, 0.942, 0.026, c="593422")
            for j in range(29):
                box(wood, (1.155 + 0.135 * j) * s, 0.53, -0.118, 0.028, 0.763, 0.025, c="5c3b2a")
            box(wood, 3.07 * s, 0.948, -0.116, 4.12, 0.091, 0.101, c="98512c")
            box(wood, 5.04 * s, 1.11, -3.67, 0.06, 0.08, 7.2, c=dark)
            for j in range(6):
                box(wood, 5.026 * s, 1.78, -0.47 - j * 1.25, 0.125, 3.4, 0.135, c="693b26", vertical=True)
            # Lower wainscot and glazed bays either side of the doorway
            box(wood, 3.12 * s, 0.523, -0.034, 4.14, 0.802, 0.151, c="b87146")
            box(wood, 3.12 * s, 0.946, 0.004, 4.16, 0.09, 0.194, c=dark)
            box("Lime", 1.96 * s, 1.814, -0.031, 1.45, 1.687, 0.152, c="ffdfad")
            box("Pane", 3.93 * s, 1.8, -0.053, 2.42, 1.693, 0.012)
            for j in range(11):
                box(wood, (2.7 + j * 0.24) * s, 1.8, 0.002, 0.036, 1.69, 0.091, c="5f3322", vertical=True)
            for y in [1.18, 2.21, 2.37, 2.54]:
                box(wood, 3.9 * s, y, 0.011, 2.4, 0.046, 0.098, c="5d3120")
            for j in range(41):
                box(
                    wood,
                    (1.14 + 0.098 * j) * s,
                    0.54,
                    0.053,
                    0.032,
                    0.714,
                    0.042,
                    c="603621",
                    vertical=True,
                )
            for u in [1.11, 2.67, 5.13]:
                box(wood, s * u, 1.829, 0.026, 0.163, 3.44, 0.229, 0.009, "693820", vertical=True)
                box(C, s * u, 0.22, 0.026, 0.197, 0.202, 0.252, 0.009)
            for j in range(2):
                with pose((s * (1.1 + 3.61 * j), 2.228, 0.765)):
                    cyl(N, 0, 0.271, 0, 0.014, 0.49)
                    lantern(0, 0, 0, 0.202 if j == 0 else 0.173)
        box(wood, 0, 3.12, -0.021, 10.53, 1.02, 0.201, c="6d4432")
        box(wood, 0, 2.656, 0.063, 10.69, 0.16, 0.267, c=dark)
        # Entrance rails and two glazed sliding leaves.
        for s in [-1, 1]:
            with node("DoorL" if s < 0 else "DoorR", (s * 0.52, 0, 0.015 + s * 0.05)):
                box("Pane", 0, 1.37, 0, 1.02, 2.44, 0.014)
                for u in [-0.478, 0.478]:
                    box(wood, u, 1.37, 0, 0.082, 2.49, 0.079, c="713d22", vertical=True)
                for y, h in [(0.296, 0.329), (2.504, 0.17), (0.9, 0.07), (1.75, 0.055)]:
                    box(wood, 0, y, 0, 0.93, h, 0.074, c="733c25")
                for u in range(-3, 4):
                    box(wood, u * 0.115, 1.446, 0, 0.023, 1.997, 0.044, c="754325")
                cyl(N, -s * 0.342, 1.307, 0.105, 0.018, 0.395)
                for y in [1.13, 1.48]:
                    box(N, -s * 0.342, y, 0.064, 0.031, 0.03, 0.104)
        with node("Noren"):
            beam(wood, (-1.185, 2.584, 0.484), (1.185, 2.584, 0.484), 0.049, c="9c693d")
            for s in [-1, 1]:
                beam(N, (s * 1.09, 2.589, 0.12), (s * 1.09, 2.589, 0.505), 0.04)
            for j in range(3):
                u, t = np.meshgrid(np.linspace(0, 1, 33), np.linspace(0, 1, 13))
                wave = np.sin(u * 6 * pi + j) * (0.019 + 0.014 * t)
                p = np.stack(
                    [
                        (j - 1) * 0.63 + (u - 0.5) * 0.61 + 0.008 * t,
                        2.544 - 0.679 * t + wave * t * 0.39,
                        0.488 + wave + 0.058 * t**2,
                    ],
                    2,
                )
                surface("Cloth" + str(j), p, np.stack([u, t], 2), rev=True)
                surface("Cotton", p - [0, 0, 0.003], c="961a14")
                for k in [-0.225, 0, 0.225]:
                    box("Cotton", (j - 1) * 0.63 + k, 2.559, 0.489, 0.084, 0.116, 0.065, 0.01, "94150e")
        with node("LunchHours"):
            board("Lunch", -1.943, 1.76, 0.131, 1.176, 0.761)
        with node("RamenPrice"):
            board("Price", 3.482, 1.676, 0.144, 1.226, 0.766)
            for u in [3.04, 3.916]:
                beam(N, (u, 2.02, 0.134), (u, 2.626, 0.134), 0.014)
        clock()
        with node("Canopy"):
            box(wood, 0, 2.771, 0.532, 10.99, 0.152, 1.293, c="734928")
            for x in np.linspace(-5.3, 5.3, 25):
                box(wood, x, 2.706, 0.619, 0.086, 0.113, 1.172, c="8e5331")
            with pose((0, 2.968, 0.625), rx(0.23)):
                box("Roof", 0, 0, 0, 11.16, 0.161, 1.555, c="514f51")
                for x in np.linspace(-5.47, 5.47, 55):
                    beam(M, (x, 0.065, -0.766), (x, 0.065, 0.794), 0.064, c="343a40")
                box(M, 0, -0.018, 0.789, 11.21, 0.159, 0.058, c="282c32")
            for x in [-3.4, -1.93, 1.93, 3.45]:
                cyl(M, x, 2.653, 0.594, 0.104, 0.114, 20, dark)
                cyl("Lamp", x, 2.592, 0.594, 0.077, 0.015, 20)
        with node("Roofline"):
            box(wood, 0, 3.583, -3.6, 10.66, 0.145, 7.81, c="773e27")
            for s in [-1, 1]:
                with pose((0, 4.06, -3.6 + 2.12 * s), rx(s * 0.223)):
                    box("Roof", 0, 0, 0, 11.33, 0.236, 4.411, c="515660")
                    box(M, 0, -0.038, s * 2.182, 11.38, 0.224, 0.106, c="333338")
                with pose((5.27 * s, 3.56, -3.6), ry(s * pi / 2)):
                    add(
                        "Lime",
                        [[-4.19, 0, 0], [4.19, 0, 0], [0, 0.975, 0]],
                        Z,
                        [0, 1, 2],
                        [[0, 0], [3, 0], [1.5, 1]],
                        cream,
                    )
            box(M, 0, 4.57, -3.6, 11.48, 0.239, 0.26, c="373236")
            box(wood, 0, 3.905, 0.34, 10.57, 1.766, 0.864, c="653f26")
            for x in np.linspace(-5.18, 5.18, 78):
                box(wood, x, 3.91, 0.79, 0.075, 1.715, 0.07, c="8b5535", vertical=True)
            box(M, 0, 4.814, 0.434, 10.86, 0.115, 1.114, c=rim)
            box(wood, 0, 3.917, 0.897, 7.389, 1.531, 0.201, 0.029, dark)
            panel("Hinata", 0, 3.917, 1.009, 7.21, 1.394)
            for x in [-2.82, 0, 2.82]:
                beam(M, (x, 4.813, 0.812), (x, 4.984, 1.391), 0.06, c=rim)
                with pose((x, 4.903, 1.382), rx(0.388)):
                    cyl(M, 0, 0, 0, 0.164, 0.167, 16, rim, 0.011)
                    cyl("Lamp", 0, -0.087, 0, 0.133, 0.018, 16)
        for s in [-1, 1]:
            pot(s * 4.773, 0.122, 0.851, 1.41, 14 + s)
            pot(s * 4.117, 0.122, 0.767, 0.83, 17 + s, blooms=True)
        garden(-7.46, -0.85, 1.12)
        garden(7.55, -0.51, 1.11)
        box(C, 0, 0.005, -4.05, 19.96, 0.09, 8.1)


def bowl(full):
    # All dimensions in this function are local metres, relative to the countertop.
    sheet("Contact", (0, 0.00016, 0), X * 0.32, -Z * 0.32, fit=True)
    porcelain = "fff6dc"
    profile = [
        (0, 0.006),
        (0.035, 0.006),
        (0.036, 0.001),
        (0.041, 0.0002),
        (0.044, 0.002),
        (0.045, 0.013),
        (0.058, 0.02),
        (0.087, 0.047),
        (0.102, 0.069),
        (0.11, 0.086),
        (0.111, 0.09),
        (0.11, 0.092),
        (0.107, 0.092),
        (0.105, 0.09),
        (0.101, 0.079),
        (0.093, 0.063),
        (0.08, 0.047),
        (0.056, 0.026),
        (0.039, 0.018),
        (0, 0.018),
    ]
    lathe("China", 0, 0, 0, profile, 88, porcelain)
    for y, r, t, col in [
        (0.011, 0.044, 0.0013, red),
        (0.089, 0.1106, 0.0014, red),
        (0.068, 0.1015, 0.0013, red),
        (0.084, 0.1032, 0.001, red),
        (0.077, 0.1004, 0.0008, "daa346"),
    ]:
        torus("China", 0, y, 0, r, t, 88, 6, col)
    # Stepped red key pattern around the belly.
    for i in range(40):
        with pose(r=ry(i * tau / 40)):
            path = [
                (-0.0083, 0.072),
                (-0.0083, 0.084),
                (0.004, 0.084),
                (0.004, 0.076),
                (-0.003, 0.076),
                (-0.003, 0.080),
                (0.0002, 0.080),
            ]
            tube("China", [(x, y, 0.1025 + (y - 0.069) * 0.47) for x, y in path], 0.00112, 5, red)
    if not full:
        cyl("Broth", 0, 0.0185, 0, 0.043, 0.0023, 60, "ae561c")
        for j in range(6):
            a = j * 2.4
            ell("Deli", 0.022 * sin(a), 0.0199, 0.022 * cos(a), 0.002, 0.0006, 0.003, 9, 5, "609636")
        return
    # A gently rippled surface picks up the environment reflection between the toppings.
    a, r = np.meshgrid(np.linspace(0, tau, 145), np.linspace(0, 0.0977, 47))
    x, z = r * np.sin(a), r * np.cos(a)
    wave = np.sin(x * 376 + z * 145) * np.cos(z * 319) + np.cos(418 * z + x * 408) * 0.42
    color = rgb("be5112") * (0.93 + 0.22 * wave + 0.14 * np.cos(90 * x + 173 * z))[..., None]
    surface("Oil", np.stack([x, 0.0735 + wave * 0.00019, z], 2), c=color, loop=True, rev=True)
    for a0, r0, arc in [
        (0.2, 0.093, 0.28),
        (2.13, 0.096, 0.44),
        (2.65, 0.09, 0.16),
        (4.18, 0.093, 0.36),
        (4.6, 0.096, 0.15),
        (5.17, 0.093, 0.12),
    ]:
        t = np.linspace(a0, a0 + arc, 18)
        tube(
            "Glint",
            np.stack([np.sin(t) * r0, 0.07396 + t * 0, np.cos(t) * r0], 1),
            0.00012 + 0.00048 * np.sin(np.linspace(0, pi, 18)),
            5,
            "ffe6ab",
        )
    torus("Broth", 0, 0.0735, 0, 0.0976, 0.0011, 80, 6, "d87a19")
    R = Random(221)
    for j in range(168):
        a = R.uniform(0, tau)
        r = R.uniform(0.063, 0.096)
        w = R.uniform(0.00045, 0.002)
        ell(
            "Broth",
            r * sin(a),
            0.07343,
            r * cos(a),
            w,
            0.00053,
            w,
            8,
            4,
            R.choice(["e59114", "ffbe32", "f49d21"]),
        )
    # Individual wavy noodles crest at different heights above the broth.
    for j in range(46):
        t = np.linspace(-1, 1, 49)
        u = R.uniform(-0.057, 0.057)
        x = 0.068 * t + 0.006 * np.sin(t * 9 + j)
        z = u + 0.006 * np.cos(t * 12 + j) + 0.002 * np.sin(t * 23)
        y = 0.073 + R.uniform(0.005, 0.013) * (1 - t * t) + 0.003 * np.cos(t * 16 + j * 3) - 0.012 * t**6
        with pose(r=ry(0.48 * sin(j))):
            tube(
                "Deli",
                np.stack([x, y, z], 1),
                0.00189,
                6,
                R.choice(["ffbe49", "ffd355", "ffd775", "f9ac2f"]),
            )
    for j in range(3):
        with pose(((j - 1) * 0.035, 0.066, 0.067 - abs(j - 1) * 0.009), ry((j - 1) * 0.44) @ rx(0.27)):
            x, y = np.meshgrid(np.linspace(-0.023, 0.023, 11), np.linspace(0, 0.075, 11))
            z = 0.0018 * np.sin(337 * x) + 0.0007 * np.sin(257 * y + 132 * x)
            surface(
                "Seaweed",
                np.stack([x, y, z], 2),
                c=rgb("273b22") * (0.85 + 0.42 * np.sin(y * 600 + x * 1340))[..., None],
            )
    # Braised pork belly, with an irregular spiral of fat and a caramelized edge.
    for j in range(2):
        with pose(
            (-0.039 + 0.023 * j, 0.084 + 0.007 * j, 0.031 - 0.035 * j), ry(0.23) @ rx(-0.16) @ rz(0.08)
        ):
            cyl("Deli", 0, 0, 0, 0.034, 0.007, 42, "923713", 0.0012)
            cyl("Deli", 0, 0.0034, 0, 0.0315, 0.0015, 42, "db8158", 0.00042)
            torus("Deli", 0, 0.004, 0, 0.029, 0.00153, 40, 5, "ffbc84")
            a = np.linspace(0, 4.8 * pi, 77)
            r = 0.003 + 0.00155 * a + 0.0014 * np.cos(a * 3)
            tube("Deli", np.stack([r * np.cos(a), 0.0041 + a * 0, r * np.sin(a)], 1), 0.00136, 6, "ffcb99")
            for k in range(12):
                r = R.uniform(0.006, 0.029)
                ell(
                    "Deli",
                    r * sin(k * 2.4),
                    0.0042,
                    r * cos(k * 2.4),
                    0.0013,
                    0.00041,
                    0.001,
                    6,
                    3,
                    "ad471d",
                )
    for i in range(2):
        with (
            pose(
                (0.052 + 0.009 * i, 0.083 + 0.003 * i, -0.023 + 0.047 * i),
                ry(-0.81 + i * 0.39) @ rz(-0.36) @ rx(-0.19),
            ),
            pose(scale=[0.93, 1, 1.2]),
        ):
            lathe(
                "China",
                0,
                0,
                0,
                [
                    (0, -0.022),
                    (0.014, -0.018),
                    (0.022, -0.009),
                    (0.023, 0.001),
                    (0.022, 0.003),
                    (0, 0.003),
                ],
                36,
                "fff1ce",
            )
            ell("Broth", 0, 0.003, 0, 0.014, 0.004, 0.013, 32, 8, "ff8100")
            ell("Deli", 0.002, 0.006, 0, 0.009, 0.0018, 0.009, 20, 6, "ff6300")
    for i in range(4):
        with pose((-0.057 + 0.008 * i, 0.082 + i * 0.002, -0.039), ry(-0.61 - 0.16 * i) @ rx(0.13)):
            box("Deli", 0, 0, 0, 0.008, 0.006, 0.057, 0.0016, "c07929")
    for i in range(50):
        a = R.uniform(0, tau)
        r = R.uniform(0.002, 0.021)
        with pose(
            (0.014 + r * sin(a), 0.091 + (0.021 - r) * 0.59 + 0.003 * sin(i), 0.014 + r * cos(a)),
            rx(sin(i) * 0.94) @ rz(cos(i) * 0.75),
        ):
            torus(
                "Deli",
                0,
                0,
                0,
                R.uniform(0.002, 0.0046),
                0.001,
                10,
                5,
                R.choice(["67b432", "87be23", "31720e", "d8ec74"]),
            )
    with node("Steam", (0, 0.092, 0)):
        t, u = np.mgrid[0:1:320j, -1:1:128j]
        w = 0.115 + 0.418 * t
        a = np.exp(-(((u - 0.32 * np.sin(10 * t) - 0.09 * np.sin(23 * t)) / w) ** 2))
        a *= np.sin(t * pi) ** 0.91 * (1 - t) ** 0.6
        rgba = np.full((*a.shape, 4), 255, "uint8")
        rgba[:, :, 3] = np.uint8(a[::-1] * 139)
        ink("Vapour", Image.fromarray(rgba), png=True, alpha=0.74, em="cbbcae", both=True, ao=0)
        for j in range(5):
            with pose(((j - 2) * 0.024, 0, 0.023 * sin(j * 2)), ry(0.97 * j)):
                h = 0.258 + 0.052 * cos(j * 3)
                panel("Vapour", 0, h / 2, 0, 0.098, h)


def settings(x):
    with pose((x, 1.012, 20.05)):
        # Lacquered spoon, bamboo chopsticks, porcelain rest and water.
        with pose((-0.145, 0.008, -0.018), ry(0.26)):
            lathe(
                "China",
                0,
                0,
                0,
                [
                    (0, 0),
                    (0.015, 0.003),
                    (0.023, 0.018),
                    (0.022, 0.02),
                    (0.02, 0.019),
                    (0.014, 0.006),
                    (0, 0.004),
                ],
                24,
                red,
            )
            beam("China", (0, 0.012, -0.019), (0, 0.046, -0.12), 0.014, 0.008, 0.003, red)
            box("China", 0, -0.004, 0, 0.031, 0.008, 0.036, 0.003, red)
        box("China", 0.143, 0.007, -0.08, 0.047, 0.014, 0.021, 0.005, "276b73")
        for s in [-1, 1]:
            tube(
                wood,
                [(0.142 + s * 0.004, 0.003, 0.093), (0.148 + s * 0.006, 0.021, -0.138)],
                [0.0021, 0.0038],
                8,
                "e7b267",
            )
        sheet("Contact", (0.188, 0.00025, 0.099), X * 0.149, -Z * 0.149, fit=True)
        cyl("Pane", 0.188, 0.047, 0.099, 0.035, 0.094, 24)
        cyl("Skyglass", 0.188, 0.033, 0.099, 0.032, 0.064, 24, "98c6ce")
        torus("China", 0.188, 0.094, 0.099, 0.034, 0.0016, 24, 5, "c6dfdf")


def interior():
    with node("DiningRoom"):
        with node("Counter"):
            box("Bar", 4.5, 0.966, 20.22, 8.08, 0.092, 0.84, 0.012, step=0.29)
            box(wood, 4.5, 0.525, 20.421, 7.93, 0.798, 0.38, c="995c34")
            box(wood, 4.5, 0.168, 20.409, 7.957, 0.092, 0.436, c=dark)
            beam(N, (0.55, 0.351, 20.04), (8.45, 0.351, 20.04), 0.038)
            for i in range(9):
                beam(N, (0.55 + i * 0.986, 0.351, 20.04), (0.55 + i * 0.986, 0.351, 20.31), 0.029)
            for i in range(8):
                x = 1.5 + i * 0.86
                with pose((x, 0, 19.51)):
                    sheet("Contact", (0, 0.12245, 0), X * 0.72, -Z * 0.72, fit=True)
                    cyl(N, 0, 0.139, 0, 0.179, 0.034, 24, 1, 0.005)
                    cyl(M, 0, 0.415, 0, 0.043, 0.55, 16, rim)
                    torus(N, 0, 0.319, 0, 0.149, 0.013, 24, 6)
                    for j in range(3):
                        beam(
                            N,
                            (0, 0.317, 0),
                            (0.15 * sin(j * tau / 3), 0.317, 0.15 * cos(j * tau / 3)),
                            0.016,
                        )
                    cyl(M, 0, 0.643, 0, 0.189, 0.044, 28, dark, 0.008)
                    cyl(M, 0, 0.688, 0, 0.193, 0.068, 36, "a72015", 0.024)
                    torus(M, 0, 0.688, 0, 0.192, 0.002, 36, 5, "ffd591")
                if i in (4, 5):
                    settings(x)
            for x in [1.1, 3.06, 4.41, 6.97, 8.04]:
                with pose((x, 1.012, 20.485)):
                    box(wood, 0, 0.014, 0, 0.336, 0.028, 0.163, 0.005, "795137")
                    for k, col in enumerate(["b7290d", "501b0b", "cc944a"]):
                        u = -0.112 + 0.068 * k
                        cyl("China", u, 0.081, 0, 0.028, 0.106, 16, col, 0.005)
                        cyl(M, u, 0.142, 0, 0.021, 0.019, 16, rim)
                        cyl(M, u, 0.163, 0, 0.008, 0.028, 12, red)
                        cyl(M, u, 0.083, 0, 0.0284, 0.044, 16, "ffdfa2")
                    cyl("China", 0.097, 0.105, 0, 0.052, 0.16, 24, "27383b")
                    for k in range(15):
                        a = 2.4 * k
                        beam(
                            wood,
                            (0.097 + 0.021 * sin(a), 0.161, 0.021 * cos(a)),
                            (0.097 + 0.047 * sin(a), 0.286 + 0.024 * cos(k), 0.048 * cos(a)),
                            0.0065,
                            c="ffc671",
                        )
        with node("MinaseSeat", (5.8, 0.722, 19.51)):
            pass
        with node("Ramen", (5.8, 1.012, 20.05)):
            bowl(True)
        with node("EmptyBowl", (4.94, 1.012, 20.05)):
            bowl(False)
        for x in [1.44, 3.5, 5.8, 7.79]:
            with pose((x, 2.36, 20.26)):
                cyl(M, 0, 0.63, 0, 0.009, 1.126, 8, dark)
                cyl(M, 0, 0.134, 0, 0.061, 0.14, 16, rim)
                lathe(
                    M,
                    0,
                    0,
                    0,
                    [(0.237, -0.046), (0.222, 0), (0.153, 0.061), (0.043, 0.098), (0, 0.098)],
                    32,
                    "334043",
                )
                cyl("Lamp", 0, -0.046, 0, 0.223, 0.01, 32)
                ell("Lamp", 0, -0.05, 0, 0.06, 0.053, 0.06)
        # Wall cupboards and kitchen equipment leave a clear camera aisle.
        box(N, 4.5, 0.571, 23.205, 8.1, 0.915, 0.827)
        box(N, 4.5, 1.044, 23.205, 8.2, 0.049, 0.891)
        for i in range(10):
            x = 0.9 + i * 0.8
            box(wood, x, 0.592, 22.762, 0.763, 0.801, 0.073, c="753d20")
            box(N, x, 0.859, 22.707, 0.263, 0.022, 0.061)
            if i % 3 == 0:
                cyl(N, x, 1.295, 23.091, 0.283, 0.468, 24)
                cyl(N, x, 1.533, 23.091, 0.298, 0.022, 24)
                cyl(M, x, 1.562, 23.091, 0.056, 0.048, 12, rim)
                for side in [-1, 1]:
                    box(M, x + side * 0.32, 1.434, 23.091, 0.116, 0.04, 0.128, 0.009, rim)
                torus(N, x, 1.133, 23.091, 0.283, 0.008, 28, 5)
        for x in [1, 4.5, 8]:
            box(N, x, 2.317, 23.11, 2.77, 0.4, 1.179)
            box(M, x, 2.151, 22.515, 2.773, 0.039, 0.046, c=rim)
            for j in range(19):
                box("Graphite", x + (j - 9) * 0.118, 2.36, 22.515, 0.069, 0.145, 0.015)
            for u in [-0.81, 0.81]:
                cyl("Lamp", x + u, 2.113, 22.819, 0.114, 0.026, 24)
            box(N, x, 2.98, 23.33, 1.6, 0.996, 0.6)
        for x in [2.54, 6.46]:
            with pose((x, 1.85, 16.62)):
                board("Lunch" if x < 4 else "Price", 0, 0, 0, 0.935, 0.591)
        for x in [-0.56, 9.56]:
            with pose((x, 1.97, 18.84), ry(pi / 2 if x < 0 else -pi / 2)):
                board("Special", 0, 0, 0, 0.54, 1.008)
        for i in range(8):
            box(wood, 0.06 + i * 1.265, 3.441, 20.19, 0.135, 0.16, 7.14, c="683927")


if __name__ == "__main__":
    materials()
    road()
    traffic()
    district()
    facade()
    interior()
    scene("street")
