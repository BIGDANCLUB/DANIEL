"""Parametric surfaces in rest-space millimetres, with the actors' baked toon shading."""

import numpy as np
from numpy import abs, cos, exp, pi, sin

tau = pi * 2


def vec(*p):
    return np.stack(np.broadcast_arrays(*p), -1)


def col(h):
    return np.array(list(bytes.fromhex(h)), float)


def mix(a, b, t):
    return a + (b - a) * np.asarray(t)[..., None]


def sat(x):
    return np.clip(x, 0, 1)


def smooth(a, b, x):
    t = sat((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def bell(x):
    return exp(-x * x)


def signed(x, e):
    return np.sign(x) * abs(x) ** e


def norm(x):
    return x / np.maximum(1e-12, np.linalg.norm(x, axis=-1, keepdims=True))


def profile(t, rows):
    u, *coords = np.array(rows, float).T
    return [np.interp(t, u, x) for x in coords]


def surface(n, m):
    return np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, m + 1))


def spline(points, t):
    a = np.array(points, float)
    x = sat(t) * (len(a) - 1)
    i = np.minimum(x.astype(int), len(a) - 2)
    u = (x - i)[..., None]
    b, c = a[i], a[i + 1]
    l = (c - a[np.maximum(i - 1, 0)]) * 0.5
    r = (a[np.minimum(i + 2, len(a) - 1)] - b) * 0.5
    return b + u * (l + u * (3 * (c - b) - 2 * l - r + u * (2 * (b - c) + l + r)))


def torso(p):
    y = p[..., 1]
    h = smooth(1020, 1160, y)
    c = smooth(1140, 1290, y)
    t = smooth(1270, 1390, y)
    return {0: 1 - h, 1: h * (1 - c), 2: c * (1 - t), 3: t}


class Cloth:
    def __init__(self, actor, name, joint, head=False, correct=None):
        self.actor, self.name, self.joint, self.head, self.correct = (
            actor,
            name,
            joint,
            head,
            correct,
        )
        self.pieces = []
        self.count = 0

    def grid(self, p, c, w=None, delta=None):
        ny, nx = p.shape[:2]
        # Retarget the flat patterns before calculating normals. Sleeve weights
        # and the fold are defined in the original millimetre pattern coordinates.
        if hasattr(self.actor, "fit"):
            p, w, delta = self.actor.fit(self, p, w, delta)
        normal = norm(np.cross(np.gradient(p, axis=1), np.gradient(p, axis=0)))
        normal[np.linalg.norm(normal, axis=-1) < 0.5] = [0, 1, 0]
        w = self.joint if w is None else w
        if callable(w):
            w = w(p)
        if isinstance(w, int):
            w = {w: 1}
        ids = np.zeros((ny, nx, 4), dtype="u1")
        ws = np.zeros((ny, nx, 4))
        for j, (i, val) in enumerate(w.items() if isinstance(w, dict) else w):
            ids[:, :, j] = np.where(np.asarray(val) > 0, i, 0)
            ws[:, :, j] = np.maximum(0, val)
        ws /= ws.sum(-1, keepdims=True)
        k = np.arange(ny * nx).reshape(ny, nx)[:-1, :-1] + self.count
        tri = (k[..., None] + [0, 1, nx, nx, 1, nx + 1]).reshape(-1, 1)
        self.count += ny * nx
        rgb = np.broadcast_to(c, p.shape).clip(0, 255) / 255
        rgba = np.dstack(
            (
                np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4),
                np.ones((ny, nx)),
            )
        )
        if callable(delta):
            delta = delta(p, ids, ws)
        attrs = [p * 0.001, normal, np.round(rgba * 65535), ids, ws]
        if self.correct:
            attrs.append(np.zeros_like(p) if delta is None else delta * 0.001)
        self.pieces.append([tri] + [a.reshape(-1, a.shape[-1]) for a in attrs])

    def line(self, path, color, r=1, n=28, m=7, w=None, delta=None):
        a, t = surface(m, n)
        a = a * tau
        p = path(t) if callable(path) else spline(path, t)
        tangent = norm(np.gradient(p, axis=0))
        # Transport the cross-section without flipping at a bend.
        t0 = tangent[0, 0]
        axis = np.eye(3)[np.argmin(abs(t0))]
        axes = []
        for d in tangent[:, 0]:
            axis = norm(axis - d * (axis @ d))
            axes.append(axis)
        side = np.array(axes)[:, None, :]
        up = np.cross(tangent, side)
        radius = r(t) if callable(r) else r
        q = (
            p
            + mix(np.zeros(3), side, cos(a) * radius)
            + mix(np.zeros(3), up, sin(a) * radius)
        )
        c = color(a, t) if callable(color) else color
        self.grid(q, c, w, delta)

    def ball(self, center, size, c, w=None, n=24, m=14):
        a, t = surface(n, m)
        a *= tau
        b = (t - 0.5) * (pi - 0.001)
        q = vec(sin(a) * cos(b), sin(b), cos(a) * cos(b))
        self.grid(center + q * size, c(a, t) if callable(c) else c, w)

    def finish(self):
        a = self.actor
        assert self.count < 65536
        tri, p, n, c, j, w, *targets = [
            np.concatenate(batch) for batch in zip(*self.pieces)
        ]
        attrs = {
            "POSITION": a.attribute(p, position=True),
            "NORMAL": a.attribute(n),
            "COLOR_0": a.attribute(c, 5123, normalized=True),
            "JOINTS_0": a.attribute(j, 5121),
            "WEIGHTS_0": a.attribute(w),
        }
        primitive = {
            "attributes": attrs,
            "indices": a.attribute(tri, 5123),
            "material": a.mat,
        }
        mesh = {"name": self.name, "primitives": [primitive]}
        if self.correct:
            primitive["targets"] = [
                {"POSITION": a.attribute(targets[0], position=True)}
            ]
            mesh.update(weights=[0.0], extras={"targetNames": [self.correct]})
        i = a.add(mesh)
        a.vrm["firstPerson"]["meshAnnotations"].append(
            {"node": i, "type": "thirdPersonOnly" if self.head else "both"}
        )
