"""Figtree 900, 1080 x 1920, 30 fps. age and remaining are measured in frames."""

import re
from functools import lru_cache

import numpy as np
from look import HERE
from PIL import Image, ImageDraw, ImageFont

FONT = HERE.parents[1] / "fonts/Figtree[wght].ttf"
WHITE = "#ffffff"
BLACK = "#19181b"
GOLD = "#fcc012"
BROWN = "#311e19"
PAD = 65


def bounce(kind, age, remaining=999):
    if age < 0 or remaining <= 0:
        return 0
    if kind == "word":
        return [1.08, 1.05, 1.02, 1.0][min(int(age), 3)]
    keys = (
        [0.70, 0.92, 1.04, 1.08, 1.09, 1.1, 1.07, 1.03, 1.01, 1.0]
        if kind == "heading"
        else [0.55, 0.75, 0.96, 1.05, 1.08, 1.065, 1.035, 1.01, 1.0]
    )
    return keys[min(int(age), len(keys) - 1)] * min(1, remaining / 6)


@lru_cache(24)
def font(px):
    f = ImageFont.truetype(str(FONT), round(px * 4))
    f.set_variation_by_axes([900])
    return f


def check(rect, keep=(), pad=PAD):
    """List all collisions and frame-edge risks, including the width safety margin."""
    x, y, r, b = rect
    problems = []
    if x < pad or r > 1080 - pad or y < 0 or b > 1920:
        problems.append("edge")
    for name, (l, t, w, h) in keep:
        if x < w and r > l and y < h and b > t:
            problems.append(name)
    return problems


@lru_cache(80)
def glyphs(f, text, a, b, c, d, white, border, size):
    """Reuse repeated holds and headings at exactly the same raster size."""
    layer = Image.new("RGBA", (c - a, d - b))
    ImageDraw.Draw(layer).text(
        (-a, -b),
        text,
        font=f,
        anchor="ls",
        fill=WHITE if white else GOLD,
        stroke_fill=BLACK if white else BROWN,
        stroke_width=border,
    )
    return layer.resize(size, Image.Resampling.LANCZOS)


class Captions:
    def __init__(self, image, keep=()):
        self.image = image
        self.scale = image.width / 1080
        self.keep = keep
        self.report = []

    def label(self, text, kind="word", xy=None, age=12, remaining=999, max_right=948):
        if kind == "word":
            text = re.sub("[^a-z'’]", "", text.lower())
        elif kind not in ("inch", "cm"):
            text = text.upper()
        size, stroke, x, y = {
            "word": (95, 7.5, 540, 1349),
            "heading": (85, 7, 501, 331),
            "name": (85, 7, 691, 537),
            "action": (74, 7, 540, 539),
            "inch": (84, 6.5, 475, 960),
            "cm": (42, 4.5, 475, 1024),
        }[kind]
        if xy is not None:
            x, y = xy
        white = kind in ("word", "heading")
        f = font(size)
        border = round(stroke * 4)
        a, b, c, d = f.getbbox(text, anchor="ls", stroke_width=border)
        w = (c - a) / 4
        h = (d - b) / 4
        peak = 1.10 if kind == "heading" else 1.08
        right = max_right
        fit = min(1, (right - PAD - 2) / (w * peak))
        x = max(PAD + w * peak * fit / 2, min(right - w * peak * fit / 2, x))

        def bounds(factor):
            top = y + (b / 4 if kind == "word" else -h / 2) * factor
            return (
                x - w * factor * fit / 2,
                top,
                x + w * factor * fit / 2,
                top + h * factor,
            )

        box = bounds(peak)
        self.report.append({"text": text, "peak": box, "risks": check(box, self.keep)})
        k = bounce(kind, age, remaining)
        if k <= 0:
            return box
        x0, y0, x1, y1 = bounds(k)
        size = (
            max(1, round((x1 - x0) * self.scale)),
            max(1, round((y1 - y0) * self.scale)),
        )
        layer = glyphs(f, text, a, b, c, d, white, border, size)
        self.image.paste(layer, (round(x0 * self.scale), round(y0 * self.scale)), layer)
        return box

    def stroke(self, points, width, color, closed=False):
        points = np.asarray(points, float)
        if closed:
            points = np.vstack([points, points[0]])
        origin = points.min(0) - width
        span = points.max(0) + width - origin
        layer = Image.new("RGBA", tuple(np.ceil(span * 3).astype(int)))
        d = ImageDraw.Draw(layer)
        d.line(
            [tuple(q) for q in (points - origin) * 3],
            fill=color,
            width=int(3 * width),
            joint="curve",
        )
        layer = layer.resize(
            tuple(np.maximum(1, np.rint(span * self.scale)).astype(int)),
            Image.Resampling.LANCZOS,
        )
        self.image.paste(layer, tuple(np.rint(origin * self.scale).astype(int)), layer)

    def arrow(self, start, end, weight=16):
        a, b = np.array(start), np.array(end)
        v = (b - a) / np.linalg.norm(b - a)
        u = np.array([-v[1], v[0]])
        for width, ink in [(weight + 6, "#362f3b"), (weight, WHITE)]:
            self.stroke([a, b - v * 6], width, ink)
            self.stroke([b - v * 48 + u * 32, b, b - v * 48 - u * 32], width, ink)

    def wind(self, start, end, phase, weight, heat=False):
        a, b = np.asarray(start), np.asarray(end)
        length = np.linalg.norm(b - a)
        if length < 16:
            return
        v = (b - a) / length
        u = np.array([-v[1], v[0]])
        k = min(1, length / 95)
        points = np.array(
            [
                a,
                b - v * 10 * k,
                b - v * 46 * k + u * 27 * k,
                b,
                b - v * 46 * k - u * 27 * k,
            ]
        )
        # Paint both paths together per layer so the arrowhead joins the shaft.
        pad = 23
        origin = np.floor(points.min(0)) - pad
        span = np.ceil(points.max(0) - origin + pad).astype(int)
        layer = Image.new("RGBA", tuple(3 * span))
        d = ImageDraw.Draw(layer)
        for width, ink in [
            (weight + 14, "#822e12" if heat else "#102948"),
            (weight, "#ff9c26" if heat else "#68defa"),
        ]:
            pts = [tuple(q) for q in (points - origin) * 3]
            d.line(pts[:2], ink, round(3 * width * k))
            d.line(pts[2:], ink, round(3 * width * k), joint="curve")
            for x, y in pts:
                r = width * k * 1.5
                d.ellipse((x - r, y - r, x + r, y + r), ink)
        for pos in np.arange((phase % 1) * 106, length - 37, 106):
            d.line(
                [
                    tuple((a - origin + v * r) * 3)
                    for r in [pos, min(length - 37, pos + 41)]
                ],
                "#f5ffff",
                max(1, round(24 * k)),
            )
        layer = layer.resize(
            tuple(np.maximum(1, np.rint(span * self.scale).astype(int))),
            Image.Resampling.LANCZOS,
        )
        self.image.paste(layer, tuple(np.rint(origin * self.scale).astype(int)), layer)

    def ring(self, point, radii, age=10, remaining=999):
        a = np.linspace(0, 2 * np.pi, 101)
        self.stroke(
            np.stack([np.cos(a), np.sin(a)], 1)
            * np.asarray(radii)
            * bounce("name", age, remaining)
            + point,
            11,
            "#ff4737",
        )

    def dimension(self, start, end, inches, cm, xy, age=10, remaining=999):
        a, b = np.asarray(start, float), np.asarray(end, float)
        u = b - a
        tick = np.array([-u[1], u[0]]) * 16 / max(0.01, np.linalg.norm(u))
        tip = a + u * min(1, max(0, (age + 1) / 5))
        for width, color in [(10, BROWN), (5, GOLD)]:
            for l, r in [(a, tip), (a - tick, a + tick), (tip - tick, tip + tick)]:
                self.stroke([l, r], width, color)
        self.label(inches, "inch", xy, age - 4, remaining)
        self.label(cm, "cm", (xy[0], xy[1] + 64), age - 4, remaining)
