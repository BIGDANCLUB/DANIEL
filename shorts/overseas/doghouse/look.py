"""3D scene and two-tone CPU renderer. Z up, +Y into the kennel, metres."""

import ctypes as ct
import subprocess
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[2] / "_work/overseas/lookdev"
WORK.mkdir(parents=True, exist_ok=True)
SRC = HERE / "raster.cpp"
LIB = WORK / "raster.so"
if not LIB.exists() or LIB.stat().st_mtime < SRC.stat().st_mtime:
    subprocess.run(
        [
            "g++",
            "-std=c++17",
            "-O3",
            "-ffast-math",
            "-fopenmp",
            "-shared",
            "-fPIC",
            str(SRC),
            "-o",
            str(LIB),
        ],
        check=True,
    )
native = ct.CDLL(str(LIB))
native.paint.restype = None


def ptr(x):
    return ct.c_void_p(x.ctypes.data)


def unit(x):
    return x / np.maximum(np.linalg.norm(x, axis=-1, keepdims=True), 1e-10)


def vec(*a):
    return np.array(a, float)


def rx(t):
    return np.array([[1, 0, 0], [0, cos(t), -sin(t)], [0, sin(t), cos(t)]])


def ry(t):
    return np.array([[cos(t), 0, sin(t)], [0, 1, 0], [-sin(t), 0, cos(t)]])


def rz(t):
    return np.array([[cos(t), -sin(t), 0], [sin(t), cos(t), 0], [0, 0, 1]])


I = np.eye(3)


def axes(z):
    z = unit(np.asarray(z))
    x = unit(np.cross((0, 0, 1) if abs(z[2]) < 0.9999 else (0, 1, 0), z))
    return np.stack([x, np.cross(z, x), z], 1)


@lru_cache(None)
def rgb(code):
    return np.array(list(bytes.fromhex(code)), float)


# sky, bounce, key light (source direction), sun tint, shade tint, atmospheric depth
LIGHT = {
    "day": (
        "79cdef",
        "fff4d9",
        (-0.68, -0.72, 1.15),
        (1, 1, 1),
        (0.70, 0.75, 0.85),
        1.45,
        0.107,
    ),
    "summer": (
        "55bce5",
        "fffacf",
        (0.48, 0.825, 1.28),
        (1.05, 1.02, 0.94),
        (0.65, 0.78, 0.86),
        1.5,
        0.12,
    ),
    "snow": (
        "91c7ef",
        "f9f8ff",
        (-0.7, -0.6, 0.88),
        (0.99, 1, 1.05),
        (0.68, 0.75, 0.92),
        1.5,
        0.13,
    ),
    "winter": (
        "1c224a",
        "8799c9",
        (0.8, -0.45, 1.1),
        (0.67, 0.72, 0.93),
        (0.35, 0.43, 0.68),
        1.1,
        0.105,
    ),
    "rain": (
        "182040",
        "788db5",
        (-1, -1, 0.52),
        (0.60, 0.67, 0.89),
        (0.32, 0.38, 0.60),
        0.76,
        0.16,
    ),
    "study": (
        "fef6e4",
        "fef6e4",
        (-0.72, 0.76, 1.3),
        (1, 1, 1),
        (0.74, 0.76, 0.84),
        9,
        0,
    ),
}


class Camera:
    def __init__(self, target, eye, span):
        self.o = np.array(target)
        self.B = axes(eye).T
        self.B[1] *= -1
        self.span = span

    def project(self, xyz, w=1080, h=1920):
        return (np.asarray(xyz) - self.o) @ self.B[:2].T * w / self.span + [
            w / 2,
            h / 2,
        ]

    def data(self, scale):
        return np.r_[self.o, self.B.ravel(), scale]


@lru_cache(None)
def lattice(rows, cols, wrap=True):
    a, b = np.indices((rows - 1, cols if wrap else cols - 1))
    j = a * cols + b
    k = a * cols + (b + 1) % cols
    return np.stack([j, k, j + cols, k, k + cols, j + cols], -1).reshape(-1, 3)


@lru_cache(None)
def globe(n):
    a, b = np.mgrid[
        -pi / 2 : pi / 2 : complex(0, n // 2 + 1), 0 : 2 * pi : complex(0, n + 1)
    ]
    return np.stack([np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)], -1)[
        :, :-1
    ].reshape(-1, 3)


BOX = np.array(
    [[x, y, z] for x in (-0.5, 0.5) for y in (-0.5, 0.5) for z in (-0.5, 0.5)]
)
SIDES = np.array(
    [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
)
QUADS = np.arange(24).reshape(-1, 4)[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3)
NORMAL = np.repeat(np.stack([-I[0], I[0], -I[1], I[1], -I[2], I[2]]), 4, axis=0)


class Scene:
    def __init__(self, weather="day"):
        self.weather = weather
        self.light = LIGHT[weather]
        self.sun = vec(*self.light[2])
        self.materials = [np.zeros(16)]
        self.verts = []
        self.faces = []
        self.n = 0
        self.transform = I
        self.origin = vec(0, 0, 0)
        self._paint_ids = {}

    def mat(
        self,
        col,
        shadow=None,
        width=1.0,
        group=2,
        lit=0.0,
        cast=True,
        alt=None,
        altshadow=None,
        warm=0.0,
    ):
        """Pair of paint colours. Positive vertex mask switches to alt pair."""
        key = (col, shadow, width, group, lit, cast, alt, altshadow, warm)
        if key in self._paint_ids:
            return self._paint_ids[key]

        def pair(c, d):
            base = rgb(c)
            l, s = self.light[3:5]
            light = base * l
            dark = base * s if d is None else rgb(d) * l
            if self.weather in ("winter", "rain"):
                light = light + vec(6, 10, 23)
                dark = dark + vec(7, 10, 25)
                if d is not None:
                    dark *= vec(0.79, 0.86, 0.92)
                if warm:
                    light = light * (1 - warm) + base * vec(1, 0.9, 0.8) * warm
                    dark = (
                        dark * (1 - warm)
                        + (rgb(d) if d else base * 0.8) * vec(1, 0.92, 0.86) * warm
                    )
            return [light * (1 - lit) + base * lit, dark]

        self.materials.append(
            np.concatenate(
                [
                    *pair(col, shadow),
                    *pair(alt or col, altshadow or shadow),
                    [width, group, lit, cast],
                ]
            )
        )
        self._paint_ids[key] = len(self.materials) - 1
        return len(self.materials) - 1

    def mesh(self, pos, norm, faces, m, mask=-1):
        if isinstance(m, str):
            m = self.mat(m)
        p = np.asarray(pos).reshape(-1, 3)
        v = np.empty((len(p), 7), np.float32)
        v[:, :3] = p @ self.transform.T + self.origin
        v[:, 3:6] = np.asarray(norm).reshape(-1, 3) @ self.transform.T
        v[:, 6] = mask
        f = np.empty((len(faces), 4), np.int32)
        f[:, :3] = faces + self.n
        f[:, 3] = m
        self.verts.append(v)
        self.faces.append(f)
        self.n += len(p)

    def box(self, p, size, m, R=I, tilt=0):
        v = (BOX * size) @ R.T
        n = NORMAL @ R.T
        if tilt:
            v[:, 2] += tilt * v[:, 1]
            n[:, 1] -= tilt * n[:, 2]
        self.mesh(v[SIDES.ravel()] + p, n, QUADS, m)

    def oval(self, p, size, m, R=I, n=20, mask=-1):
        g = globe(n)
        self.mesh(
            (g * size) @ R.T + p, unit(g / size) @ R.T, lattice(n // 2 + 1, n), m, mask
        )

    def surface(self, grid, m, wrap=True, mask=-1):
        dx = (
            np.roll(grid, -1, axis=1) - np.roll(grid, 1, axis=1)
            if wrap
            else np.gradient(grid, axis=1)
        )
        norm = unit(np.cross(dx, np.gradient(grid, axis=0)))
        self.mesh(grid, norm, lattice(*grid.shape[:2], wrap), m, mask)

    def line(self, points, r, m, n=8):
        p = np.asarray(points)
        tang = unit(np.gradient(p, axis=0))
        v = axes(tang[0])[:, 0]
        a = np.arange(n) * 2 * pi / n
        b = unit(np.cross(tang, v))
        u = np.cross(b, tang)
        norm = (
            u[:, None, :] * np.cos(a)[None, :, None]
            + b[:, None, :] * np.sin(a)[None, :, None]
        )
        pos = p[:, None, :] + np.asarray(r).reshape(-1, 1, 1) * norm
        self.mesh(pos, norm, lattice(len(p), n), m)

    def cylinder(self, a, b, r, m, n=16):
        R = axes(np.subtract(b, a))
        q = R[:, :2] @ np.array(
            [np.cos(np.arange(n) * 2 * pi / n), np.sin(np.arange(n) * 2 * pi / n)]
        )
        grid = (
            np.array([a, a, b, b])[:, None, :]
            + q.T * np.array([0, r, r, 0])[:, None, None]
        )
        self.surface(grid, m)

    def arrays(self):
        return (
            np.concatenate(self.verts),
            np.concatenate(self.faces),
            np.array(self.materials, np.float32),
        )

    def render(self, cam, w, h, ss=2, line=None, focus=None, shadow_span=None):
        v, f, m = self.arrays()
        W, H = w * ss, h * ss
        buf = np.empty((H, W, 3), np.uint8)
        sky, fog, _, _, _, start, rate = self.light
        color = np.array(
            [rgb(sky), rgb(fog), rgb("211a29"), [start, rate, 0]], np.float32
        )
        sun = Camera(
            cam.o if focus is None else focus, self.sun, shadow_span or cam.span * 2.6
        )
        size = min(4096, max(1280, W * 2))
        cameras = np.array(
            [cam.data(W / cam.span), sun.data(size / sun.span)], np.float32
        )
        native.paint(
            ptr(v),
            len(v),
            ptr(f),
            len(f),
            ptr(m),
            ptr(cameras),
            W,
            H,
            size,
            ct.c_float((line or w * 0.00333) * ss),
            ptr(color),
            ptr(buf),
        )
        return Image.fromarray(buf).resize((w, h), Image.Resampling.LANCZOS)
