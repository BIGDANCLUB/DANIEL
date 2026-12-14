"""Small, metre-based parametric mesh builder. Positive Y is up, +Z faces the street."""

import math, json, struct, sys, time, os, hashlib
from math import sin, cos, tan, pi, tau, sqrt, atan2, exp, radians
from random import Random
from pathlib import Path
from contextlib import contextmanager
from collections import defaultdict
from functools import lru_cache
import numpy as np

V = lambda x: np.asarray(x, dtype=float)
X, Y, Z = np.eye(3)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def rx(t):
    c, s = cos(t), sin(t)
    return V([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(t):
    c, s = cos(t), sin(t)
    return V([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rz(t):
    c, s = cos(t), sin(t)
    return V([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def rgb(h):
    if not isinstance(h, str):
        return V(h)
    a = np.frombuffer(bytes.fromhex(h.removeprefix("#")), np.uint8).astype(float) / 255.0
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def clr(v):
    return rgb(v) if isinstance(v, str) else v


def mix(a, b, t):
    return (1 - t) * a + t * b


class Stage:
    def __init__(self):
        self.reset()

    def reset(self):
        self.p = V([0, 0, 0])
        self.R = np.eye(3)
        self.name = "World"
        self.lights = []
        self.objects = defaultdict(list)
        self.pivots = {}
        self.parents = {}
        self.materials = {}
        self.maps = {}
        self.ambient = {}
        self.bind = {}
        self.casts = {}
        self.tiles = {}


S = Stage()


@contextmanager
def pose(p=(0, 0, 0), r=None, scale=1):
    prev = (S.p, S.R)
    S.p = S.p + S.R @ p
    if r is not None:
        S.R = S.R @ r
    S.R = S.R * scale
    try:
        yield
    finally:
        S.p, S.R = prev


@contextmanager
def node(name, p=(0, 0, 0), r=None, scale=1):
    old = S.name
    S.name = name
    with pose(p, r, scale):
        S.pivots[name] = S.p
        S.parents[name] = old
        try:
            yield
        finally:
            S.name = old


def texture(key, data):
    S.maps[key] = data
    return key


def mat(
    name,
    base="ffffff",
    rough=0.6,
    metal=0,
    diff=None,
    nor=None,
    arm=None,
    tile=1,
    strength=1,
    alpha=1,
    cut=0,
    em=None,
    glow=1,
    coat=0,
    cr=0.17,
    both=False,
    ao=1,
    cast=True,
    unlit=False,
    second=False,
):
    assert name not in S.materials, name
    pbr = {"baseColorFactor": [*rgb(base), alpha], "metallicFactor": metal, "roughnessFactor": rough}
    m = {"name": name, "pbrMetallicRoughness": pbr}
    if both:
        m["doubleSided"] = True
    if alpha < 1:
        m["alphaMode"] = "BLEND"
    if cut:
        m.update(alphaMode="MASK", alphaCutoff=cut)
    refs = []

    def link(target, key, id, slot=0, **kw):
        if id:
            a = {**kw}
            if slot:
                a["texCoord"] = slot
            target[key] = a
            refs.append((a, id))

    link(pbr, "baseColorTexture", diff)
    link(m, "normalTexture", nor, int(second), scale=strength)
    link(pbr, "metallicRoughnessTexture", arm, int(second))
    link(m, "occlusionTexture", arm, int(second), strength=0.77)
    if em:
        m["emissiveFactor"] = list(rgb(em))
        if diff:
            link(m, "emissiveTexture", diff)
        if glow != 1:
            m.setdefault("extensions", {})["KHR_materials_emissive_strength"] = {"emissiveStrength": glow}
    if coat:
        m.setdefault("extensions", {})["KHR_materials_clearcoat"] = {
            "clearcoatFactor": coat,
            "clearcoatRoughnessFactor": cr,
        }
    if unlit:
        m.setdefault("extensions", {})["KHR_materials_unlit"] = {}
    S.bind[name] = refs
    S.materials[name] = m
    S.ambient[name] = ao
    S.casts[name] = cast and alpha == 1 and not cut and not unlit
    S.tiles[name] = tile
    return name


def add(m, p, n, f, uv=None, c=1, uv2=None):
    p = np.asarray(p, dtype=float).reshape(-1, 3)
    n = np.broadcast_to(np.asarray(n).reshape(-1, 3), p.shape)
    f = np.asarray(f).reshape(-1, 3)
    assert m in S.materials, m
    p = p @ S.R.T + S.p
    n = n @ S.R.T
    if uv is None:
        uv = p[:, [0, 2]] / S.tiles[m]
    c = np.broadcast_to(clr(c), p.shape)
    S.objects[S.name, m].append((p, n, f, np.asarray(uv).reshape(-1, 2), c, uv2))


@lru_cache(None)
def gridfaces(n, w, reverse=False):
    a = np.arange(n * w, dtype=np.int32).reshape(n, w)[:-1, :-1].ravel()[:, None]
    f = (a + np.array([0, 1, w + 1, 0, w + 1, w])).reshape(-1, 3)
    return f[:, ::-1] if reverse else f


def surface(m, p, uv=None, c=1, rev=False, norm=None, loop=False, uv2=None):
    p = V(p)
    h, w = p.shape[:2]
    if norm is None:
        a, b = np.gradient(p, axis=(0, 1))
        if loop:
            b[:, 0] = b[:, -1] = (p[:, 1] - p[:, -2]) * 0.5
        norm = np.cross(b, a)
        if rev:
            norm = -norm
    if uv is None:
        u = np.cumsum(np.r_[0, np.linalg.norm(np.diff(p, axis=1), axis=-1).mean(0)])
        v = np.cumsum(np.r_[0, np.linalg.norm(np.diff(p, axis=0), axis=-1).mean(1)])
        uv = np.stack(np.meshgrid(u, -v), -1) / S.tiles[m]
    if np.ndim(c) > 1:
        c = V(c).reshape(-1, 3)
    add(m, p, norm, gridfaces(h, w, rev), uv, c, None if uv2 is None else V(uv2).reshape(-1, 2))


def quad(m, a, b, d, e, c=1, uv=((0, 1), (1, 1), (1, 0), (0, 0)), norm=None):
    if norm is None:
        norm = np.cross(np.subtract(b, a), np.subtract(e, a))
    add(m, [a, b, d, e], norm, [[0, 1, 2], [0, 2, 3]], uv, c)


def panel(m, x, y, z, w, h, c=1, uv=None):
    a = w / 2
    b = h / 2
    quad(
        m,
        (x - a, y - b, z),
        (x + a, y - b, z),
        (x + a, y + b, z),
        (x - a, y + b, z),
        c,
        **({"uv": uv} if uv is not None else {}),
    )


def plane(m, x, y, z, w, d, c=1):
    quad(
        m,
        (x - w / 2, y, z + d / 2),
        (x + w / 2, y, z + d / 2),
        (x + w / 2, y, z - d / 2),
        (x - w / 2, y, z - d / 2),
        c,
    )


def sheet(m, center, u, v, sub=(1, 1), c=1, offset=(0, 0), fit=False):
    uu, vv = np.meshgrid(np.linspace(-0.5, 0.5, sub[0] + 1), np.linspace(-0.5, 0.5, sub[1] + 1))
    p = V(center) + uu[..., None] * u + vv[..., None] * v
    uv = np.stack((uu + 0.5, 0.5 - vv), -1)
    if not fit:
        uv = uv * [np.linalg.norm(u), np.linalg.norm(v)] / S.tiles[m] + offset
    surface(m, p, uv, c, norm=np.cross(u, v))


# Tangent pairs for the six faces. Texture coordinates in local metres.
axes = np.array(
    [
        [[1, 0, 0], [0, 1, 0]],
        [[-1, 0, 0], [0, 1, 0]],
        [[0, 0, -1], [0, 1, 0]],
        [[0, 0, 1], [0, 1, 0]],
        [[1, 0, 0], [0, 0, -1]],
        [[1, 0, 0], [0, 0, 1]],
    ],
    float,
)
fn = np.cross(axes[:, 0], axes[:, 1])


@lru_cache(None)
def cube(sub, bevel):
    pts = []
    ff = []
    ns = []
    ax = []
    base = 0
    for (u, v), n in zip(axes, fn):

        def coord(vec):
            s = np.linspace(-1, 1, int(np.abs(vec) @ sub) + 1)
            if bevel:
                return np.r_[-2, s, 2]
            return s

        a, b = np.meshgrid(coord(u), coord(v))
        q = len(a.ravel())
        pts.append(n * (2 if bevel else 1) + a.reshape(-1, 1) * u + b.reshape(-1, 1) * v)
        ns.append(np.broadcast_to(n, (q, 3)))
        ax.append(np.broadcast_to((u, v), (q, 2, 3)))
        ff.append(gridfaces(*a.shape) + base)
        base += q
    return tuple(np.concatenate(a) for a in [pts, ns, ff, ax])


def box(m, x, y, z, w, h, d, b=0, c=1, step=None, off=(0, 0), vertical=False):
    half = V([w, h, d]) * 0.5
    assert half.min() > 0, (m, x, y, z, w, h, d)
    b = min(b, 0.94 * half.min())
    sub = (1, 1, 1) if not step else tuple(np.maximum(1, np.ceil(half * 2 / step).astype(int)))
    a, n, ff, ax = cube(sub, b > 0)
    if b > 0:
        sg = np.clip(a, -1, 1)
        n = unit(a - sg)
        q = sg * (half - b) + n * b
    else:
        q = a * half
    p = q + [x, y, z]
    coords = np.einsum("ijk,ik->ij", ax, p)
    if vertical:
        coords = np.stack((coords[:, 1], -coords[:, 0]), 1)
    add(m, p, n, ff, coords * [1, -1] / S.tiles[m] + off, c)


def beam(m, a, b, w, d=None, bev=0, c=1):
    a = V(a)
    b = V(b)
    y = unit(b - a)
    x = unit(np.cross(y, Z if abs(y[2]) < 0.97 else -Y))
    with pose((a + b) * 0.5, np.stack((x, y, np.cross(x, y)), axis=1)):
        box(m, 0, 0, 0, w, np.linalg.norm(b - a), d or w, bev, c, vertical=True)


@lru_cache(None)
def circle(n):
    t = np.linspace(0, tau, n + 1)
    return np.stack([np.sin(t), np.zeros(n + 1), np.cos(t)], 1)


def lathe(m, x, y, z, prof, n=32, c=1, rev=False, warp=None, uv=None):
    # (radius, height) path from bottom to top.
    r, h = V(prof).T
    p = circle(n)[None, :, :] * r[:, None, None] + h[:, None, None] * Y
    if warp is not None:
        p = warp(p)
    if uv is None:
        u = np.linspace(0, tau * r.max(), n + 1)
        v = np.cumsum(np.r_[0, np.hypot(np.diff(r), np.diff(h))])
        uv = np.stack(np.meshgrid(u, -v), -1) / S.tiles[m]
    a, b = np.gradient(p, axis=(0, 1))
    b[:, 0] = b[:, -1] = (p[:, 1] - p[:, -2]) * 0.5
    norm = np.cross(b, a)
    for i in np.flatnonzero(r < 1e-8):
        norm[i] = Y if i else -Y
    surface(m, p + [x, y, z], uv, c, rev, norm * (-1 if rev else 1))


def ell(m, x, y, z, a, b, d, n=16, k=8, c=1):
    t = np.linspace(-pi / 2, pi / 2, k + 1)
    g = circle(n)[None] * np.cos(t)[:, None, None] + np.sin(t)[:, None, None] * Y
    surface(m, g * [a, b, d] + [x, y, z], c=c, norm=g / [a, b, d])


def torus(m, x, y, z, r, t, n=32, k=7, c=1):
    a = np.linspace(0, tau, k + 1)
    g = circle(n)[None] * np.cos(a)[:, None, None] + np.sin(a)[:, None, None] * Y
    surface(m, g * t + circle(n)[None] * r + [x, y, z], c=c, norm=g)


def tube(m, pts, r, n=8, c=1, caps=True, flute=0, teeth=7, twist=0):
    p = V(pts)
    rad = np.broadcast_to(r, len(p))
    y = unit(np.gradient(p, axis=0))
    ref = Z if abs(y[0, 2]) < 0.94 else X
    x = np.empty_like(y)
    for i in range(len(p)):
        x[i] = unit(np.cross(y[i], ref))
        ref = np.cross(x[i], y[i])
    z = np.cross(x, y)
    t = np.linspace(0, tau, n + 1)[None, :, None] + np.linspace(0, twist, len(p))[:, None, None]
    normals = x[:, None, :] * np.sin(t) + z[:, None, :] * np.cos(t)
    q = (
        p[:, None, :]
        + rad[:, None, None]
        * (1 + flute * np.cos((t - np.linspace(0, twist, len(p))[:, None, None]) * teeth))
        * normals
    )
    v = -np.cumsum(np.r_[0, np.linalg.norm(np.diff(p, axis=0), axis=1)])
    uv = np.stack(np.meshgrid(np.linspace(0, tau * max(rad), n + 1), v), -1) / S.tiles[m]
    surface(m, q, uv, c, loop=True, norm=None if flute else normals)
    if caps:
        for i, sg in [(0, -1), (-1, 1)]:
            faces = [[0, j, j + 1] for j in range(1, n - 1)]
            add(
                m,
                q[i, :n],
                sg * y[i],
                faces if sg > 0 else np.flip(faces, 1),
                circle(n)[:n][:, [0, 2]] * rad[i] / S.tiles[m],
                c,
            )


def cyl(m, x, y, z, r, h, n=16, c=1, b=0):
    v = h / 2
    if b:
        b = min(0.9 * r, b, v * 0.88)
        lathe(
            m,
            x,
            y,
            z,
            [
                (0, -v),
                (r - b, -v),
                (r - b * 0.28, -v + b * 0.28),
                (r, -v + b),
                (r, v - b),
                (r - b * 0.28, v - b * 0.28),
                (r - b, v),
                (0, v),
            ],
            n,
            c,
        )
    else:
        q = circle(n)
        p = q[None] * r + V([x, y, z]) + V([-v, v])[:, None, None] * Y
        uv = np.stack(np.meshgrid(np.linspace(0, tau * r, n + 1), [h, 0]), -1) / S.tiles[m]
        surface(m, p, uv, c, norm=np.tile(q, (2, 1)))
        f = np.stack([np.zeros(n - 2, "i"), np.arange(1, n - 1), np.arange(2, n)], -1)
        for i in (0, 1):
            add(
                m,
                p[i, :n],
                Y * (2 * i - 1),
                f if i == 1 else f[:, ::-1],
                q[:n][:, [0, 2]] * r / S.tiles[m],
                c,
            )


def bez(*points, k=14):
    a = V(points)
    t = np.linspace(0, 1, k)[:, None, None]
    while a.shape[-2] > 1:
        a = a[..., :-1, :] * (1 - t) + a[..., 1:, :] * t
    return a[:, 0]


def flatten(chunks):
    p, n, f, u, c, uv2 = zip(*chunks)
    idx = np.cumsum([0] + [len(v) for v in p[:-1]])
    p = np.concatenate(p).astype("f")
    f = np.concatenate([v + i for i, v in zip(idx, f)]).astype("i")
    a, b, d = p[f].transpose(1, 0, 2)
    ok = np.linalg.norm(np.cross(b - a, d - a), axis=1) > 1e-12
    return [
        p,
        unit(np.concatenate(n)).astype("f"),
        f[ok],
        np.concatenate(u).astype("f"),
        np.concatenate(c).astype("f"),
        None if uv2[0] is None else np.concatenate(uv2).astype("f"),
    ]


def occlusion(groups, samples):
    """Cosine weighted near-field bake. Keep sun shadows dynamic."""
    sys.path.insert(0, ".cache/packages")
    from embreex import rtcore_scene, mesh_construction

    scene = rtcore_scene.EmbreeScene()
    active = [(g[0], g[2]) for (o, m), g in groups.items() if S.casts[m]]
    idx = np.cumsum([0] + [len(v) for v, f in active[:-1]])
    mesh = mesh_construction.TriangleMesh(
        scene,
        np.concatenate([a for a, b in active]),
        np.concatenate([f + i for (v, f), i in zip(active, idx)]).astype("i"),
    )
    i = np.arange(samples)
    t = np.pi * (3 - np.sqrt(5)) * i
    r = np.sqrt((i + 0.5) / samples)
    a, b, h = [z.astype("f")[None, :, None] for z in [np.cos(t) * r, np.sin(t) * r, np.sqrt(1 - r * r)]]
    ran = np.random.default_rng(188)
    for (o, m), (p, n, f, uv, c, uv2) in groups.items():
        if not S.ambient[m] or "Horizon" in o:
            continue
        # Bound very coarse corners to avoid interpolating a contact across an entire wall.
        span = np.zeros(len(p), "f")
        for j in range(3):
            i0, i1 = f[:, j], f[:, (j + 1) % 3]
            np.maximum.at(span, i0, np.linalg.norm(p[i0] - p[i1], axis=1))
        falloff = np.clip(1.1 / (1 + (span / 0.59) ** 1.6), 0.07, 1) * S.ambient[m]
        for j in range(0, len(p), max(100000 // samples, 100)):
            sl = slice(j, j + max(100000 // samples, 100))
            q = p[sl]
            norm = n[sl]
            xx = unit(np.cross(norm, ran.standard_normal(norm.shape, dtype="f")))
            yy = np.cross(norm, xx)
            ray = xx[:, None, :] * a + yy[:, None, :] * b + norm[:, None, :] * h
            eps = 0.00015 if "Dessert" in o or "Spoon" in o else 0.0011
            pos = np.broadcast_to((q + norm * eps)[:, None, :], ray.shape)
            res = scene.run(
                np.ascontiguousarray(pos.reshape(-1, 3)), np.ascontiguousarray(ray.reshape(-1, 3)), output=1
            )["tfar"].reshape(-1, samples)
            weight = 0.58 / (1 + res * 9) + 0.42 / (1 + res * 1.7)
            strength = np.minimum(0.84, weight.mean(1) * 1.15 * falloff[sl])
            c[sl] *= 1 - strength[:, None]


def tangent(p, n, f, uv):
    a, b, d = p[f].transpose(1, 0, 2)
    u, v, w = uv[f].transpose(1, 0, 2)
    v = v - u
    w = w - u
    b -= a
    d -= a
    sign = np.where(v[:, 0] * w[:, 1] - v[:, 1] * w[:, 0] < 0, -1, 1)[:, None]
    t = unit((b * w[:, 1:] - d * v[:, 1:]) * sign)
    b = unit((d * v[:, :1] - b * w[:, :1]) * sign)
    s = np.zeros_like(p)
    y = s.copy()
    for i in range(3):
        np.add.at(s, f[:, i], t)
        np.add.at(y, f[:, i], b)
    s -= n * (s * n).sum(1, keepdims=True)
    bad = np.linalg.norm(s, axis=1) < 0.0001
    x = n[bad]
    s[bad] = np.cross(x, np.eye(3)[np.argmin(abs(x), axis=1)])
    s = unit(s)
    return np.column_stack((s, np.where((np.cross(n, s) * y).sum(1) < 0, -1, 1))).astype("f")


def export(path="out/town.glb", samples=0):
    groups = {k: flatten(a) for k, a in S.objects.items()}
    print(
        "geometry", sum(len(a[2]) for a in groups.values()), "triangles", len(groups), "batches", flush=True
    )
    if samples:
        occlusion(groups, samples)
    buf = bytearray()
    g = {
        "asset": {"version": "2.0", "generator": "Haakari / town3d"},
        "scene": 0,
        "scenes": [{"nodes": []}],
        "buffers": [],
        "bufferViews": [],
        "accessors": [],
        "materials": [],
        "meshes": [],
        "nodes": [],
        "textures": [],
        "images": [],
    }

    def view(by, target=0):
        d = {"buffer": 0, "byteOffset": len(buf), "byteLength": len(by)}
        if target:
            d["target"] = target
        buf.extend(by)
        buf.extend(b"\x00" * (-len(buf) % 4))
        g["bufferViews"].append(d)
        return len(g["bufferViews"]) - 1

    def acc(a, idx=False, pos=False):
        components = {"float32": 5126, "uint8": 5121, "uint16": 5123, "uint32": 5125}
        d = {
            "bufferView": view(a.tobytes(), 34963 if idx else 34962),
            "componentType": components[a.dtype.name],
            "count": len(a),
            "type": "SCALAR" if idx else "VEC" + str(a.shape[1]),
        }
        if pos:
            d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        if not idx and a.dtype == np.uint8:
            d["normalized"] = True
        g["accessors"].append(d)
        return len(g["accessors"]) - 1

    materials = {}
    tex = {}
    ext = set()

    def material(m):
        if m in materials:
            return materials[m]
        for d, id in S.bind[m]:
            if id not in tex:
                data = S.maps[id]
                i = view(data)
                tex[id] = len(g["textures"])
                g["images"].append(
                    {
                        "name": id,
                        "bufferView": i,
                        "mimeType": "image/png" if data.startswith(b"\x89PNG") else "image/jpeg",
                    }
                )
                g["textures"].append({"source": tex[id]})
            d["index"] = tex[id]
        ext.update(S.materials[m].get("extensions", {}).keys())
        materials[m] = len(g["materials"])
        g["materials"].append(S.materials[m])
        return materials[m]

    nodes = {}

    def get(name):
        if name in nodes:
            return nodes[name]
        parent = S.parents.get(name)
        d = {"name": name}
        if parent:
            up = get(parent)
            rel = S.pivots[name] - S.pivots.get(parent, np.zeros(3))
            if np.any(rel):
                d["translation"] = rel.tolist()
            g["nodes"][up].setdefault("children", []).append(len(g["nodes"]))
        else:
            g["scenes"][0]["nodes"].append(len(g["nodes"]))
        nodes[name] = len(g["nodes"])
        g["nodes"].append(d)
        return nodes[name]

    stats = defaultdict(int)
    for (name, m), (p, n, f, uv, c, uv2) in groups.items():
        idx = get(name)
        if "mesh" not in g["nodes"][idx]:
            g["nodes"][idx]["mesh"] = len(g["meshes"])
            g["meshes"].append({"name": name, "primitives": []})
        gmesh = g["meshes"][g["nodes"][idx]["mesh"]]
        assert np.isfinite(p).all() and np.isfinite(n).all() and np.isfinite(c).all(), (name, m)
        pivot = S.pivots.get(name, V([0, 0, 0])).astype("f")
        # Float32 normals and tangents avoid requiring any GLB decoder extensions.
        n[np.linalg.norm(n, axis=-1) < 0.8] = Y
        a = {"POSITION": acc(p - pivot, pos=True), "NORMAL": acc(n)}
        if S.bind[m]:
            a["TEXCOORD_0"] = acc(uv)
        if uv2 is not None:
            a["TEXCOORD_1"] = acc(uv2)
        if "normalTexture" in S.materials[m]:
            a["TANGENT"] = acc(tangent(p, n, f, uv if uv2 is None else uv2))
        if not (c == 1).all():
            colors = np.full((len(p), 4), 255, "u1")
            colors[:, :3] = np.clip(c * 255 + 0.5, 0, 255).astype("u1")
            a["COLOR_0"] = acc(colors)
        gmesh["primitives"].append(
            {
                "attributes": a,
                "indices": acc(f.ravel().astype("u2" if len(p) < 65536 else "u4"), True),
                "material": material(m),
            }
        )
        stats[name] += len(f)
    if S.lights:
        ext.add("KHR_lights_punctual")
        bulbs = []
        for name, p, color, intensity, distance in S.lights:
            n = {
                "name": name,
                "translation": list(p),
                "extensions": {"KHR_lights_punctual": {"light": len(bulbs)}},
            }
            g["nodes"][get("World")].setdefault("children", []).append(len(g["nodes"]))
            g["nodes"].append(n)
            bulbs.append(
                {
                    "name": name,
                    "type": "point",
                    "color": list(rgb(color)),
                    "intensity": intensity,
                    "range": distance,
                }
            )
        g["extensions"] = {"KHR_lights_punctual": {"lights": bulbs}}
    if ext:
        g["extensionsUsed"] = sorted(ext)
    g["buffers"].append({"byteLength": len(buf)})
    j = json.dumps(g, ensure_ascii=False, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    out = Path(path)
    with out.open("wb") as fp:
        fp.write(struct.pack("<4sIIII", b"glTF", 2, 28 + len(j) + len(buf), len(j), 0x4E4F534A))
        fp.write(j)
        fp.write(struct.pack("<II", len(buf), 0x004E4942))
        fp.write(buf)
    info = {
        "bytes": out.stat().st_size,
        "triangles": sum(stats.values()),
        "vertices": sum(len(p[0]) for p in groups.values()),
        "primitives": len(groups),
        "materials": len(materials),
        "textures": len(tex),
        "byNode": dict(stats),
    }
    print(info, flush=True)
    out.with_name("stats.json").write_text(json.dumps(info, indent=2) + "\n")


def contact(x, y, z, w, d=None):
    plane("Contact", x, y + 0.00048, z, w, d or w)


def smooth_profile(p, n=3):
    q = V(p)
    v = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]])
    a, b, c, d = v[:-3], v[1:-2], v[2:-1], v[3:]
    t = np.arange(n)[:, None, None] / n
    path = 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3)
    return np.vstack([path.transpose(1, 0, 2).reshape(-1, q.shape[1]), q[-1]])
