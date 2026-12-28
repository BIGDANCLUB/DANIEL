"""DM-018. Build the static street with bpy. Run with python cross.py."""

import sys
import json
import struct
import tempfile
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
from collections import defaultdict

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "oneway3d"))
import bpy
from geometry import palette, photo, pic, original, cv2, noise
from mesh import (
    S,
    V,
    X,
    Y,
    Z,
    Random,
    np,
    mat,
    surface,
    add,
    box,
    cyl,
    sheet,
    panel,
    node,
    pose,
    beam,
    tube,
    pi,
    sin,
    cos,
    tau,
    rx,
    ry,
    rz,
    lathe,
    ell,
    rgb,
    flatten,
    export,
    occlusion,
)
from plants import branch_atlas, tree, hedge, spray
from pavement import cover, drains
from street import pole, vending
import bicycle
from neighborhood import ac
import blocks
from PIL import Image, ImageDraw, ImageFont

out = HERE / "out"
out.mkdir(exist_ok=True)
rng = Random(1823)
U = rng.uniform
placements = defaultdict(list)


def tag(x, z):
    return "Near_" if -30 <= x <= 75 and abs(z) < 30 else "Far_"


def place(key, x, y, z, yaw=0, s=1):
    placements[key].append((x, y, z, yaw, s))


def build_scene(samples):
    """Create mesh data and linked objects in Blender. Keep the same PBR/UV writer as DM005."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 2
    # Pack related untextured metal finishes into a single draw call.
    batches = defaultdict(list)
    for (key, m), chunks in S.objects.items():
        if m in (
            "Metal",
            "Grate",
            "Zinc",
            "Iron",
            "Rail",
            "Ivory",
            "Pole",
            "Black",
            "Trim",
            "White",
            "Rubber",
            "Caution",
            "Brushed",
            "Tread",
            "Frame",
            "Bronze",
            "Reflector",
        ):
            tint = V(S.materials[m]["pbrMetallicRoughness"]["baseColorFactor"][:3])
            chunks = [(p, n, f, u, c * tint, u2) for p, n, f, u, c, u2 in chunks]
            m = "Paint"
        batches[key, m].extend(chunks)
    S.objects.clear()
    # Group long strips and park surfaces by the same cut distances as the props.
    for (key, m), chunks in list(batches.items()):
        if key.startswith(("Near_RoadPaint", "Near_Park", "Far_Park", "Near_Repairs")):
            del batches[key, m]
            for p, n, f, u, c, u2 in chunks:
                centers = p[f].mean(1)
                keep = (centers[:, 0] >= -30) & (centers[:, 0] <= 75) & (abs(centers[:, 2]) < 30)
                for mask, prefix in [(keep, "Near_"), (~keep, "Far_")]:
                    if not np.any(mask):
                        continue
                    idx, rev = np.unique(f[mask].ravel(), return_inverse=True)
                    batches[prefix + key.split("_", 1)[1], m].append(
                        (
                            p[idx],
                            n[idx],
                            rev.reshape(-1, 3),
                            u[idx],
                            c[idx],
                            None if u2 is None else u2[idx],
                        )
                    )
    parts = defaultdict(dict)
    for (key, m), chunks in batches.items():
        parts[key][m] = flatten(chunks)
        chunks.clear()
    if samples:
        bake = {}
        for i, (key, parts_by_material) in enumerate(parts.items()):
            if key.startswith("Far_"):
                continue
            for m, group in parts_by_material.items():
                p, n, f, u, c, u2 = group
                bake[key, m] = (
                    p + np.array([0, 100 + i * 60, 0], "f") if key in placements else p,
                    n,
                    f,
                    u,
                    c,
                    u2,
                )
        occlusion(bake, samples)
    names = {}
    for key, groups in parts.items():
        mesh = bpy.data.meshes.new(key)
        pts = []
        faces = []
        count = 0
        slots = []
        for j, (m, (p, n, f, u, c, u2)) in enumerate(groups.items()):
            pts.append(p)
            faces.append(f + count)
            count += len(p)
            slots.append(np.full(len(f), j, dtype="i"))
            mesh.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        # Y-up to Blender's Z-up right-handed space.
        xyz = np.concatenate(pts)[:, [0, 2, 1]]
        xyz[:, 1] *= -1
        fs = np.concatenate(faces)
        mesh.vertices.add(count)
        mesh.vertices.foreach_set("co", xyz.ravel())
        mesh.loops.add(fs.size)
        mesh.loops.foreach_set("vertex_index", fs.ravel())
        mesh.polygons.add(len(fs))
        mesh.polygons.foreach_set("loop_start", np.arange(0, fs.size, 3, dtype="i"))
        mesh.polygons.foreach_set("material_index", np.concatenate(slots))
        for name, channel, kind, prop in [
            ("normal_dm", 1, "FLOAT_VECTOR", "vector"),
            ("uv_dm", 3, "FLOAT2", "vector"),
            ("color_dm", 4, "FLOAT_VECTOR", "vector"),
            ("uv2_dm", 5, "FLOAT2", "vector"),
        ]:
            values = [
                a[channel] if a[channel] is not None else np.zeros_like(a[3]) for a in groups.values()
            ]
            mesh.attributes.new(name, kind, "POINT").data.foreach_set(prop, np.concatenate(values).ravel())
        mesh.update(calc_edges=True)
        if mesh.validate(verbose=False):
            raise ValueError(key)
        for i, (x, y, z, yaw, s) in enumerate(placements.get(key, [(0, 0, 0, 0, 1)])):
            name = tag(x, z) + key + "_" + str(i) if key in placements else key
            ob = bpy.data.objects.new(name, mesh)
            scene.collection.objects.link(ob)
            ob.location = (x, -z, y)
            ob.rotation_euler.z = yaw
            ob.scale = (s, s, s)
            names.setdefault(key, []).append(ob)
    bpy.context.view_layer.update()
    # Export each bpy mesh once, with vertex-aligned attributes and custom foliage normals.
    S.pivots.clear()
    S.parents.clear()
    for key, groups in parts.items():
        mesh = names[key][0].data
        pts = np.empty((len(mesh.vertices), 3), "f")
        mesh.vertices.foreach_get("co", pts.ravel())
        pts[:, 1] *= -1
        pts = pts[:, [0, 2, 1]]
        fs = np.empty((len(mesh.polygons), 3), "i")
        mesh.loops.foreach_get("vertex_index", fs.ravel())

        def attr(name, size):
            a = np.empty((len(pts), size), "f")
            mesh.attributes[name].data.foreach_get("vector", a.ravel())
            return a

        norms = attr("normal_dm", 3)
        colors = attr("color_dm", 3)
        uv = attr("uv_dm", 2)
        uv2 = attr("uv2_dm", 2)
        a = b = 0
        for m, (p, n, f, u, c, u2) in groups.items():
            sl = slice(a, a + len(p))
            S.objects[key, m].append(
                (
                    pts[sl],
                    norms[sl],
                    fs[b : b + len(f)] - a,
                    uv[sl],
                    colors[sl],
                    None if u2 is None else uv2[sl],
                )
            )
            a += len(p)
            b += len(f)
        groups.clear()
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        path = Path(tmp) / "cross.glb"
        with redirect_stdout(StringIO()):
            export(path)
        data = path.read_bytes()
        end = 20 + int.from_bytes(data[12:16], "little")
        doc = json.loads(data[20:end])
        doc["asset"]["generator"] = "DM-018 / Blender " + bpy.app.version_string + " + town3d"
        nodes = []
        for d in doc["nodes"]:
            key = d["name"]
            for ob in names[key]:
                x, z, y = ob.location
                q = ob.rotation_euler.to_quaternion()
                nodes.append(
                    dict(
                        name=ob.name,
                        mesh=d["mesh"],
                        translation=[x, y, -z],
                        rotation=[q.x, q.z, -q.y, q.w],
                        scale=list(ob.scale),
                    )
                )
            doc["meshes"][d["mesh"]]["name"] = names[key][0].name
        doc["nodes"] = nodes
        doc["scenes"][0]["nodes"] = list(range(len(nodes)))
        tris = [
            sum(doc["accessors"][p["indices"]]["count"] // 3 for p in m["primitives"])
            for m in doc["meshes"]
        ]
        total = sum(tris[d["mesh"]] for d in nodes)
        j = json.dumps(doc, separators=(",", ":")).encode()
        j += b" " * (-len(j) % 4)
        size = 20 + len(j) + len(data) - end
        print(
            len(nodes),
            "objects",
            len(tris),
            "meshes",
            len(doc["materials"]),
            "materials",
            sum(tris),
            "unique triangles",
            total,
            "triangles",
            size,
            "bytes",
        )
        print(sorted([(t, k, len(names[k])) for t, k in zip(tris, names)], reverse=True)[:24])
        assert total <= 1800000 and size <= 60000000 and len(doc["materials"]) <= 60
        assert all(d["name"].startswith(("Near_", "Far_")) for d in nodes)
        with path.open("wb") as fp:
            fp.write(struct.pack("<4sIIII", b"glTF", 2, size, len(j), 0x4E4F534A))
            fp.write(j)
            fp.write(data[end:])
        path.replace(out / "cross.glb")


def materials():
    palette()
    photo("Brick", "brick_wall_09", 2.77, "fff9ee", 0.48, 1024)
    branch_atlas()
    blocks.storefronts()
    mat("Glass", "b9d4dd", 0.12, 0.46, alpha=0.21, both=True)
    mat("Bulb", "ffedd1", 0.32, em="ffeaad")
    for i, m in enumerate(["Vending", "Cash"] + ["Drink" + str(i) for i in range(7)]):
        mat(
            m, ["f8ecd8", "386049", "9a7656", "ff9a60", "eec774", "83b652", "7db9d9", "f1f0ee", "dbd77a"][i]
        )
    # A continuous aggregate field. Tyre paths and repairs are positioned in world metres.
    g = np.random.default_rng(180)
    w = 4096

    def grain(tex, n):
        a = original(tex, size=n).mean(2, dtype="f")
        return np.tile(a - a.mean(), (w // n, w // n))

    asphalt = (
        83
        + grain("clean_asphalt", 1024) * 0.94
        + grain("asphalt_04", 2048) * 0.43
        + grain("asphalt_02", 512) * 0.32
    )
    for k, l, v in [(6, 7, 2.5), (82, 101, 2.4), (434, 740, 3.0)]:
        asphalt += noise(g, w, w, k, l) * v
    for i in range(90):
        p = (
            np.cumsum(g.normal([U(-3, 3), U(-4, 4)], 3, (rng.randrange(6, 73), 2)), axis=0)
            + g.random(2) * w
        )
        cv2.polylines(asphalt, [np.int32(p)], False, U(28, 60), rng.choice([1, 2]))
    pic("Aggregate", asphalt[:, :, None] * np.array([0.986, 1.0, 1.032], "f"), 92)
    arm = original("clean_asphalt", "arm").copy()
    arm[:, :, 2] = 0
    mat(
        "Asphalt",
        diff="Aggregate",
        nor=pic("Chippings", original("clean_asphalt", "nor_gl", 2048)),
        arm=pic("Roughness", arm),
        second=True,
        strength=0.77,
        ao=0,
        cast=False,
        rough=0.96,
    )
    n = 1024
    wear = noise(g, n, n, 2) * 0.71 + noise(g, n, n, 1) * 0.55 + noise(g, n, n, 22) * 0.4
    a = original("clean_asphalt").mean(2)
    paint = np.where(wear < -1.61, 95 + wear * 8, 202 + wear * 14 + (a - a.mean()) * 0.94)
    mat(
        "Marking",
        diff=pic("Road paint", paint[:, :, None] * [1.02, 1, 0.954]),
        nor="Chippings",
        strength=0.41,
        rough=0.8,
        tile=1.6,
        cast=False,
        ao=0,
    )
    a = original("concrete_floor_01").mean(2)
    tile = (a - a.mean())[:, :, None] * 0.47 + [181, 172, 157]
    for i in range(16):
        for j in range(9):
            x = j * 128 - 64 * (i % 2)
            y = i * 64
            tile[y : y + 63, max(0, x) : x + 127] += g.normal(0, 8) + g.normal(0, 4, 3)
            cv2.rectangle(tile, (x, y), (x + 127, y + 63), (94, 89, 79), 1)
            cv2.line(tile, (x + 1, y + 1), (x + 126, y + 1), (211, 204, 185))
    mat(
        "Sidewalk",
        diff=pic("Running bond", tile, 95),
        nor="Cement normal",
        strength=0.29,
        rough=0.88,
        tile=2.88,
    )
    grass = noise(g, n, n, 1) * 11 + noise(g, n, n, 5) * 6 + noise(g, n, n, 67) * 8
    mat("Grass", diff=pic("Turf", grass[:, :, None] + [106, 133, 60]), rough=0.92, tile=5)
    mat(
        "Soil",
        diff=pic("Loam", grass[:, :, None] * 1.42 + [85, 60, 39]),
        nor="Chippings",
        rough=1,
        tile=0.91,
    )
    shop_signs()


def shop_signs():
    for i, (label, bg, fg) in enumerate(
        [
            ("珈琲と焼菓子", "244341", "ffdea6"),
            ("洋菓子店", "f0debb", "79341d"),
            ("手打ちそば", "462f27", "fff4dc"),
            ("クリーニング", "204c72", "fcf8e4"),
            ("花と緑の店", "ece6d6", "37604b"),
            ("中華食堂", "932c21", "fff0c2"),
        ]
    ):
        im = Image.new("RGB", (1024, 128), "#" + bg)
        draw = ImageDraw.Draw(im)
        font = ImageFont.truetype(
            "/usr/share/fonts/opentype/noto/Noto"
            + ("Serif" if i in [0, 2, 4] else "Sans")
            + "CJK-Bold.ttc",
            89,
            index=0,
        )
        for j, c in enumerate(label):
            draw.text(
                (512 + (j - (len(label) - 1) / 2) * 113, 60), c, font=font, anchor="mm", fill="#" + fg
            )
        for x in [20, 878]:
            for y in [58, 68]:
                draw.line((x, y, x + 125, y), "#" + fg, 2)
        pic("Marks" + str(i), im, 96)


# Surface profiles taper to the level junction table at each mouth.
def height(x, z):
    fade = np.clip((abs(x) - 7.4) / 4, 0, 1) * np.where(z > 0, np.clip((abs(x - 46) - 5) / 4, 0, 1), 1)
    return -0.022 * np.maximum(0, (abs(z) - 5.9) / 1.4) ** 2 * fade


def crossfall(x, z, axis):
    width = 2.35 if axis else 4
    return (
        -0.016
        * np.clip((abs(x - axis) / width - 0.7) / 0.30, 0, 1) ** 2
        * np.clip((abs(z) - 10.7) / 4, 0, 1)
    )


def pavement(x, z, axis=None):
    along, across = (x, z) if axis is None else (z, x - axis)
    y = height(x, z) if axis is None else crossfall(x, z, axis)
    fade = np.clip((abs(x) - 4) / 10, 0, 1) if axis is None else np.clip((abs(z) - 7.3) / 5, 0, 1)
    col = 0.958 + 0.056 * np.cos(0.42 * x + 0.92 * z) + 0.039 * np.sin(0.23 * x - 0.31 * z)
    lanes = [-5.25, -1.75, 1.75, 5.25] if axis is None else ([0] if axis else [-1.75, 1.75])
    for j, lane in enumerate(lanes):
        drift = 0.049 * np.sin(0.45 * along + j * 3) + 0.032 * np.cos(0.167 * along)
        a = across - lane + drift
        col -= fade * 0.075 * np.exp(-((a / 0.53) ** 2))
        for side in [-1, 1]:
            b = a + side * 0.713
            col -= fade * (0.225 + 0.064 * np.sin(along * 0.258 + j)) * np.exp(-((b / 0.305) ** 2))
    if axis is None:
        for s in [-1, 1]:
            col -= np.exp(-(((x - 12 * s) / 3.4) ** 2)) * (z * s > 0) * 0.09
    surface(
        "Asphalt",
        np.stack([x, y, z], 2),
        np.stack([0.89 * x + 0.46 * z, 0.89 * z - 0.46 * x], 2) / 23.5,
        uv2=np.stack([x, z], 2) / 2.76,
        c=col[:, :, None] * [1, 0.999, 0.991],
    )


def stripe(x, z, w, d, axis=None, c=1):
    a, b = np.meshgrid(
        np.linspace(x - w / 2, x + w / 2, 2 if w < 1 else max(4, int(w / 2) + 1)),
        np.linspace(z + d / 2, z - d / 2, 2 if d < 1 else max(4, int(d / 2) + 1)),
    )
    y = height(a, b) if axis is None else crossfall(a, b, axis)
    surface("Marking", np.stack([a, y + 0.004, b], 2), np.stack([a, b], 2) / 1.6, c=c)


def arrow(x, z, yaw):
    with pose((x, 0.004, z), ry(yaw)):
        a = V(
            [
                [-0.098, 0, -2.21],
                [-0.098, 0, 0.42],
                [-0.345, 0, 0.15],
                [0, 0, 2.21],
                [0.345, 0, 0.15],
                [0.098, 0, 0.42],
                [0.098, 0, -2.21],
            ]
        )
        add("Marking", a, Y, [[0, 1, 5], [0, 5, 6], [1, 2, 3], [1, 3, 5], [3, 4, 5]], a[:, [0, 2]] / 1.6)


def road():
    with node("Far_Base"):
        box("Cement", 0, -0.19, 0, 780, 0.26, 620, c=0.53)
    for a, b in [(-245, -30), (-30, 75), (75, 253)]:
        with node(tag((a + b) / 2, 0) + "Road" + str(a)):
            step = 1 if a == -30 else 3
            x, z = np.meshgrid(np.linspace(a, b, round((b - a) / step) + 1), np.linspace(7.3, -7.3, 85))
            pavement(x, z)
    for axis in (0, 46):
        for s in [1] if axis else [-1, 1]:
            for a, b in [(7.3, 30), (30, 174)]:
                w = 5.3 if axis else 7.5
                with node(tag(axis, a * s) + "Crossroad" + str((axis, s, a))):
                    x, z = np.meshgrid(
                        np.linspace(axis - w, axis + w, 65),
                        np.linspace(max(a * s, b * s), min(a * s, b * s), 24 if a < 30 else 50),
                    )
                    pavement(x, z, axis)
    with node("Near_RoadPaint"):
        for s in [-1, 1]:
            stripe(11 * s, 3.65 * s, 0.42, 6.7)
            stripe(-1.9 * s, 11.6 * s, 3.4, 0.42, 0)
            for j in range(-8, 9):
                stripe(s * 8.4, j * 0.832, 3, 0.432)
            for j in range(-4, 5):
                stripe(j * 0.843, s * 9.4, 0.442, 2.6, 0)
            for j in [16.5, 35.5, 65, 99, 141]:
                for lane in [1.75, 5.25]:
                    arrow(j * s, lane * s, -s * pi / 2)
            for j in [17, 40, 76]:
                arrow(-1.75 * s, j * s, pi if s == 1 else 0)
            for d in [-1, 1]:
                stripe(s * 116, 0.135 * d, 209.5, 0.13, c="ffbf4f")
                stripe(3.52 * d, s * 79, 0.123, 134, 0)
                for a, b in [(11.4, 40.85), (51.15, 209)] if d == s == 1 else [(11.4, 209)]:
                    stripe(s * (a + b) / 2, d * 6.79, b - a, 0.14)
            stripe(0, 79 * s, 0.15, 134, 0)
            for j in range(14, 212, 8):
                for d in [-1, 1]:
                    stripe(j * s, 3.5 * d, 4, 0.15)
        stripe(46, 7.75, 3.64, 0.38, 46)
        for z in (14, 26, 46):
            arrow(46, z, pi)
    with node("Manhole"):
        cover(0, 0)
    with node("Grating"):
        drains(0, 0)
    for x, z in [
        (-6.21, 4.53),
        (0.82, 15.98),
        (-1.13, -13.8),
        (10.63, -1.02),
        (21.3, 2.9),
        (41.24, 5.44),
        (46.63, 11.42),
        (-24.2, -6.04),
        (57.52, -2.58),
        (72, 6.2),
        (4.24, -3.33),
        (-0.73, 36.3),
        (33, -4.78),
    ]:
        place("Manhole", x, 0, z, U(0, pi))
    with node("Near_Repairs"):
        for x, z, w, d in [
            (18.55, -4.51, 3.17, 1.41),
            (-3.6, -1.3, 1.21, 1.6),
            (41.14, 5.26, 2.36, 1.76),
            (29, 1.18, 0.65, 3.55),
            (-14.9, 4.56, 1.33, 1.53),
            (55, -2.52, 3.5, 1.15),
            (46.37, 15.3, 1.4, 3.32),
            (1.2, 22, 1.4, 2.36),
        ]:
            p = V([[-w / 2, 0, d / 2], [w / 2, 0, d / 2], [w / 2, 0, -d / 2], [-w / 2, 0, -d / 2]])
            p += np.random.default_rng(round(100 + x)).uniform(-0.06, 0.06, p.shape) * [1, 0, 1] + [
                x,
                0.0017,
                z,
            ]
            add(
                "Asphalt",
                p,
                Y,
                [[0, 1, 2], [0, 2, 3]],
                p[:, [0, 2]] / 18,
                c=U(0.55, 0.76),
                uv2=p[:, [0, 2]] / 2.1,
            )
            tube("Tar", np.vstack([p, p[:1]]) - [0, 0.007, 0], 0.010, 5)
        for _ in range(33):
            x = U(-31, 74)
            z = U(-5, 5)
            a = U(-pi, pi)
            for k in range(rng.randint(6, 17)):
                b = a + U(-0.72, 0.72)
                x1 = x + 0.17 * cos(b)
                z1 = z + 0.17 * sin(b)
                if abs(z1) > 5.8:
                    break
                sheet(
                    "Tar",
                    ((x + x1) / 2, 0.0023, (z + z1) / 2),
                    V([x1 - x, 0, z1 - z]) * 1.04,
                    V([sin(b), 0, -cos(b)]) * U(0.007, 0.024),
                )
                x, z = x1, z1


def paving(x, y, z, rev=False):
    # Soft contact beneath the street furniture. Keep this in the paving itself.
    shade = 1 - 0.09 * np.exp(-(((abs(z) - 7.53) / 0.165) ** 2))
    if np.min(z) > 0:
        for a, b, w, d in [
            (18.6, 8.75, 2.67, 0.63),
            (9.42, 11.62, 0.59, 0.42),
            (12.18, 9.28, 0.17, 0.17),
            (42.78, 9.43, 0.11, 0.11),
        ] + [(x, 8.57, 1.1, 0.612) for x in (-39, -28, -15, 24, 36, 54, 67, 79)]:
            dist = np.maximum(abs(x - a) - w, 0) ** 2 + np.maximum(abs(z - b) - d, 0) ** 2
            shade -= 0.31 * np.exp(-dist / 0.048)
    surface(
        "Sidewalk",
        np.stack([x, y, z], 2),
        np.stack([x, z], 2) / 2.88,
        rev=rev,
        c=shade[:, :, None] * [1, 1, 1],
    )


def walk(lo, hi, edge, sign, vertical=False):
    # Long straight borders. First axis follows street, second runs inwards.
    main = not vertical

    def level(u):
        t = 10.7 if main else 12
        if vertical and abs(edge) > 20:
            return np.full_like(u, 0.13)
        return 0.031 + 0.099 * np.clip((abs(u) - t + 0.7) / 1.34, 0, 1)

    def pos(a, b, h):
        return np.stack([a, h, b] if main else [b, h, a], -1)

    rev = (sign > 0) == main
    n = round(hi - lo)
    a = np.linspace(lo, hi, n + 1)
    # The alley corner is smaller. Crop just the last row of paving at each tangent.
    dense = main and sign > 0 and hi <= 75 and lo >= -30
    u, v = np.meshgrid(
        np.linspace(lo, hi, n * 5 + 1) if dense else a,
        [0.19, 0.32, 0.52, 0.72, 0.81, 0.98, 1.6, 1.97, 2.12, 2.26, 2.42, 3.4]
        if dense
        else ([0.19, 0.6, 1.6, 2.42, 3.4] if main else [0.19, 0.6, 1.6, 2.8, 4.3]),
    )
    if main and sign > 0 and (hi == 41.15 or lo == 50.85):
        v[-1] = 2.5
        l, r = (lo, 39.35) if hi == 41.15 else (52.65, hi)
        ax, az = np.meshgrid(np.linspace(l, r, int(r - l) + 1), [9.8, 10.7])
        top = level(ax) + (0.13 - level(ax)) * np.clip((az - 7.9) / 2.2, 0, 1)
        top += np.clip((8.55 - ax) / 1.15, 0, 1) * (0.031 + 0.099 * (az - 7.49) / 3.21 - top)
        paving(ax, top, az, True)
    h = level(u) + (0.13 - level(u)) * np.clip((v - 0.6) / 2.2, 0, 1)
    # Match the radial corner exactly on its boundary.
    if main or abs(edge) < 20:
        mix = np.clip((1.15 - abs(abs(u) - (7.4 if main else 10.7))) / 1.15, 0, 1)
        h += mix * (0.031 + 0.099 * np.clip((v - 0.19) / 3.21, 0, 1) - h)
    p = pos(u, edge + sign * v, h)
    paving(p[:, :, 0], p[:, :, 1], p[:, :, 2], rev)

    def row(t, y):
        return pos(a, np.full_like(a, edge + sign * t), a * 0 + y)

    curb = level(a)
    rows = [
        row(-0.25, 0.005),
        row(0, 0.005),
        row(0, curb - 0.018),
        row(0.021, curb + 0.002),
        row(0.19, curb + 0.002),
        row(0.19, curb),
    ]
    for i in range(len(rows) - 1):
        surface("Cement", rows[i : i + 2], rev=rev, c=[0.61, 0.75, 0.93, 1, 0.72][i])
    for i, t in enumerate(a[1:-1]):
        if not -72 < t < 118:
            continue
        if i % 10 == 4:
            x, _, z = pos(t, edge - sign * 0.127, 0)
            place("Grating", x, 0.005, z, pi / 2 if main else 0)
        else:
            sheet(
                "Grate",
                pos(t, edge - sign * 0.127, 0.006),
                X * (0.009 if main else 0.218),
                -Z * (0.218 if main else 0.009),
            )
        if level(t) > 0.129:
            sheet(
                "Grate",
                pos(t, edge + sign * 0.106, 0.134),
                X * (0.008 if main else 0.16),
                -Z * (0.16 if main else 0.008),
                c=0.9,
            )


def corner(cx, cz, s, t, r, low):
    a = np.linspace(0, pi / 2, 37)
    y = 0.031 if low else 0.13

    def row(q, h):
        return np.stack([cx - s * (r - q) * np.sin(a), a * 0 + h, cz - t * (r - q) * np.cos(a)], 1)

    rows = [
        row(-0.25, 0.005),
        row(0, 0.005),
        row(0, y - 0.018),
        row(0.021, y + 0.002),
        row(0.19, y + 0.002),
        row(0.19, y),
    ]
    for i in range(len(rows) - 1):
        surface("Cement", rows[i : i + 2], rev=s * t < 0, c=[0.61, 0.75, 0.93, 1, 0.72][i])
    p = np.vstack([rows[-1], [cx, 0.13, cz]])
    f = np.array([[i, i + 1, len(a)] for i in range(len(a) - 1)])
    add("Sidewalk", p, Y, f if s * t > 0 else f[:, ::-1], p[:, [0, 2]] / 2.88)
    for i in range(3, 36, 5):
        tube("Grate", [rows[j][i] + Y * 0.001 for j in (3, 4)], 0.004, 4)


def footways():
    for t in (-1, 1):
        for s in (-1, 1):
            with node("Near_Walk" + str((s, t))):
                walk(*sorted([7.4 * s, (41.15 if t == s == 1 else (75 if s == 1 else -30))]), 7.3 * t, t)
                walk(*sorted([10.7 * t, 30 * t]), 4 * s, s, True)
                corner(7.4 * s, 10.7 * t, s, t, 3.4, True)
            with node("Far_Walk" + str((s, t))):
                walk(*sorted([75 if s == 1 else -30, 224 * s]), 7.3 * t, t)
                walk(*sorted([30 * t, 160 * t]), 4 * s, s, True)
    with node("Near_Alley"):
        walk(50.85, 75, 7.3, 1)
        for s in (-1, 1):
            walk(9.8, 30, 46 + s * 2.35, s, True)
            corner(46 + s * 4.85, 9.8, s, 1, 2.5, False)
    with node("Far_Alley"):
        for s in (-1, 1):
            walk(30, 154, 46 + s * 2.35, s, True)
    with node("Near_Sockets"):
        for x, z in [(-10.2, 8.03), (10.2, -8.03), (5, 10.2), (-5, -10.2)]:
            cyl("Cement", x, 0.066, z, 0.313, 0.11, 32, c=0.84)
    with node("Tactile"):
        box("Paint", 0, 0.005, 0, 0.294, 0.012, 0.294, c="c8892c")
        for v in [-0.102, -0.034, 0.034, 0.102]:
            for u in [-0.102, -0.034, 0.034, 0.102]:
                cyl("Paint", u, 0.012, v, 0.017, 0.008, 6, c="ffce58")
    with node("Guidance"):
        for i in range(4):
            box("Paint", 0.3 * i - 0.45, 0.004, 0, 0.296, 0.011, 0.3, c="d39735")
            for j in [-0.105, -0.035, 0.035, 0.105]:
                box("Paint", 0.3 * i - 0.45, 0.011, j, 0.271, 0.006, 0.031, c="f8c458")
    for t in [-1, 1]:
        for s in [-1, 1]:
            for j in range(8):
                x = 7.55 + j * 0.30
                place("Tactile", x * s, 0.031 + 0.009 * max(0, (8.55 - x) / 1.15), t * 7.78)
            for j in range(6):
                z = 9.29 + j * 0.3
                x = 4.455 + max(0, 10.7 - z) ** 2 * 0.165
                if s == t and 9.92 < z < 10.54:
                    x = 4.425
                place("Tactile", s * x, 0.042 if z < 10.7 else 0.031, t * z)
            for k in range(70):
                x = (11.9 + k * 1.2) * s
                if t > 0 and 40 < x < 52:
                    continue
                place("Guidance", x, 0.13, t * 9.85)
            for k in range(22):
                place("Guidance", s * 6.04, 0.13, t * (13.6 + 1.2 * k), pi / 2)


def bloom(kind, color):
    from plants import blade

    h = [0.42, 0.33, 0.49, 0.43, 0.52][kind] * U(0.93, 1.1)
    tip = V([U(-0.069, 0.069), h, U(-0.048, 0.048)])
    axis = V([Y * -0.014, tip * 0.28 - X * 0.023, tip * 0.74 + Z * 0.022, tip])
    tube("Stem", axis, [0.005, 0.004, 0.0032, 0.0026], 6, c=U(0.62, 1.15))
    for j in range(12):
        u = j * 0.063 + 0.031
        p = V([np.interp(u, [0, 0.28, 0.74, 1], v) for v in axis.T])
        l = U(0.11, 0.17) * (1 - u * 0.81)
        blade(
            p,
            j * 2.4,
            l,
            U(0.012, 0.032) * (1 - 0.54 * u),
            l * U(0.72, 1.57),
            l * U(0.6, 1.15),
            rgb(rng.choice(["578939", "488234", "699832", "405f21", "729435"])) * (0.67 + u),
        )
    n = [9, 16, 7, 12, 6][kind]
    with pose(tip, rx(U(-0.56, 0.58)) @ rz(U(-0.46, 0.4))):
        if kind == 4:
            tube("Stem", [Y * -0.01, Y * 0.115], 0.002, 5)
            for i in range(35):
                with pose(Y * i * 0.0032, ry(2.40 * i) @ rz(0.28 + 0.02 * i)):
                    ell("Petal", 0.014, 0, 0, 0.015, 0.008, 0.009, 6, 3, c=rgb(color) * U(0.72, 1.18))
            return
        for j in range(n):
            with pose(r=ry(tau * j / n + U(-0.06, 0.06)) @ rz(U(-0.15, 0.15))):
                u, v = np.meshgrid(np.linspace(-1, 1, 5), [0, 0.23, 0.61, 0.88, 1])
                rad = [0.077, 0.065, 0.068, 0.081][kind] * U(0.93, 1.08)
                x = 0.009 + rad * (v - v**4 * (0.1 * u**2 + 0.025 * np.cos(6 * u)))
                z = u * rad * (0.072 + np.sin(v * 2.79) ** 0.64) * [0.4, 0.197, 0.56, 0.31][kind]
                y = rad * (
                    v * [0.39, 0.16, 0.28, 0.33][kind]
                    + v * v * [0.11, -0.14, 0.32, -0.39][kind]
                    + 0.088 * u * u * v
                    + 0.043 * np.sin(j + u * 6) * v
                )
                tint = (0.43 + 0.64 * np.sqrt(v) + 0.15 * np.cos(u * 4 + j))[:, :, None] * rgb(color) + v[
                    :, :, None
                ] ** 4 * [0.085, 0.053, 0.043]
                surface("Petal", np.stack([x, y, z], 2), c=tint)
        ell(
            "Petal",
            0,
            0.006,
            0,
            0.019,
            0.013,
            0.019,
            12,
            5,
            c=["ef9b0e", "ec9d0d", "482317", "6a3510"][kind],
        )
        for i in range(23):
            a = 2.4 * i
            r = 0.018 * (i / 23) ** 0.5
            ell(
                "Petal",
                r * cos(a),
                0.019 - 0.008 * (r / 0.018) ** 2,
                r * sin(a),
                0.0029,
                0.0036,
                0.0029,
                4,
                2,
                c=rng.choice(["ffc637", "ffdd62", "ffa31d"]) if kind < 2 or i > 16 else "8e4d16",
            )


def layered_tree(seed, evergreen):
    """Two other habits for the park. Tiered blue-green boughs and an upright fan."""
    r = Random(seed)
    trunk = V(
        [
            [0, -0.036, 0],
            [0, 0.16, 0],
            [0.039, 1.84, 0.008],
            [0, 3.03, 0.072],
            [0.071, 4.29, 0.058],
            [0.028, 5.912, 0],
        ]
    )
    tube("Bark", trunk, [0.182, 0.144, 0.093, 0.071, 0.048, 0.014], 10, c=0.82)
    for j in range(29 if evergreen else 18):
        f = j / (29 if evergreen else 18)
        h = 1.78 + f * 3.89
        origin = V([np.interp(h, trunk[:, 1], u) for u in trunk.T])
        theta = j * 2.38 + r.uniform(-0.137, 0.137)
        radial = V([cos(theta), 0, sin(theta)])
        spread = r.uniform(1.14, 1.63) * ((1 - f) ** 0.68 if evergreen else 0.54 + 0.21 * sin(f * pi))
        mid = origin + radial * spread * 0.51 + Y * (0.134 if evergreen else 0.64 * (1 - f))
        tip = origin + radial * spread + Y * (0.016 if evergreen else 1.22 * (1 - f))
        tube("Bark", [origin, mid, tip], [0.046, 0.024, 0.009], 5, caps=False)
        for i in range(9 if evergreen else 14):
            t = r.uniform(0.18, 1)
            a = theta + r.uniform(-1.4, 1.4)
            v = V([cos(a), r.uniform(-0.45, 0.45) if evergreen else r.uniform(0.7, 2.3), sin(a)])
            length = r.uniform(0.68, 1.16) * (1 - 0.32 * f)
            tint = V([0.415, 0.729, 0.764] if evergreen else [0.988, 0.944, 0.44]) * r.uniform(0.62, 1.11)
            spray(
                mid * t + origin * (1 - t) if i % 4 == 0 else mid * (1 - t) + tip * t,
                v,
                length,
                length * 0.943,
                r.uniform(-pi, pi),
                3 if evergreen else 1,
                tint,
            )
    for i in range(20):
        spray(trunk[-1] - Y * 0.334, [cos(i), 1.4, sin(i)], 0.8, 0.61, i * 2, 3 if evergreen else 1, tint)


def garden():
    colors = [
        "fa4379",
        "fff6db",
        "ed3224",
        "ffad09",
        "7956cc",
        "f99ed5",
        "ffdb3b",
        "fd6440",
        "ff8127",
        "a57bfa",
    ]
    for i, color in enumerate(colors):
        with node("Flower" + str(i)):
            bloom(i % 5, color)
    with node("Near_Garden", (18.6, 0.13, 8.75)):
        box("Block", 0, 0.19, 0, 5.33, 0.375, 1.23, c="a77a60")
        box("Soil", 0, 0.363, 0, 5.15, 0.043, 1.06)
        for s in [-1, 1]:
            for j in range(18):
                box(
                    "Cement",
                    (j - 8.5) * 0.3,
                    0.385,
                    s * 0.586,
                    0.296,
                    0.08,
                    0.128,
                    0.008,
                    c=rng.choice(["f5ccb1", "e9be94", "e7b289"]),
                )
            for j in range(4):
                box("Cement", s * 2.636, 0.385, (j - 1.5) * 0.26, 0.128, 0.08, 0.256, 0.008, c="f2c797")
            for k in range(4):
                for j in range(21 + k % 2):
                    box(
                        "Plaster",
                        (j - 10 - 0.5 * (k % 2)) * 0.242,
                        0.046 + k * 0.087,
                        s * 0.619,
                        0.237,
                        0.082,
                        0.025,
                        c=rng.choice(["bb6746", "c58460", "ca8655", "ab5a39", "b97855"]),
                        off=(U(0, 1), U(0, 1)),
                    )
        for j in range(120):
            ell(
                "Cement",
                U(-2.55, 2.55),
                0.387,
                U(-0.52, 0.52),
                U(0.009, 0.03),
                0.012,
                0.014,
                5,
                2,
                c="ad8c68",
            )
    for i in range(28):
        for j in range(6):
            x = 16.16 + i * 0.178 + 0.078 * (j % 2) + U(-0.046, 0.046)
            z = 8.31 + 0.175 * j + U(-0.048, 0.048)
            z = 8.36 + (z - 8.31) * 0.885
            k = rng.choice(([1, 6, 3, 5], [2, 7, 8, 1], [0, 5, 3, 6], [4, 9, 0, 2])[(i // 5 + j // 3) % 4])
            place("Flower" + str(k), x, 0.51, z, U(0, tau), U(0.64, 0.96) + 0.055 * j)
    with node("Planting"):
        box("Soil", 0, 0.033, 0, 2.06, 0.08, 1.1)
        for s in [-1, 1]:
            box("Cement", 0, 0.065, s * 0.59, 2.26, 0.14, 0.09, c=0.83)
            box("Cement", s * 1.08, 0.065, 0, 0.093, 0.14, 1.1)
            hedge(s * 0.73, 0.056, 0, 0.38, 0.74, 0.49, 103 + s)
    for i, (broad, seed) in enumerate(
        [(0.98, 562), (0.47, 155), (1.24, 793), (0.76, 83), (0.98, 41), (0.63, 677)]
    ):
        with node("Tree" + str(i)):
            if i in (1, 5):
                layered_tree(seed, i == 5)
            else:
                tree(0, 0, 0, 5.75, seed, broad, i >= 4)
    for x in [
        -121,
        -106,
        -92,
        -80,
        -68,
        -52,
        -39,
        -28,
        -15,
        24,
        36,
        54,
        67,
        79,
        95,
        108,
        128,
        138,
        154,
        165,
    ]:
        place("Planting", x, 0.13, 8.57)
        place("Tree" + str(rng.randrange(4 if abs(x) < 80 else 6)), x, 0.2, 8.57, U(0, tau), U(0.88, 1.17))
    with node("Hedge"):
        hedge(0, 0, 0, 3.14, 0.64, 0.83, 167)
    with node("Verge"):
        for i in range(130):
            x = U(-1.58, 1.58)
            z = U(-0.115, 0.115)
            for k in range(3):
                p = V([x, 0, z])
                d = V([U(-0.05, 0.05), U(0.058, 0.16), U(-0.065, 0.065)])
                add(
                    "Leaf",
                    [p - X * 0.008, p + X * 0.008, p + d],
                    Y,
                    [[0, 1, 2]],
                    c=rng.choice(["657f26", "899f3a", "acb840"]),
                )
    for lo, hi in [(-52, -8.3), (8.3, 131)]:
        for j in range(round((hi - lo) / 3.2)):
            x = lo + j * 3.2 + 1.6
            if j % 7 != 2:
                place("Hedge", x, 0.13, -11.54, pi * (j % 2))
            if -36 < x < 86:
                place("Verge", x, 0.13, -10.96, pi * (j % 2))
        for j in range(3):
            for x in np.arange(lo + 3, hi - 1, 6.7):
                k = rng.randrange(4) if j == 0 else rng.randrange(4, 6)
                tx = x + U(-1.7, 1.7)
                tz = -13.7 - 8.7 * j + U(-1, 1)
                # Leave the paths clear around the tree pits.
                for path in np.arange(lo + 8, hi - 1, 22.4):
                    if abs(path - tx) < 1.16:
                        tx = path + (-1.18 if tx < path else 1.18)
                if j == 0 and 27 < tx < 48:
                    k = 5 if tx < 40 else 1
                place("Tree" + str(k), tx, 0.125, tz, U(0, tau), U(0.64, 0.776))
        with node(tag((lo + hi) / 2, -15) + "Park" + str(lo)):
            x, z = np.meshgrid(np.linspace(lo, hi, round(hi - lo)), np.linspace(-10.7, -34.6, 25))
            c = 0.82 + 0.13 * np.sin(0.52 * x + z * 0.94) + 0.122 * np.cos(0.8 * x + z * 0.19)
            surface(
                "Grass",
                np.stack([x, x * 0 + 0.13, z], 2),
                np.stack([x, z], 2) / 4.52,
                c=c[:, :, None] * [1.0, 1.0, 1.0],
            )
            for y, d in [(-17.85, 2.3), (-26.5, 1.6)]:
                box("Cement", (lo + hi) / 2, 0.115, y, hi - lo, 0.05, d, c="f4e1bc")
            for a in np.arange(lo + 8, hi - 1, 22.4):
                box("Cement", a, 0.112, -22.65, 1.8, 0.048, 23.9, c="eee0c8")


def roof(w, d, h, k):
    # Service runs, access ladder, ventilation stacks and a tank on a steel cradle.
    with pose((0, h + 0.106, 0)):
        for j in range(2):
            a = -w * 0.38 + j * 0.19
            tube(
                "Zinc",
                [(a, 0, -1.96), (a, 0.18, -2.32), (a, 0.18, -d * 0.64), (0.14 * w, 0.18, -d * 0.64)],
                0.065,
                8,
            )
            for z in [-2.64, -3.93, -5.12]:
                box("Cement", a, 0.06, z, 0.29, 0.12, 0.15)
        for j in range(3):
            a = -w * 0.28 + j * 0.53
            cyl("Zinc", a, 0.39, -d + 0.91, 0.091, 0.84, 10)
            cyl("Metal", a, 0.82, -d + 0.91, 0.16, 0.13, 10, c="9fa2a0")
        if k % 3:
            panel("Iron", 0.22 * w, 0.87, -d * 0.66 + 1.532, 0.91, 1.73)
            panel("Metal", 0.22 * w, 0.85, -d * 0.66 + 1.544, 0.84, 1.68, c="929389")
            box("Iron", w * 0.22, 1.76, -d * 0.66 + 1.72, 1.1, 0.08, 0.48)
            for i in [-1, 1]:
                cyl("Zinc", w * 0.22 + 0.91 + 0.22 * i, 1.23, -d * 0.66 + 1.685, 0.028, 2.48, 8)
            for j in range(8):
                box("Zinc", w * 0.22 + 0.91, 0.21 + 0.29 * j, -d * 0.66 + 1.685, 0.47, 0.034, 0.03)
        if k % 2 == 0:
            with pose((-w * 0.209, 0, -d * 0.53)):
                for s in [-1, 1]:
                    for t in [-1, 1]:
                        box("Iron", 0.64 * s, 0.35, 0.64 * t, 0.069, 0.7, 0.069)
                    beam("Grate", (-0.64, 0, s * 0.64), (0.64, 0.68, s * 0.64), 0.041)
                box("Grate", 0, 0.68, 0, 1.68, 0.105, 1.68)
                cyl("Ivory", 0, 1.49, 0, 0.74, 1.51, 24)
                for y in [0.76, 1.48, 2.21]:
                    cyl("Zinc", 0, y, 0, 0.76, 0.069, 24)
                cyl("Grate", 0, 2.28, 0, 0.28, 0.09, 18)
                tube("Zinc", [(0.42, 2.23, 0), (0.42, 2.46, 0), (0.91, 2.46, 0), (0.91, 0, 0)], 0.041, 8)
        else:
            for j in range(3):
                with pose((-w * 0.183, 0.43, -3.19 - j * 1.58), rx(-0.31)):
                    box("Grate", 0, 0, 0, w * 0.352, 0.054, 1.39)
                    for n in range(5):
                        box("Tint", w * 0.069 * (n - 2), 0.035, 0, w * 0.067, 0.02, 1.355, c="5680ad")
                for t in [-1, 1]:
                    box("Zinc", -w * 0.183 + w * 0.142 * t, 0.176, -3.56 - j * 1.58, 0.064, 0.352, 0.061)


def retail(w, d, f, k):
    blocks.shop(w, d, f, k, True)
    shop_depth(w, d, f, k)
    roof(w, d, 3.8 + 3.01 * f, k)
    if k % 3 == 2:
        for j in range(f):
            y = 4.43 + 3.01 * j
            for u in range(3):
                x = w * (u - 1) / 3
                box("Cement", x, y - 0.13, 0.78, w / 3 - 0.012, 0.15, 0.92)
                box(
                    "Metal",
                    x,
                    y + 0.34,
                    1.158,
                    w / 3 - 0.021,
                    0.94,
                    0.115,
                    c=rng.choice(["e0dcca", "bfc4bb", "c9b8a7"]),
                )
                for dy in [0.86, 1.02]:
                    box("Iron", x, y + dy, 1.15, w / 3 - 0.009, 0.047, 0.047)
                for t in [-1, 1]:
                    box("Zinc", x + t * w * 0.153, y + 0.93, 1.15, 0.032, 0.22, 0.033)
                    box("Plaster", x + t * w * 0.163, y + 1.15, 0.715, 0.049, 2.43, 1.04, c="c5c3b9")
                    box("Iron", x + t * w * 0.163, y + 2.366, 0.712, 0.062, 0.038, 1.095)
                if u == 1 or j % 2:
                    ac(x, y + 0.308, 0.704)
                else:
                    box("Trim", x, 0.918 + y, 1.074, 1.42, 0.156, 0.218)
                    hedge(x, 0.967 + y, 1.11, 1.25, 0.085, 0.25, k + u + j)
    for s in [-1, 1]:
        with pose((s * (w / 2 + 0.014), 0, -1.103), ry(s * pi / 2)):
            for i in range(2):
                a = i * 0.162
                tube(
                    "Zinc",
                    [
                        (a, 0.1, 0.073),
                        (a, 3.28, 0.073),
                        (a + 0.12, 3.6, 0.073),
                        (a + 0.12, 3.8 + f * 3, 0.073),
                    ],
                    0.053,
                    7,
                )
            for j in range(f + 1):
                box("Iron", 0.218, 1.54 + 3 * j, 0.058, 0.47, 0.061, 0.117)
            for j in range(3):
                box("Ivory", -0.473, 1.01 + j * 0.27, 0.102, 0.34, 0.246, 0.22)
                box("Grate", -0.473, 1.02 + j * 0.27, 0.226, 0.18, 0.087, 0.05)
        for j in range(f):
            if k % 3 != 2:
                for x in [s * w * 0.21]:
                    box("Glass", x, 5.12 + j * 3.01, 0.249, w * 0.372, 1.41, 0.012)


def background():
    # One detailed storey in the atlas for distant elevations.
    a = np.full((384, 768, 3), 209, np.uint8)
    for j in range(3):
        x = 29 + 256 * j
        cv2.rectangle(a, (x, 75), (x + 195, 265), (61, 65, 68), -1)
        for n in range(2):
            u = x + 7 + n * 94
            for i in range(170):
                q = U(0.97, 1.03) * (1 - i * 0.0028)
                a[i + 82, u : u + 89] = V(rng.choice([[89, 121, 141], [111, 132, 144]])) * q
            a[82:252, u : u + 14] = [172, 172, 163]
            if j == 1:
                a[82:161:2, u : u + 89] = [194, 193, 184]
        a[264:272, x - 8 : x + 202] = [241, 237, 221]
    a[-18:] = [128, 126, 121]
    a[-8:] = [227, 223, 216]
    mat("Distant", diff=pic("Distant windows", a), rough=0.58)
    for k in range(3):
        paint = a.copy()
        if k == 0:
            paint[:68] = [115, 126, 127]
            paint[271:] = [132, 145, 148]
            for l in range(12):
                paint[273 + l * 9 : 276 + l * 9] = [195, 191, 182]
        elif k == 1:
            paint[:69] = [186, 145, 114]
            paint[269:] = [185, 140, 117]
            paint[70:271, 0:20] = [178, 130, 110]
            paint[70:271, -20:] = [178, 130, 110]
        else:
            paint[64:297] = np.linspace([77, 108, 137], [33, 53, 74], 233)[:, None, :]
            paint[64:297, ::96] = [32, 41, 54]
            paint[64:297, 1::96] = [32, 41, 54]
            paint[273:297] = [63, 82, 92]
        mat("Upper" + str(k), diff=pic("Exterior" + str(k), paint), rough=0.48)
    for k in range(15):
        w, d, h = 11.1, 10.1, 3.03 * (2 + (k * 7) % 6)
        with node("Block" + str(k)):
            skin = rgb(blocks.plasters[k % 7])
            for s in [-1, 1]:
                for x, z, yaw, b in [(0, s * d / 2, (1 - s) * pi / 2, w), (s * w / 2, 0, s * pi / 2, d)]:
                    with pose((x, 0, z), ry(yaw)):
                        style = "Distant" if k % 4 == 0 else "Upper" + str(k % 3)
                        panel(
                            style,
                            0,
                            h / 2,
                            0,
                            b,
                            h,
                            c=skin,
                            uv=[[0, h / 3.03], [2, h / 3.03], [2, 0], [0, 0]],
                        )
                        if k % 4 == 2:
                            for v in [-1, 1]:
                                box("Plaster", v * b * 0.479, h / 2, 0.091, 0.453, h, 0.23, c=skin)
            box("Cement", 0, h, 0, w + 0.22, 0.24, d + 0.22)
            if k % 3 != 2:
                box("Plaster", -2, h + 0.83, -1.3, 3.7, 1.64, 3.4, c=skin)
                box("Grate", -2, h + 1.69, -1.3, 3.81, 0.12, 3.5)
            if k % 5 == 2:
                box("Grate", 1.7, h + 0.51, 2, 1.82, 1.13, 1.81)
                cyl("Ivory", 1.7, h + 1.97, 2, 1, 1.85, 12)
                cyl("Zinc", 1.7, h + 2.89, 2, 1.02, 0.09, 12)
            if k % 2:
                for j in range(3):
                    box("Ivory", 1.1 + j * 1.32, h + 0.46, -2.7, 1, 0.71, 0.88)
            if k % 3 == 1:
                for j in range(round(h / 3.03)):
                    box("Plaster", 0, 0.59 + 3.03 * j, 5.71, w, 1.17, 0.13, c=skin)
                    box("Cement", 0, 0.1 + 3.03 * j, 5.37, w, 0.2, 0.78)
                for x in [-5.48, 0, 5.48]:
                    box("Plaster", x, h / 2, 5.38, 0.14, h, 0.75, c=skin)
    for t in [-1, 1]:
        for j in range(14):
            z = t * (16.6 + 11.3 * j + (1.9 if t < 0 and j >= 2 else 0))
            for s in [-1, 1]:
                for i in range(18):
                    x = s * (14.28 + 11.99 * i)
                    if t > 0 and ((j == 0 and -80 < x < 130) or (i in [2, 3] and s > 0 and j < 12)):
                        continue
                    if t < 0 and j < 2 and -51 < x < 138:
                        continue
                    if j > 5 and i > 8 and j % 2 == 1:
                        continue
                    place(
                        "Block" + str(rng.randrange(15)),
                        x,
                        0.1,
                        z + U(-0.29, 0.29),
                        pi if t == 1 else 0,
                        U(0.94, 1.022),
                    )
    for x, z, yaw in [(0, -169, 0), (0, 169, pi), (46, 167, pi), (239, 0, -pi / 2), (-232, 0, pi / 2)]:
        for i in [-1, 0, 1]:
            place("Block" + str(3 + i), x + 12 * i * cos(yaw), 0, z - 12 * i * sin(yaw), yaw)


def district():
    # Block infill below the kerb slabs. It ends short of the roadways.
    with node("Far_Foundations"):
        for a, b, t in [(-227, -7.4, -1), (7.4, 225, -1), (-227, -7.4, 1), (7.4, 41.5, 1), (50.5, 225, 1)]:
            box("Cement", (a + b) / 2, 0.022, t * 85.49, b - a, 0.198, 149.62, c=0.855)
    background()
    for a, b, keys in [
        (-78, -7.95, [4, 7, 1, 6, 8, 3, 2]),
        (7.95, 41.52, [1, 6, 5]),
        (50.52, 125, [4, 8, 3, 0, 7, 5, 10]),
    ]:
        step = (b - a) / len(keys)
        for i, k in enumerate(keys):
            x = a + step * (i + 0.5)
            with node(tag(x, 12) + "Arcade" + str(round(x)), (x, 0.121, 12.31 + U(-0.12, 0.27)), ry(pi)):
                w = step - 0.44
                d = U(8.16, 9.45)
                f = [2, 1, 5, 3, 2, 3, 2, 4, 6, 3, 1][k]
                if -39 < x < 78:
                    retail(w, d, f, k)
                else:
                    blocks.shop(w, d, f, k, False)
    for s in (-1, 1):
        z = 27.24
        x = 46 + s * 5.11
        with node(tag(x, z) + "Lane" + str(s), (x, 0.121, z), ry(-s * pi / 2)):
            blocks.shop(10.49, 8.1, 1, (3 * s) % 11, False)
            for k in range(2):
                ac(-3.6 + k * 1.17, 0.363, 0.47)
            box("Block", 3, 0.54, 1.87, 4.84, 1.08, 0.18, step=1.0)
            box("Cement", 3, 1.098, 1.87, 4.9, 0.065, 0.24)
            hedge(3, 0, 1.51, 4, 0.41, 1.36, s + 220)


def furniture():
    with node("Bench"):
        for x in [-0.71, 0.71]:
            for z in [-0.176, 0.176]:
                cyl("Zinc", x, 0.033, z, 0.072, 0.067, 10)
            tube("Iron", [(x, 0, 0.185), (x, 0.372, 0.16), (x, 0.364, -0.176), (x, 0, -0.18)], 0.03)
            tube("Iron", [(x, 0.364, -0.176), (x, 0.89, -0.299)], 0.031)
            tube("Iron", [(x, 0.439, 0.136), (x, 0.615, 0.11), (x, 0.615, -0.23)], 0.022)
        for j in range(5):
            box("OakDark", 0, 0.411, j * 0.091 - 0.165, 1.81, 0.068, 0.082, 0.006, c=U(0.85, 1))
        for j in range(3):
            with pose((0, 0.573 + j * 0.124, -0.184 - 0.03 * j), rx(-0.226)):
                box("OakDark", 0, 0, 0, 1.81, 0.11, 0.054, 0.006)
                for x in [-0.71, 0.71]:
                    box("Zinc", x, 0, 0.029, 0.018, 0.018, 0.006)
    with node("Guard"):
        for x in [-1.187, 1.187]:
            cyl("Cement", x, 0.035, 0, 0.083, 0.073, 10)
            cyl("Grate", x, 0.397, 0, 0.047, 0.794, 10)
            cyl("Metal", x, 0.796, 0, 0.054, 0.051, 10, c="485257")
            cyl("Caution", x, 0.709, 0, 0.048, 0.043, 10)
        for y in [0.228, 0.48, 0.773]:
            tube("Grate", [(-1.18, y, 0), (1.18, y, 0)], 0.029, 8, c=0.86)
        for x in [-0.698, 0, 0.698]:
            box("Zinc", x, 0.35, 0, 0.024, 0.26, 0.024)
            box("Paint", x, 0.602, 0.03, 0.103, 0.045, 0.018, c="efb43f")
    with node("Bollard"):
        cyl("Cement", 0, 0.048, 0, 0.123, 0.1, 14)
        lathe(
            "Grate",
            0,
            0,
            0,
            [
                (0.092, 0),
                (0.081, 0.238),
                (0.064, 0.726),
                (0.085, 0.751),
                (0.083, 0.802),
                (0.05, 0.83),
                (0, 0.84),
            ],
            14,
        )
        cyl("Paint", 0, 0.697, 0, 0.068, 0.053, 14, c="f5bc50")
    with node("Streetlamp"):
        lathe(
            "Iron",
            0,
            0,
            0,
            [
                (0.178, 0),
                (0.173, 0.122),
                (0.119, 0.16),
                (0.105, 0.55),
                (0.09, 0.65),
                (0.065, 6.55),
                (0, 6.57),
            ],
            12,
        )
        for i in [-1, 1]:
            for j in [-1, 1]:
                cyl("Zinc", i * 0.098, 0.11, 0.098 * j, 0.021, 0.072, 6)
        for h in [0.65, 1.19, 6.2, 6.53]:
            cyl("Zinc", 0, h, 0, 0.102 if h < 2 else 0.077, 0.052, 12)
        tube("Grate", [(0, 6.41, 0), (0, 6.74, 0.22), (0, 6.97, 0.623), (0, 7.051, 1.58)], 0.055, 9)
        tube("Grate", [(0, 5.99, 0), (0, 6.99, 0.91)], 0.032, 8)
        box("Grate", 0, 7.081, 1.91, 0.433, 0.132, 1.11, 0.052)
        box("Ivory", 0, 7.008, 2.05, 0.345, 0.052, 0.75, 0.02)
        box("Lamp", 0, 6.982, 2.08, 0.288, 0.024, 0.625, 0.008)
    with node("StopPost"):
        cyl("Cement", 0, 0.086, 0, 0.233, 0.18, 18)
        cyl("Rail", 0, 1.36, 0, 0.048, 2.64, 12)
        for y in [0.2, 0.26, 1.83, 1.96, 2.08]:
            cyl("Paint", 0, y, 0, 0.051, 0.036, 12, c="1a6373")
        with pose((0, 2.45, 0), rx(pi / 2)):
            cyl("Paint", 0, 0, 0, 0.376, 0.101, 42, c="115861")
            cyl("Rail", 0, 0.054, 0, 0.331, 0.012, 42)
        box("Paint", 0, 2.48, 0.071, 0.342, 0.326, 0.031, 0.015, c="115861")
        box("Rail", 0, 2.526, 0.093, 0.288, 0.132, 0.016)
        for x in [-0.115, 0.115]:
            box("Paint", x, 2.308, 0.075, 0.062, 0.094, 0.034, c="115861")
            box("Rail", x, 2.385, 0.093, 0.046, 0.046, 0.013)
        box("Grate", 0, 1.324, 0.071, 0.512, 0.864, 0.092)
        panel("Rail", 0, 1.324, 0.121, 0.473, 0.825)
        for i in range(16):
            box(
                "Paint",
                0,
                1.705 - 0.048 * i,
                0.126,
                0.43,
                0.01 if i % 7 else 0.038,
                0.005,
                c="2d646a" if i % 7 else "cc633c",
            )
        for i in range(5):
            box("Zinc", -0.18 + 0.082 * i, 1.293, 0.127, 0.007, 0.711, 0.004)
    with node("Shelter"):
        for x in [-2.11, 2.11]:
            box("Zinc", x, 1.235, -0.589, 0.103, 2.47, 0.103)
            beam("Zinc", (x, 1.93, -0.589), (x, 2.551, 0.32), 0.061)
        with pose((0, 2.513, 0), rx(-0.079)):
            box("Grate", 0, 0, 0, 4.63, 0.093, 1.83)
            box("Metal", 0, 0.069, 0, 4.68, 0.068, 1.88, c="306166")
            for j in range(6):
                box("Zinc", -0.4 * 5 + j * 0.8, -0.059, 0, 0.054, 0.074, 1.82)
        for y in [0.52, 2.22]:
            box("Zinc", 0, y, -0.596, 4.19, 0.05, 0.05)
        panel("Glass", 0, 1.362, -0.594, 4.119, 1.7)
        box("Paint", 0, 1.13, -0.585, 4.16, 0.082, 0.02, c="427a77")
    with node("Recycle"):
        for x in [-0.85, 0.85]:
            for z in [-0.373, 0.373]:
                box("Grate", x, 0.58, z, 0.051, 1.16, 0.05)
        for j in range(3):
            x = (j - 1) * 0.59
            box("Paint", x, 0.438, 0, 0.53, 0.83, 0.657, 0.034, c=["678882", "8296a4", "abb89b"][j])
            box("Grate", x, 0.86, 0, 0.55, 0.073, 0.681, 0.023)
            panel("Rail", x, 0.655, 0.335, 0.32, 0.146)
            box("Black", x, 0.77, 0.341, 0.191, 0.038, 0.028)
        for y in [0.13, 0.934]:
            box("Zinc", 0, y, 0.392, 1.81, 0.05, 0.047)
        for i in range(23):
            box("Metal", -0.816 + i * 0.074, 0.521, 0.392, 0.009, 0.82, 0.009, c="899e9d")
        box("Zinc", 0, 1.177, 0, 1.924, 0.069, 1.046)
    with node("Drinks"):
        vending(0, 0)
        for m in range(3):
            for j in range(11):
                a = -0.48 + j * 0.096
                box("Rail", a, 1.588 - 0.268 * m, 0.494, 0.036, 0.046, 0.003)
                box("Paint", a, 1.583 - 0.268 * m, 0.497, 0.023, 0.009, 0.003, c="476684")
    with node("Cycle"):
        bicycle.mat = lambda m, *a, **kw: None if m in S.materials else mat(m, *a, **kw)
        bicycle.cycle()
        tube("Brushed", [(0.064, 0.324, -0.51), (0.207, 0.011, -0.6), (0.24, 0.011, -0.6)], 0.013)
    for key, m in list(S.objects):
        if key in ("Crank", "Front", "Back"):
            S.objects["Cycle", m].extend(S.objects.pop((key, m)))
    for x in [-80, -47, -21, 13.5, 32, 58.7, 85, 110, 144]:
        place("Streetlamp", x, 0.13, 8.04, pi)
    for s in [-1, 1]:
        for z in [18, 41, 68, 91]:
            place("Streetlamp", s * 4.86, 0.13, s * z, -s * pi / 2)
        for j in range(23):
            x = (13.17 + j * 2.61) * s
            if j % 6 != 3:
                place("Guard", x, 0.13, -7.72)
        for j in range(16):
            if j % 4 != 3:
                place("Guard", s * 4.48, 0.13, 14.12 + j * 2.61, pi / 2)
        for x in [11.7, 14.88, 22.15, 27.56, 39.68, 52.02, 62.4]:
            place("Bollard", s * x, 0.13, 7.92)
    for x in [-30.6, -24.6, -18.2, 27, 29.6, 38.36, 56.63, 61, 63.65, 70, 73, 76, 84, 89, 92, 104]:
        place("Guard", x, 0.13, 7.73)
    for x in [-39, -24.6, -11.8, 11.7, 26, 43.6, 57.11, 68.32, 89.4, 103]:
        place("Bench", x, 0.13, -10.41)
    place("Shelter", -34, 0.13, 8.77, pi)
    place("Bench", -34, 0.13, 8.89, pi)
    place("StopPost", -31.46, 0.13, 8.64, -pi * 0.65)
    place("Shelter", 49, 0.13, -8.83)
    place("Bench", 49, 0.13, -9.07)
    place("StopPost", 46.34, 0.13, -8.63, 0.7)
    for x, z, a in [
        (9.42, 11.62, pi),
        (42.24, 14.41, pi / 2),
        (49.88, 19.49, -pi / 2),
        (-13.56, 11.63, pi),
        (72, 11.53, pi),
    ]:
        place("Drinks", x, 0.13 if 40 < x < 51 else 0.121, z, a)
    for x, z, a in [
        (-17.7, 10.84, 1.63),
        (22.14, 10.67, 1.39),
        (32.9, 8.87, 1.38),
        (43.04, 18.52, 0.11),
        (42.37, 18.49, 0.14),
        (-12.19, -9.24, 1.92),
        (53.31, 10.94, 1.6),
        (55.28, 10.97, 1.42),
    ]:
        place("Cycle", x, 0.13 if z < 10.7 or 40 < x < 44 else 0.121, z, a)
    for x, z, a in [(49.66, 13.48, -pi / 2), (-7.18, 16, pi / 2), (7.14, 19.54, -pi / 2)]:
        place("Recycle", x, 0.13, z, a)


def electric():
    with node("Transformer"):
        pole(0, 0, True)
    with node("Utility"):
        pole(0, 0, False)

    def wire(a, b, r, drop):
        t = np.linspace(0, 1, 15)[:, None]
        tube("Black", V(a) * (1 - t) + V(b) * t - Y * (4 * drop * t * (1 - t)), r, 5, c=0.78, caps=False)

    def run(pts, angle):
        for j, (x, z) in enumerate(pts):
            place("Utility" if j % 3 == 1 else "Transformer", x, 0.13, z, angle)
            with node(tag(x, z) + "Wires" + str((x, z))):
                if j:
                    px, pz = pts[j - 1]
                    for y, d, r in [
                        (11.54, -1.136, 0.013),
                        (11.54, 0, 0.012),
                        (11.54, 1.136, 0.013),
                        (9.73, -0.815, 0.016),
                        (9.73, 0.815, 0.015),
                        (7.66, 0, 0.025),
                        (6.8, -0.427, 0.016),
                        (6.8, 0.427, 0.017),
                        (5.74, 0.17, 0.025),
                    ]:
                        offset = ry(angle) @ Z * d
                        wire(V([px, y, pz]) + offset, V([x, y, z]) + offset, r, 0.39 + y / 42)
                if angle == pi and -73 < x < 113:
                    for k in range(2):
                        wire((x, 6.83 + k * 0.09, z), (x + 1.44, 4.42 + k * 0.1, 12.69), 0.011, 0.53)

    run(
        [
            (x, 9.28)
            for x in [-141, -121, -96, -74, -50, -27, -11.36, 12.18, 30.54, 51.13, 73.92, 97, 120, 143, 163]
        ],
        pi,
    )
    run([(5.49, z) for z in [14.14, 34.2, 55.14, 75.26, 96.17, 116]], -pi / 2)
    run([(43.29, z) for z in [12.45, 31.91, 52.73, 71.66, 92.06, 113]], -pi / 2)


def signs():
    def post(h):
        cyl("Cement", 0, 0.095, 0, 0.124, 0.184, 14)
        cyl("Rail", 0, h * 0.5 + 0.11, 0, 0.04, h + 0.211, 14)
        for y in [-0.139, 0.139]:
            box("Zinc", 0, h + y, 0.045, 0.372, 0.028, 0.036)

    with node("NoParking"):
        post(2.5)
        with pose((0, 2.5, 0.074), rx(pi / 2)):
            for y, r, c in [
                (0, 0.323, "a9adad"),
                (0.012, 0.316, "eeeeec"),
                (0.018, 0.307, "c01b27"),
                (0.023, 0.25, "095398"),
            ]:
                cyl("Paint", 0, y, 0, r, 0.013, 48, c=c)
            with pose(r=ry(-pi / 4)):
                box("Paint", 0, 0.031, 0, 0.547, 0.008, 0.064, c="cc1a27")
    for x, z, a in [
        (-21.97, 7.86, 1.32),
        (22.62, 8.39, 1.43),
        (57.64, 7.94, 1.44),
        (19.61, -7.91, -1.63),
        (-17.22, -7.91, -1.65),
        (5.09, 16.86, 2.9),
    ]:
        place("NoParking", x, 0.13, z, a)
    with node("Near_AlleyMirror", (42.78, 0.13, 9.43), ry(0.36)):
        cyl("Paint", 0, 1.65, 0, 0.068, 3.3, 12, c="e06b22")
        for i in [-1, 1]:
            with pose((0.44 * i, 3.21, 0), ry(0.56 * i) @ rx(pi / 2 - 0.21)):
                cyl("Paint", 0, 0, 0, 0.407, 0.107, 44, c="e36114")
                ell("Nickel", 0, 0.052, 0, 0.38, 0.063, 0.38, 36, 12)
                box("Grate", -0.19 * i, -0.103, 0, 0.51, 0.091, 0.08)
    with node("Near_AlleyStop", (48.98, 0.13, 10.87)):
        post(2.51)
        for r, y, c in [(0.463, 0.069, "969793"), (0.456, 0.074, "ffffff"), (0.42, 0.079, "c21b20")]:
            p = [[r * sin(t), 2.51 - r * cos(t), y] for t in [0, tau / 3, 2 * tau / 3]]
            add("Paint", p, Z, [[0, 1, 2] if y > 0.07 else [2, 1, 0]], c=c)
        im = Image.new("RGB", (384, 128), "#c21b20")
        ImageDraw.Draw(im).text(
            (192, 60),
            "止まれ",
            anchor="mm",
            font=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 110),
            fill="white",
        )
        mat("StopSign", diff=pic("Stop sign", im))
        panel("StopSign", 0, 2.571, 0.082, 0.414, 0.138)


def shop_depth(w, d, f, k):
    # Recess just the ground-floor display from the earlier shop module.
    # All points are in world space at this point, front faces -Z.
    origin = S.p
    z = origin[2]
    wall = S.objects[S.name, "Plaster"][0][0]
    wall[wall[:, 2] < z + 0.49, 2] = z + 1.46
    # Return the upper wall all the way to the pilasters, including the roof reveal.
    box(
        "Plaster",
        0,
        3.72 + f * 1.505,
        -0.985,
        w - 0.007,
        3.01 * f + 0.132,
        0.964,
        c=blocks.plasters[(k + 2) % 7],
    )
    if 7 < origin[0] < 19 or 49 < origin[0] < 58 or -18 < origin[0] < 0:
        # Leave one clear bay for the pavement drinks machine.
        side = 1 if origin[0] > 0 else -1
        for m in ["OakDark", "Spray"]:
            seq = S.objects[S.name, m]
            seq[:] = [
                chunk
                for chunk in seq
                if not (
                    (side * (origin[0] - chunk[0][:, 0].mean()) > 1.9)
                    and (chunk[0][:, 2].mean() < z - 0.38)
                    and chunk[0][:, 1].mean() < 1.6
                )
            ]
    for (name, m), chunks in list(S.objects.items()):
        if name != S.name:
            continue
        for p, *rest in chunks:
            if m.startswith("Shop"):
                p[:, 2] += 1.404
            elif m == "Grate" and abs(np.ptp(p[:, 1]) - 2.65) < 0.003:
                p[:, 2] += 1.408
    r = Random(589 + k)
    n = round((w - 1) / 1.2)
    b = (w - 0.92) / n
    box("OakDark", 0, 0.041, -0.894, w - 0.71, 0.12, 1.25)
    box("Plaster", 0, 2.71, -0.79, w - 0.68, 0.12, 1.43, c="f8e7cf")
    box("Plaster", 0, 3.24, -0.87, w, 1.08, 1.26, c="d2cabe")
    for s in (-1, 1):
        box("Plaster", s * (w / 2 - 0.149), 1.381, -0.948, 0.294, 2.76, 1.1, c="ccbfae")
    for j in range(n):
        a = (j - (n - 1) * 0.5) * b
        door = j in [n // 2, n // 2 - 1]
        panel("Glass", a, 1.38, 0.016, b - 0.025, 2.51)
        box("Grate", a + b / 2, 1.38, -0.02, 0.051, 2.64, 0.12)
        box("Iron", a, 0.17, 0.008, b, 0.12, 0.064)
        if door:
            box("Iron", a, 2.57, -0.022, b, 0.16, 0.125)
            for l in range(7):
                box("Rail", a - 0.36 + 0.12 * l, 1.094, 0.024, 0.024, 0.024, 0.007)
            continue
        if k in (1, 6, 0):
            box("OakDark", a, 0.465, -0.598, b - 0.018, 0.745, 0.668)
            for row in range(3):
                y = 0.87 + 0.241 * row
                box("Ivory", a, y, -0.632, b - 0.019, 0.024, 0.654)
                box("Trim", a, y - 0.021, -0.301, b - 0.011, 0.051, 0.048)
                for t in range(4):
                    dx = (t - 1.5) * b * 0.236
                    glaze = r.choice(["c67e43", "e7bc86", "983e34", "f1d9ac", "a1573b", "ffefce"])
                    if k == 1:
                        cyl("Paint", a + dx, y + 0.081, -0.554, 0.103, 0.134, 12, c=glaze)
                        cyl("Rail", a + dx, y + 0.145, -0.554, 0.104, 0.021, 12)
                        for q in range(3):
                            ell(
                                "Paint",
                                a + dx + 0.06 * cos(2.1 * q),
                                y + 0.166,
                                -0.554 + 0.06 * sin(2.1 * q),
                                0.021,
                                0.025,
                                0.021,
                                6,
                                3,
                                c="ad2131",
                            )
                    else:
                        box("Paint", a + dx, y + 0.099, -0.553, 0.145, 0.18, 0.139, c=glaze)
                        box("Rail", a + dx, y + 0.118, -0.482, 0.081, 0.043, 0.005)
                    box("Rail", a + dx, y + 0.038, -0.334, 0.093, 0.051, 0.005)
            for t in [-1, 1]:
                box("Grate", a + t * (b * 0.5 - 0.034), 0.831, -0.363, 0.028, 1.43, 0.033)
            box("Trim", a, 1.548, -0.602, b - 0.005, 0.053, 0.629)
            box("Lamp", a, 1.514, -0.413, b * 0.85, 0.011, 0.021)
        else:
            box("Trim", a, 0.872, -0.66, b - 0.03, 0.108, 0.8)
            for t in [-1, 1]:
                box("Iron", a + t * b * 0.33, 0.435, -0.62, 0.074, 0.864, 0.073)
                cyl("Ivory", a + t * b * 0.23, 0.981, -0.646, 0.112, 0.11, 12)
                box("OakDark", a + t * b * 0.25, 0.764, -1.089, 0.374, 0.78, 0.087)
            if k in (2, 5):
                for t in range(5):
                    box(
                        "Paint",
                        a + (t - 2) * 0.19,
                        1.93,
                        -0.124,
                        0.177,
                        0.414,
                        0.009,
                        c="81382b" if k == 5 else "28393c",
                    )
        cyl("Iron", a, 2.395, -0.7, 0.009, 0.55, 6)
        lathe(
            "Paint",
            a,
            2.076,
            -0.7,
            [(0.158, 0), (0.128, 0.094), (0.043, 0.168), (0.012, 0.168)],
            16,
            c="946340",
        )
        ell("Lamp", a, 2.074, -0.7, 0.108, 0.055, 0.108, 10, 5)
    # End walls get separate entrances, ventilation grilles, lintels and signs.
    s = (
        1
        if 7 < origin[0] < 19 or 49 < origin[0] < 58
        else -1
        if 30 < origin[0] < 41 or -18 < origin[0] < 0
        else 0
    )
    if not s:
        # Blinds and sunshades on the apartment end walls visible above shorter neighbours.
        for side in [-1, 1]:
            with pose((side * w / 2, 0, -d / 2), ry(side * pi / 2)):
                for j in range(1, f + 1):
                    for a in [-1.74, 1.74]:
                        y = 2.1 + 3 * j
                        box("Metal", a, y - 0.779, 0.112, 2.26, 0.091, 0.23, c="a5a199")
                        box("Grate", a, y + 0.79, 0.147, 2.32, 0.078, 0.312)
                        for l in range(r.randrange(1, 13)):
                            box("Zinc", a + 0.497, y + 0.585 - l * 0.089, 0.08, 0.95, 0.067, 0.019)
        return
    with pose((s * w / 2, 0, -d / 2), ry(s * pi / 2)):
        box("Cement", 0, 0.212, 0.076, d - 0.16, 0.423, 0.15, c=0.66)
        for j in range(1, f + 1):
            y = 2.1 + 3 * j
            for side in [-1, 1]:
                a = 1.74 * side
                box("Rail", a, y - 0.766, 0.123, 2.27, 0.095, 0.24)
                box("Grate", a, y + 0.763, 0.123, 2.28, 0.069, 0.224)
                for l in range(r.randrange(3, 12)):
                    box("Zinc", a + 0.497 * side, y + 0.585 - l * 0.089, 0.08, 0.948, 0.07, 0.013, c=1.1)
                if j % 2 == 1:
                    tube(
                        "Grate",
                        [
                            (a - 0.981, y - 0.743, 0.21),
                            (a - 0.981, y - 0.408, 0.21),
                            (a + 0.981, y - 0.408, 0.21),
                            (a + 0.981, y - 0.743, 0.21),
                        ],
                        0.021,
                        6,
                    )
                    for l in range(12):
                        box("Zinc", a - 0.88 + 0.16 * l, y - 0.581, 0.21, 0.019, 0.327, 0.019)
        box("Iron", -0.88, 1.228, 0.094, 1.371, 2.44, 0.207)
        box("Metal", -0.88, 1.158, 0.201, 1.213, 2.26, 0.066, c="655f56")
        box("Tint", -0.88, 1.633, 0.242, 0.91, 0.716, 0.016)
        box("Metal", -0.452, 1.038, 0.283, 0.033, 0.364, 0.083)
        for l in range(8):
            box("Grate", -0.868, 0.248 + 0.045 * l, 0.242, 0.81, 0.026, 0.022)
        box("Cement", -0.88, 0.096, 0.341, 1.604, 0.192, 0.71)
        box("Grate", -0.88, 2.51, 0.432, 1.866, 0.096, 0.893)
        box("Lamp", -0.88, 2.459, 0.373, 0.542, 0.026, 0.131)
        box("Grate", 1.126, 1.97, 0.062, 1.722, 1.162, 0.129)
        for i in range(15):
            box("Zinc", 1.126, 1.463 + i * 0.074, 0.159, 1.65, 0.04, 0.091)
        for i in range(2):
            box("Ivory", 1.05 + i * 0.61, 0.915, 0.093, 0.49, 0.36, 0.224)
            tube("Zinc", [(1.05 + i * 0.61, 0.818, 0.09), (1.05 + i * 0.61, 0.066, 0.09)], 0.033, 6)
        box("Trim", 0, 3.363, 0.068, 4.37, 0.768, 0.172)
        panel("Fascia" + str(k % 6), 0, 3.363, 0.159, 4.22, 0.66)


def edge_detail():
    from plants import blade

    with node("Border"):
        for i in range(36):
            p = V([U(-1.53, 1.53), 0, U(-0.168, 0.168)])
            for j in range(7):
                blade(
                    p,
                    j * 2.4,
                    U(0.082, 0.181),
                    U(0.012, 0.024),
                    U(0.25, 0.46),
                    U(0.115, 0.255),
                    rng.choice(["547731", "637b24", "406724", "75963b"]),
                )
        for i in range(9):
            x = U(-1.4, 1.4)
            for j in range(5):
                p = V([x + U(-0.11, 0.11), U(0.157, 0.258), U(-0.107, 0.107)])
                tube("Stem", [p - Y * 0.21, p], 0.003, 4)
                for l in range(6):
                    u = V([cos(l * 1.047), 0.3, sin(l * 1.047)])
                    v = np.cross(u, Y)
                    add(
                        "Petal",
                        [p, p + 0.019 * u + 0.011 * v, p + 0.033 * u, p + 0.019 * u - 0.011 * v],
                        Y,
                        [[0, 1, 2], [0, 2, 3]],
                        c=["f4ebcb", "ed8e37", "d2aeef"][i % 3],
                    )
    for s in [-1, 1]:
        for j in range(6):
            place("Border", 8.65 * s, 0.13, -12.5 - j * 3.11, pi / 2)
    for x in [-19, -16, -13, -10, 10, 13, 16, 21, 24, 29, 32, 36, 39, 43, 46, 53, 56, 62, 65, 69, 72, 75]:
        place("Border", x, 0.13, -11.12)
    with node("Underplanting"):
        for i in range(15):
            p = V([U(-0.135, 0.135), 0, U(-0.105, 0.105)])
            for j in range(5):
                blade(
                    p,
                    j * 2.4,
                    0.087,
                    U(0.017, 0.033),
                    U(0.176, 0.23),
                    U(0.068, 0.119),
                    rng.choice(["486324", "718b35", "3b6e2d"]),
                )
    for i in range(12):
        for j in range(3):
            place("Underplanting", 16.38 + i * 0.404, 0.518, 8.49 + j * 0.262, U(0, tau))
    with node("ParkLamp"):
        cyl("Grate", 0, 1.608, 0, 0.055, 3.216, 10)
        cyl("Iron", 0, 0.136, 0, 0.084, 0.269, 10)
        cyl("Grate", 0, 3.14, 0, 0.179, 0.084, 14)
        cyl("Ivory", 0, 3.302, 0, 0.138, 0.267, 16)
        lathe("Grate", 0, 3.439, 0, [(0.286, 0), (0.277, 0.065), (0.061, 0.148), (0, 0.164)], 18)
    for x in [-40, -25, -9.5, 14, 33, 58, 79, 106]:
        place("ParkLamp", x, 0.13, -16.36)
    with node("Near_ParkEdge"):
        for a, b in [(-84, -8.3), (8.3, 139)]:
            box("Cement", (a + b) * 0.5, 0.134, -10.773, b - a, 0.089, 0.123, c=0.73)
            box("Cement", (a + b) * 0.5, 0.134, -16.664, b - a, 0.065, 0.129, c=0.72)
        for x in [-8.375, 8.375]:
            box("Cement", x, 0.146, -22.7, 0.124, 0.104, 23.65, c=0.74)


def roofs_and_homes():
    # Narrow houses with gabled roofs, timber screens, balconies and street gates.
    for k in range(4):
        with node("House" + str(k)):
            w = 7.81
            skin = blocks.plasters[k]
            box("Plaster", 0, 3.11, -3.84, w, 6.22, 7.7, c=skin, step=2.1)
            box("Cement", 0, 0.27, -3.84, w + 0.088, 0.54, 7.81, c=0.82)
            for s in [-1, 1]:
                with pose((0, 6.849, -3.84 + 2.087 * s), rx(s * 0.312)):
                    box("Roof", 0, 0, 0, 8.54, 0.233, 4.43)
                    box("Trim", 0, -0.132, 0, 8.47, 0.106, 4.38)
                a = w * 0.5 * s
                p = V([[a, 6.22, 0], [a, 7.44, -3.84], [a, 6.22, -7.68]])
                add("Plaster", p, X * s, [[2, 1, 0] if s > 0 else [0, 1, 2]], uv=p[:, [2, 1]] / 2.4, c=skin)
                tube(
                    "Zinc",
                    [(3.61 * s, 0, 0.069), (3.61 * s, 5.62, 0.069), (3.61 * s, 6.03, 0.386)],
                    0.057,
                    7,
                )
                for y in [1.71, 4.76]:
                    for x in [-2.15, 0.17, 2.33] if s == 1 else []:
                        if y < 2 and x == 0.17:
                            continue
                        box("Grate", x, y, 0.076, 1.74, 1.583, 0.172)
                        box("Tint", x, y, 0.162, 1.616, 1.47, 0.044, c=0.91)
                        box("Zinc", x, y, 0.19, 0.056, 1.49, 0.032)
                        box("Iron", x, y + 0.865, 0.209, 1.85, 0.078, 0.482)
                    with pose((a, y, -3.84), ry(s * pi / 2)):
                        for x in [-1.92, 1.92]:
                            box("Trim", x, 0, 0.049, 1.72, 1.21, 0.12)
                            box("Tint", x, 0, 0.107, 1.62, 1.104, 0.02)
                            box("Rail", x, 0, 0.133, 0.044, 1.11, 0.043)
            box("Grate", 0, 7.577, -3.84, 8.54, 0.2, 0.24)
            box("OakDark", 0, 1.34, 0.106, 1.39, 2.68, 0.27)
            box("Metal", 0.481, 1.22, 0.265, 0.038, 0.68, 0.07)
            box("Cement", 0, 0.109, 0.553, 1.91, 0.217, 1.24)
            box("Iron", 0, 2.763, 0.485, 2.22, 0.108, 1.14)
            box("Plaster", 0, 3.949, 0.894, 6.859, 1.017, 0.114, c=blocks.plasters[k + 2])
            box("Cement", 0, 3.436, 0.536, 6.912, 0.143, 1.06)
            box("Iron", 0, 4.51, 0.907, 6.936, 0.061, 0.149)
            for s in [-1, 1]:
                box("Block", s * 2.53, 0.514, 1.362, 2.72, 1.02, 0.162, step=0.63)
                box("Cement", s * 2.53, 1.057, 1.362, 2.784, 0.079, 0.228)
                for j in range(13):
                    box("Trim", s * (1.266 + j * 0.205), 1.367, 1.362, 0.134, 0.588, 0.081)
                hedge(s * 2.5, 0, 0.673, 2, 0.54, 1.31, k * 3 + s)
            ac(0.67, 3.867, 0.421)
    for s in [-1, 1]:
        for j in range(10):
            z = 37.7 + j * 9.08
            place("House" + str((j + s) % 4), 46 + s * 4.97, 0.121, z, -s * pi / 2)


if __name__ == "__main__":
    for fn in [
        materials,
        road,
        footways,
        garden,
        district,
        furniture,
        electric,
        signs,
        edge_detail,
        roofs_and_homes,
    ]:
        print(fn.__name__, flush=True)
        fn()
    build_scene(32)
