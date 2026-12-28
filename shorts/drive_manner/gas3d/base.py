"""DM017. Author in metres (+Y up) and serialize Blender meshes using town3d."""

import sys, tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
out = here / "out"
out.mkdir(exist_ok=True)
sys.dont_write_bytecode = True
sys.path.insert(0, str(here.parent / "oneway3d"))
import bpy
from geometry import palette
from common import *
from PIL import ImageFont, ImageDraw
from plants import tree, hedge, branch_atlas
from street import vending
from pavement import cover
from math import radians as rad

U = Random(1705).uniform
navy = "103c4c"
teal = "00777b"
gold = "ffb620"
ink = "15202b"
white = "fbfaf4"
red = "da1527"
green = "008557"
blue = "004392"
fuels = [("レギュラー", red), ("ハイオク", "ffbd00"), ("軽油", green)]


def init():
    palette()
    mat("Glass", "b3d0db", 0.105, 0.25, alpha=0.21, both=True)
    mat("Enamel", "ffffff", 0.265, 0.24, coat=0.56)
    mat("Steel", "cdd2d4", 0.26, 0.83)
    mat("Plastic", "ffffff", 0.49, 0.03)
    mat("Bulb", "fff7ea", 0.23, em="fffbeb", glow=2)
    mat("Amber", "ff920b", 0.29, 0.18, em="ff8603", glow=1.7)
    mat("Lens", "111820", 0.26, 0.18)
    mat("Signal", "38d6b0", 0.23, 0.12, em="1ceeab")
    for m in ("Label", "Screen"):
        mat(
            m,
            rough=0.42 if m == "Label" else 0.28,
            diff="Label",
            em="ffffff" if m == "Screen" else None,
            glow=0.52,
            ao=0.45,
        )
    mat("Lettering", rough=0.43, diff="Label", alpha=0.999, ao=0.13)
    cv2.setNumThreads(1)


@lru_cache(None)
def font(h, bold="Bold"):
    return ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-" + bold + ".ttc", int(h), index=0)


def text(im, s, x, y, h, color=white, w=None, b="Bold"):
    f = font(h, b)
    l, t, r, d = f.getbbox(s)
    a = Image.new("L", (max(1, r - l + 4), max(1, d - t + 4)))
    ImageDraw.Draw(a).text((2 - l, 2 - t), s, font=f, fill=255)
    if w and a.width > w:
        a = a.resize((int(w), a.height), Image.Resampling.LANCZOS)
    im.paste(
        "#" + color,
        (
            round(x - a.width / 2),
            round(y - a.height / 2),
            round(x - a.width / 2) + a.width,
            round(y - a.height / 2) + a.height,
        ),
        a,
    )


def label(s, bg=navy, fg=white, h=86, w=None, b="Black"):
    w = w or max(h, int(h * (font(100, b).getlength(s) / 125 + 0.25)))
    a = Image.new("RGB", (w, h), "#" + bg)
    text(a, s, w / 2, h / 2, h * 0.79, fg, w * 0.947, b)
    return a


images = {}


def sticker(im, x, y, z, w, h, shiny=False, cut=False):
    m = "Screen" if shiny else "Label"
    if isinstance(im, str):
        im = label(im)
    if cut:
        m = "Lettering"
        a = np.array(im, dtype=float)
        mask = np.max(abs(a - a[0, 0]), 2)
        im = Image.fromarray(
            np.uint8(
                np.dstack(
                    [
                        np.broadcast_to(a.reshape(-1, 3)[mask.argmax()], a.shape),
                        mask * 255 / max(mask.max(), 1),
                    ]
                )
            )
        )
    else:
        im = im.convert("RGBA")
    k = (im.size, hashlib.sha256(im.tobytes()).digest())
    if k not in images:
        images[k] = (im, [])
    panel(m, x, y, z, w, h, uv=V([[0, 1], [1, 1], [1, 0], [0, 0]]))
    images[k][1].append(S.objects[S.name, m][-1][3])


def pack():
    if not images:
        return
    atlas = np.zeros((2048, 2048, 4), np.uint8)
    x = y = height = 0
    for im, refs in sorted(images.values(), key=lambda pair: -pair[0].height):
        w, h = im.size
        if x + w + 10 > 2048:
            x = 0
            y += height + 10
            height = 0
        assert y + h + 10 <= 2048, (w, h, y)
        atlas[y : y + h + 10, x : x + w + 10] = np.pad(np.asarray(im), ((5, 5), (5, 5), (0, 0)), mode="edge")
        for uv in refs:
            uv[:] = (uv * [w - 1, h - 1] + [x + 5.5, y + 5.5]) / 2048
        x += w + 10
        height = max(height, h)
    print("atlas height", y + height + 10)
    pic("Label", atlas, png=True)


def disk(m, x, y, z, r, d, n=32, c=1, b=0):
    with pose((x, y, z), rx(pi / 2)):
        cyl(m, 0, 0, 0, r, d, n, c, b)


def rim(m, x, y, z, r, t, n=48, k=7, c=1):
    with pose((x, y, z), rx(pi / 2)):
        torus(m, 0, 0, 0, r, t, n, k, c)


def screw(x, y, z, r=0.005):
    disk("Steel", x, y, z, r, r * 0.42, 10)
    with pose((x, y, z + r * 0.22), rz(U(-1, 1))):
        for w, h in [(1.2, 0.19), (0.19, 1.2)]:
            panel("Iron", 0, 0, 0, r * w, r * h)


def curve(m, pts, r, n=10, c=1, k=4):
    tube(m, smooth_profile(pts, k), r, n, c)


def rounded(m, x, y, z, w, h, d, r, c=1, edge=0.004, n=8):
    # Rolled, radiused rectangle with upright walls. No shared normals on the caps.
    def loop(a, b):
        return V(
            [
                (x + sx * (w / 2 - r) + (r - a) * cos(t), y + b, z + sz * (d / 2 - r) - (r - a) * sin(t))
                for j, (sx, sz) in enumerate([(1, -1), (-1, -1), (-1, 1), (1, 1)])
                for t in np.linspace(j * pi / 2, (j + 1) * pi / 2, n + 1)
            ]
        )

    e = min(h * 0.45, edge, r * 0.84)
    p = [
        loop(a, b)
        for a, b in [
            (e, -h / 2),
            (0.27 * e, -h / 2 + 0.27 * e),
            (0, -h / 2 + e),
            (0, h / 2 - e),
            (0.27 * e, h / 2 - 0.27 * e),
            (e, h / 2),
        ]
    ]
    surface(m, [np.vstack([s, s[0]]) for s in p], loop=True, c=c)
    for a, sign in [(p[0], -1), (p[-1], 1)]:
        f = [[0, j, j + 1] for j in range(1, len(a) - 1)]
        add(m, a, Y * sign, f if sign == 1 else np.flip(f, 1), c=c)


def shadow_material():
    v, u = np.mgrid[-1:1:128j, -1:1:128j]
    mask = np.clip(1 - (u * u + v * v), 0, 1) ** 1.65
    mat(
        "Contact",
        "0c0c10",
        rough=1,
        diff=pic("Falloff", np.uint8(np.dstack([np.full((128, 128, 3), 255), mask * 193])), png=True),
        alpha=0.86,
        unlit=True,
        ao=0,
        cast=False,
    )


copies = defaultdict(list)


def place(name, x, y, z, yaw=0, s=1):
    copies[name].append((x, y, z, yaw, s))


def save_asset(name, samples=24):
    pack()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 1
    groups = defaultdict(dict)
    for (key, m), chunks in S.objects.items():
        groups[key][m] = flatten(chunks)
        chunks.clear()
    S.objects.clear()
    bake = {}
    for i, (key, g) in enumerate(groups.items()):
        if key.startswith("Far") or key == "Price175":
            continue
        # Separate loose objects while preserving the occlusion of their moving parts.
        root = key
        while S.parents.get(root, "World") != "World":
            root = S.parents[root]
        off = (list(groups).index(root) + 1) * 50 if root in copies or name == "props" else 0
        for m, (p, n, f, u, c, u2) in g.items():
            bake[key, m] = (p + np.array([0, off, 0], "f"), n, f, u, c, u2)
    print("bake", name, sum(len(v[2]) for v in bake.values()), flush=True)
    if samples:
        occlusion(bake, samples)
    bake.clear()
    # Keep station placement data and the moving pivots in Blender's right handed frame.
    objects = {}
    for key, g in groups.items():
        mesh = bpy.data.meshes.new(key)
        pts = []
        faces = []
        slots = []
        count = 0
        pivot = S.pivots.get(key, V([0, 0, 0]))
        for j, (m, (p, n, f, u, c, u2)) in enumerate(g.items()):
            pts.append(p)
            faces.append(f + count)
            slots.append(np.full(len(f), j, "i"))
            count += len(p)
            mesh.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        xyz = (np.concatenate(pts) - pivot).astype("f")[:, [0, 2, 1]]
        xyz[:, 1] *= -1
        fs = np.concatenate(faces)
        mesh.vertices.add(count)
        mesh.vertices.foreach_set("co", xyz.ravel())
        mesh.loops.add(fs.size)
        mesh.loops.foreach_set("vertex_index", fs.ravel())
        mesh.polygons.add(len(fs))
        mesh.polygons.foreach_set("loop_start", np.arange(0, fs.size, 3, dtype="i"))
        mesh.polygons.foreach_set("material_index", np.concatenate(slots))
        attrs = []
        for field, idx in [("normal_dm", 1), ("uv_dm", 3), ("color_dm", 4)]:
            dim = 2 if idx == 3 else 3
            layer = mesh.attributes.new(field, "FLOAT2" if dim == 2 else "FLOAT_VECTOR", "POINT")
            layer.data.foreach_set("vector", np.concatenate([v[idx] for v in g.values()]).ravel())
        mesh.update(calc_edges=True)
        if mesh.validate(verbose=False):
            raise ValueError(key)
        for field, dim in [("normal_dm", 3), ("uv_dm", 2), ("color_dm", 3)]:
            a = np.empty((count, dim), "f")
            mesh.attributes[field].data.foreach_get("vector", a.ravel())
            attrs.append(a)
        mesh.vertices.foreach_get("co", xyz.ravel())
        mesh.loops.foreach_get("vertex_index", fs.ravel())
        xyz[:, 1] *= -1
        coords = xyz[:, [0, 2, 1]] + pivot
        a = b = 0
        for m, (p, n, f, u, c, u2) in g.items():
            sl = slice(a, a + len(p))
            S.objects[key, m].append(
                (coords[sl], attrs[0][sl], fs[b : b + len(f)] - a, attrs[1][sl], attrs[2][sl], None)
            )
            a += len(p)
            b += len(f)
        g.clear()
        objects[key] = []
        for i, (x, y, z, theta, s) in enumerate(copies.get(key, [(*pivot, 0, 1)])):
            ob = bpy.data.objects.new(key + ("_" + str(i) if i else ""), mesh)
            scene.collection.objects.link(ob)
            ob.location = (x, -z, y)
            ob.rotation_euler.z = theta
            ob.scale = (s,) * 3
            objects[key].append(ob)
    for key, obs in objects.items():
        parent = S.parents.get(key)
        if parent in objects:
            for ob in obs:
                ob.parent = objects[parent][0]
                ob.location -= ob.parent.location
    bpy.context.view_layer.update()
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        path = Path(tmp) / (name + ".glb")
        with redirect_stdout(StringIO()):
            export(path)
        data = path.read_bytes()
        end = 20 + int.from_bytes(data[12:16], "little")
        doc = json.loads(data[20:end])
        doc["asset"]["generator"] = "DM017 / Blender " + bpy.app.version_string + " + town3d"
        nodes = doc["nodes"]
        root = next(d for d in nodes if d["name"] == "World")
        for d in list(nodes):
            if d["name"] not in copies:
                continue
            for i, ob in enumerate(objects[d["name"]]):
                dest = d if not i else dict(name=ob.name, mesh=d["mesh"])
                x, z, y = ob.location
                q = ob.rotation_euler.to_quaternion()
                dest.update(translation=[x, y, -z], rotation=[q.x, q.z, -q.y, q.w], scale=list(ob.scale))
                if i:
                    root["children"].append(len(nodes))
                    nodes.append(dest)
        tris = [
            sum(doc["accessors"][p["indices"]]["count"] // 3 for p in m["primitives"]) for m in doc["meshes"]
        ]
        total = sum(tris[d["mesh"]] for d in nodes if "mesh" in d)
        j = json.dumps(doc, separators=(",", ":")).encode()
        j += b" " * (-len(j) % 4)
        size = 20 + len(j) + len(data) - end
        print(
            name,
            total,
            "tri",
            size,
            "bytes",
            len(doc["materials"]),
            "materials",
            len(nodes),
            "nodes",
            flush=True,
        )
        assert total <= {"station": 1500000, "rescue": 250000}.get(name, 1500000)
        assert size <= (45000000 if name == "station" else 15000000) and len(doc["materials"]) <= 60
        path.write_bytes(struct.pack("<4sIIII", b"glTF", 2, size, len(j), 0x4E4F534A) + j + data[end:])
        path.replace(out / path.name)


def fuel_icon(m, x, y, z, s):
    with pose((x, y, z), scale=s):
        for u, v, w, h in [
            (-0.199, 0.37, 0.598, 0.126),
            (-0.199, -0.19, 0.598, 0.547),
            (-0.432, 0.18, 0.132, 0.469),
            (0.039, 0.18, 0.122, 0.469),
            (-0.193, -0.478, 0.778, 0.097),
        ]:
            box(m, u, v, 0, w, h, 0.033, 0.012)
        curve(
            m,
            [
                (0.089, 0.06, 0),
                (0.208, 0.02, 0),
                (0.22, -0.228, 0),
                (0.312, -0.299, 0),
                (0.404, -0.253, 0),
                (0.405, 0.174, 0),
                (0.219, 0.391, 0),
            ],
            0.045,
            9,
            k=5,
        )
        disk(m, 0.388, 0.155, 0, 0.094, 0.047, 16)


def nozzle(col):
    # Grip origin. Local +Y points towards the spout, hose exits at -Y.
    tube("Steel", [(0, 0.11, 0), (0, 0.139, -0.028), (0, 0.164, -0.071), (0, 0.188, -0.177)], 0.012, 18)
    for j in range(8):
        with pose((0, 0.165 + 0.0016 * j, -0.076 - 0.007 * j), rx(-1.35)):
            torus("Steel", 0, 0, 0, 0.012, 0.0016, 16, 5)
    with pose((0, 0.155, -0.054), rx(-1.05)):
        lathe(
            "Rubber",
            0,
            0,
            0,
            [(0.02, -0.02), (0.044, -0.007), (0.05, 0.006), (0.048, 0.011), (0.018, 0.003)],
            28,
        )
    box("Plastic", 0, 0.094, -0.004, 0.079, 0.128, 0.091, 0.034, c=col)
    box("Plastic", 0, 0.113, -0.028, 0.081, 0.084, 0.089, 0.03, c=col)
    cyl("Rubber", 0, 0.001, 0.012, 0.026, 0.137, 16, b=0.006)
    for y in np.linspace(-0.053, 0.04, 8):
        torus("Rubber", 0, y, 0.012, 0.0254, 0.0019, 16, 5, c=0.55)
    curve(
        "Plastic",
        [(0, -0.07, 0.01), (0, -0.058, -0.046), (0, -0.02, -0.078), (0, 0.057, -0.074), (0, 0.077, -0.024)],
        0.012,
        10,
        col,
    )
    beam("Steel", (0, 0.062, -0.041), (0, -0.037, -0.024), 0.012, 0.018, 0.004)
    for y, r, h, m in [
        (-0.075, 0.028, 0.036, "Plastic"),
        (-0.103, 0.021, 0.031, "Steel"),
        (-0.129, 0.025, 0.027, "Rubber"),
    ]:
        cyl(m, 0, y, 0.012, r, h, 12, col if m == "Plastic" else 1, b=0.003)
    disk("Steel", 0, 0.113, 0.041, 0.016, 0.006, 16)
    screw(0, 0.113, 0.045, 0.01)
