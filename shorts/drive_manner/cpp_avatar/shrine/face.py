"""Sculpt the two attendants and build expression grids in rest-space mm."""

import io

from PIL import Image

from fabric import bell, col, cos, mix, norm, np, pi, sin, smooth, surface, vec
from model import array, bounds


def sculpt(p, a, section):
    x, y, z = p.T
    # Continuous through the seam between the back of the head and the face.
    if a:
        scale = np.interp(
            y,
            [1487, 1492, 1498, 1508, 1518, 1530, 1550, 1570, 1600, 1700],
            [0.83, 0.78, 0.76, 0.79, 0.82, 0.87, 0.935, 0.962, 0.96, 0.96],
        )
        y = y + 6 * smooth(1580, 1515, y)
    else:
        scale = np.interp(
            y,
            [1478, 1483, 1489, 1495, 1501, 1513, 1525, 1544, 1560, 1580, 1700],
            [1.35, 1.4, 1.345, 1.23, 1.14, 1.039, 1.02, 1.032, 1.018, 1, 1],
        )
        y = y + 12 * smooth(1585, 1478, y)

        # Round off the old jaw corners with an oval fitted to the
        # actual ring widths. Blend out before the ears and the chin seam.
        h = np.clip(y - 1490.5, 0, 115)
        oval = 76 * np.sqrt(1 - (1 - h / 115) ** 1.71)
        width = np.interp(p[:, 1], section[:, 1], section[:, 0])
        scale += (
            (oval / np.maximum(width, 1) - scale)
            * smooth(0.6, 2.6, h)
            * smooth(82, 59, h)
        )
    x = x * scale
    e, lip = (1582, 1529) if a else (1576, 1524)
    r = abs(x)
    # Soften the bridge; keep the tip just ahead of the lips in profile.
    z = z - (1.1 if a else 6.2) * bell(x / 12) * bell((y - e + 24) / 13) * smooth(
        55, 85, z
    )
    z -= 2.3 * bell((y - (1494 if a else 1491)) / 5.7) * smooth(52, 85, z)
    # Almost ruled patches keep the moving lids and mouth flush during blends.
    eye = (
        smooth(7, 15, r)
        * smooth(68, 56, r)
        * smooth(27, 16, abs(y - e))
        * smooth(20, 46, z)
    )
    z += eye * (orbit(r, y - e) - z)
    mouth = (
        smooth(30, 22, r)
        * smooth(-22, -16, y - lip)
        * smooth(18, 10, y - lip)
        * smooth(48, 73, z)
    )
    z += 0.86 * mouth * (lip_depth(x, y - lip) - z)
    return vec(x, y, z)


def orbit(x, h):
    return 78.2 - 0.37 * (x - 32) - 0.026 * h - 0.0018 * h * h - 6 * smooth(45, 58, x)


def lip_depth(x, h):
    return 94 + 0.29 * h - 0.026 * x * x / (1 + 0.0021 * x * x)


def uv(p):
    return vec(0.5 + p[..., 0] / 180, (1705 - p[..., 1]) / 230)


def complexion(actor, e, lip):
    # One UV field for the moving skin and the face, free of the old fringe shadow.
    u, v = surface(767, 767)
    x, y = (u - 0.5) * 180, 1705 - v * 230
    r = abs(x)
    c = mix(
        col("fbe0d0"),
        col("f8c3ae"),
        0.43 * smooth(49, 77, r) + 0.42 * smooth(e + 13, e + 54, y),
    )
    c = mix(
        c,
        col("f07979"),
        (0.34 if actor.a else 0.27) * bell((r - 43) / 17) * bell((y - e + 19) / 9),
    )
    c = mix(c, col("eb906e"), 0.26 * bell((r - 35) / 17) * bell((y - e - 12) / 6))
    c = mix(c, col("fff3df"), 0.69 * bell((r - 43) / 2.25) * bell((y - e + 16) / 0.59))
    c = mix(c, col("ffd9c1"), 0.85 * bell((r - 38) / 0.8) * bell((y - e + 16.6) / 0.53))
    c = mix(c, col("fff8e7"), 0.73 * bell((x + 2) / 1.86) * bell((y - e + 23) / 4.1))
    c = mix(c, col("ee9275"), 0.45 * bell(x / 3.1) * bell((y - e + 31) / 1.8))
    c = mix(c, col("ef7874"), 0.32 * bell(x / 12.8) * bell((y - lip) / 3.1))
    c = mix(c, col("d57c68"), 0.25 * bell(x / 6) * bell((y - lip + 6) / 1.1))
    # Soft falloff below the fringe and just inside both temple locks.
    edge = (
        (1605 + 3 * cos(0.19 * x))
        if actor.a
        else (1641 - 0.76 * abs(x - 24) - 0.09 * x)
    )
    shadow = 0.205 * smooth(-11, 2, y - edge) * smooth(e + 13, e + 27, y)
    shadow += 0.13 * smooth(52, 67, r)
    c = mix(c, col("e38e74"), shadow)
    out = io.BytesIO()
    Image.fromarray(c.astype("u1")).save(out, format="PNG")
    im = next(im for im in actor.doc["images"] if im["name"].endswith("complexion"))
    im["bufferView"] = actor.buffer(out.getvalue())


class Features:
    """Replace primitives in place, preserving node names, bind indices and weights."""

    def __init__(self, actor):
        self.actor = actor
        self.a = actor.a
        self.e, self.lip = (1582, 1529) if self.a else (1576, 1524)
        self.mesh = {int(m["name"][:2]): m for m in actor.doc["meshes"]}
        self.skin = self.mesh[1]["primitives"][2]["material"]
        self.iris = self.mesh[20 if self.a else 21]["primitives"][-1]["material"]
        for i in self.mesh:
            if 20 <= i <= 26:
                self.mesh[i]["primitives"] = []
        self.parts = {}

    def grid(self, i, n, m, draw, mat=None, flip=False):
        # draw(u,v,key) returns position, sRGB and optionally texture coordinates.
        u, v = surface(n, m)
        p, c, *tex = draw(u, v, "")
        rgb = np.broadcast_to(c, p.shape) / 255
        rgba = np.dstack(
            (
                np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4),
                np.ones_like(u),
            )
        )
        normal = norm(vec(p[..., 0] / 102, (p[..., 1] - 1590) / 380, 1))
        k = np.arange(u.size).reshape(u.shape)[:-1, :-1]
        tri = (k[..., None] + [0, 1, n + 1, n + 1, 1, n + 2]).reshape(-1, 3)
        if flip:
            tri = tri[:, ::-1]
        attrs = [p, normal, np.round(rgba * 65535), *tex]
        for key in self.mesh[i].get("extras", {}).get("targetNames", []):
            attrs.append(draw(u, v, key)[0] - p)
        self.parts.setdefault((i, mat), []).append(
            (tri, [a.reshape(u.size, -1) for a in attrs])
        )

    def finish(self):
        a = self.actor
        for (i, mat), parts in self.parts.items():
            offset = 0
            idx = []
            for t, attrs in parts:
                idx.append(t + offset)
                offset += len(attrs[0])
            assert offset < 65536
            p, n, c, *rest = [
                np.concatenate(v) for v in zip(*(attrs for _, attrs in parts))
            ]
            attr = {
                "POSITION": a.attribute(p * 0.001, position=True),
                "NORMAL": a.attribute(n),
                "COLOR_0": a.attribute(c, 5123, normalized=True),
                "JOINTS_0": a.attribute(np.tile([5, 0, 0, 0], (offset, 1)), 5121),
                "WEIGHTS_0": a.attribute(np.tile([1, 0, 0, 0], (offset, 1))),
            }
            if mat is not None:
                attr["TEXCOORD_0"] = a.attribute(rest.pop(0))
            pr = {
                "attributes": attr,
                "indices": a.attribute(np.concatenate(idx).reshape(-1, 1), 5123),
                "material": a.mat if mat is None else mat,
            }
            if rest:
                pr["targets"] = [
                    {"POSITION": a.attribute(v * 0.001, position=True)} for v in rest
                ]
            self.mesh[i]["primitives"].append(pr)

    def eye(self, s):
        lid = 22 if s == 1 else 23
        iris = (20 if s == 1 else 26) if self.a else 21
        blink = "blinkLeft" if s == 1 else "blinkRight"
        start, span = (15.6, 39.6) if self.a else (15, 41)

        def pos(x, h, z):
            return vec(s * x, self.e + h, orbit(x, h) + z)

        def rim(t, key, upper):
            f = np.maximum(sin(pi * t), 0) ** (0.69 if self.a else 0.76)
            base = (t - 0.5) * (1.3 if self.a else 2.5) - 0.95
            if key in (blink, "smilingEyes", "bow"):
                return (
                    base
                    + (3 if key == "smilingEyes" else -3) * f
                    + (-0.42 if upper else 0.42)
                )
            h = base + f * (
                (13.7 if self.a else 12.25) if upper else (-9.2 if self.a else -8.9)
            )
            if key in ("angry", "firm", "haa"):
                h += (1 if key != "firm" else 0.56) * (
                    (t - 0.5) * 7.2 + (-3.1 if upper else 0.7) * f
                )
            if key in ("sad", "troubled"):
                h += (1 - t * 2) * 3.3 + (-2 if upper else 1.2) * f
            if key == "happy":
                h += (-2 if upper else 5.5) * f
            if key == "relaxed":
                h += (-4.7 if upper else 1.4) * f
            if key == "surprised":
                h += (4.1 if upper else -2.9) * f
            if key == "lookUp":
                h += f
            if key == "lookDown":
                h -= f
            return h

        def white(t, v, key):
            f = sin(pi * t) ** 0.6
            h = (2 * v - 1) * 17.5 * f + (t - 0.5) * 2
            c = mix(col("fffdfa"), col("e8c6c0"), 0.8 * (2 * t - 1) ** 4)
            return pos(start + span * t, h, 0.44), mix(
                c, col("b2a4b8"), 0.72 * smooth(0.56, 0.94, v)
            )

        self.grid(20 if not self.a else iris, 54, 14, white)

        def pupil(u, v, key):
            r = 0.0001 + v * 0.9999
            x = r * cos(2 * pi * u)
            y = r * sin(2 * pi * u)
            size = 0.82 if key in ("surprised", "haa") else 1
            dx = {"lookLeft": 4.1, "lookRight": -4.1}.get(key, 0)
            h = 1.25 + y * 13.75 * size + {"lookUp": 3, "lookDown": -3}.get(key, 0)
            z = 0.16 if key in (blink, "bow", "smilingEyes") else 1.07
            return (
                pos(34.3 + s * dx + x * (12.65 if self.a else 11.65) * size, h, z),
                col("fff4e5" if self.a else "ebdaec"),
                vec(0.5 + 0.5 * s * x, 0.5 - 0.5 * y),
            )

        self.grid(iris, 60, 15, pupil, self.iris, s == 1)
        for upper in (True, False):

            def cover(t, v, key, upper=upper):
                h = rim(t, key, upper)
                end = 21 if upper else -20
                p = pos(start + span * t, h * (1 - v) + end * v, 1.67 - 0.07 * v)
                # Fade the outer edge into the actual skin at the orbital boundary.
                p[..., 2] -= smooth(17.6, 20, abs(p[..., 1] - self.e)) * 4
                return p, col("ffffff"), uv(p)

            self.grid(lid, 56, 12, cover, self.skin, (s < 0) == upper)

            def line(t, v, key, upper=upper):
                h = rim(t, key, upper)
                if upper:
                    w = (
                        0.22
                        + 3.15 * sin(2.69 * t) ** 0.79
                        + 1.2 * bell((t - 0.88) / 0.15)
                    ) * (1 - 0.64 * smooth(0.94, 1, t))
                    c = mix(col("281720"), col("683a3a"), 0.6 * v**4)
                else:
                    w = 0.14 + 1.05 * t**2
                    c = mix(col("db9076"), col("4a252b"), 0.12 + 0.88 * t)
                z = (
                    2.24
                    if upper
                    else (0.25 if key in (blink, "bow", "smilingEyes") else 2.02)
                )
                return pos(
                    start + span * t, h + w * (v - (0.33 if upper else 0.8)), z
                ), c

            self.grid(lid, 56, 4, line)

        def crease(t, v, key):
            q = 0.09 + 0.78 * t
            return pos(
                start + span * q,
                rim(q, key, True)
                + 3.6
                + 2 * sin(pi * t)
                + 0.79 * (v - 0.5) * sin(pi * t),
                2.1,
            ), mix(col("e6a38b"), col("97504a"), sin(pi * t))

        self.grid(lid, 38, 2, crease)
        for j in range(5):

            def lash(t, v, key, j=j):
                q = 0.951 - 0.058 * j
                x = start + span * q + (6.1 - 0.78 * j) * t
                h = (
                    rim(q, key, True)
                    + 1.05
                    + (2.6 + 0.39 * j) * t
                    - 1.25 * sin(t * pi)
                    + (v - 0.5) * (3.1 - 0.39 * j) * (1 - t)
                )
                return pos(x, h, 2.34), col("2a1821")

            self.grid(lid, 16, 2, lash)

        def brow(t, v, key):
            arc = sin(pi * t**1.08)
            x = 13 + 46 * t
            h = 22.6 + (5.8 if self.a else 4.55) * arc + 0.9 * t
            if key in ("angry", "firm", "haa"):
                h += (-9 + 15 * t - 1.7 * arc) * (
                    0.6 if key == "firm" else (0.9 if self.a else 1.12)
                )
            if key in ("sad", "troubled", "bow"):
                h += 7 - 13 * t - 2 * arc
            if key == "happy":
                h += 2 * arc + 1
            if key == "surprised":
                h += 7 + 2 * arc
            if key == "relaxed":
                h -= 1.8
            h += (v - 0.5) * (
                0.12 + 3.1 * sin(pi * t**0.71) ** 0.59 * (1.26 - 0.62 * t)
            )
            y = self.e + h
            z = self.depth(x, y)
            return vec(s * x, y, z + 2.45), mix(col("3a2229"), col("74403a"), 0.48 * v)

        self.grid(24, 48, 5, brow)

    def depth(self, x, y):
        # Interpolate the front grid of 87 horizontal rings.
        p = self.front
        rows = np.interp(y, p[:, 0, 1], np.arange(len(p)))
        i = np.minimum(rows.astype(int), len(p) - 2)

        def row(j):
            a = p[j]
            k = np.clip((a[..., 0] < x[..., None]).sum(-1) - 1, 0, 95)
            b, c = p[j, k], p[j, k + 1]
            return b[..., 2] + (c[..., 2] - b[..., 2]) * (x - b[..., 0]) / (
                c[..., 0] - b[..., 0]
            )

        return row(i) * (1 - rows + i) + row(i + 1) * (rows - i)

    def mouth(self):
        # Half width, centre height, corner lift, aperture and roundness.
        shapes = {
            "": (15.2 if self.a else 16.3, 0, 2.05 if self.a else 1.55, 0.05, 0.77),
            "aa": (21.7, -2, 0.8, 24, 0.7),
            "ih": (21.8, 0, 2.35, 7.5, 0.88),
            "ee": (20, -1, 2, 12.6, 0.81),
            "ou": (8.1, 0, 0, 9, 0.57),
            "oh": (10.5, -1, 0, 18, 0.6),
            "happy": (20.7, 0, 6.2, 7 if self.a else 3, 0.87),
            "angry": (17, -1, -2.3, 1.65, 0.87),
            "haa": (18, -1, -2, 6, 0.82),
            "firm": (16, 0, -1, 0.14, 0.92),
            "press": (15, 0, 0, 0.04, 0.9),
            "sad": (14, 0, -2, 0.05, 0.91),
            "troubled": (16, 0, -0.7, 0.08, 0.81),
            "bow": (14, 0, 1, 0.05, 0.81),
            "relaxed": (15, 0, 2.8, 0.05, 0.81),
            "surprised": (9, -1, 0, 13, 0.6),
        }
        for plane in ("inside", "teeth", "tongue", "top", "bottom", "gloss"):

            def draw(u, v, key, plane=plane):
                width, h, rise, gap, power = shapes[key]
                t = -cos(pi * u)
                f = np.maximum(0, 1 - t * t)
                x = t * width
                mid = (
                    h
                    + rise * (0.55 * t * t + 0.45 * t**4)
                    + (0.85 * t if key == "troubled" else 0)
                )
                opening = gap * f**power
                top = mid + 0.38 * opening
                w = f**0.65
                z = 0.86
                if plane == "inside":
                    y = top - v * opening
                    c = mix(col("692433"), col("b84b55"), v)
                if plane == "teeth":
                    y = top - v * min(3.65, 0.28 * gap) * smooth(0.94, 0.6, abs(t)) * (
                        1 - 0.28 * t * t
                    )
                    z += 0.14
                    c = mix(col("e5bdb8"), col("fff6ed"), smooth(0.02, 0.55, v))
                if plane == "tongue":
                    y = top - opening + (1 - v) * opening * (0.45 - 0.23 * t * t)
                    z += 0.14
                    c = mix(col("d86571"), col("ffaba0"), v)
                if plane == "top":
                    y = top + (v - 0.21) * (
                        0.25 + w * (2.4 + 0.65 * bell((abs(t) - 0.29) / 0.2))
                    )
                    c = mix(col("682833"), col("ea8a82"), smooth(0.29, 1, v))
                    z += 0.37
                if plane == "bottom":
                    y = top - opening - (v - 0.17) * (0.22 + 2.85 * w)
                    c = mix(col("9a3a45"), col("ffa69a"), smooth(0.03, 0.85, v))
                    z += 0.3
                if plane == "gloss":
                    y = (
                        top
                        - opening
                        - 1.38 * w
                        + (v - 0.5) * 0.68 * bell((t + 0.14) / 0.23)
                    )
                    c = col("ffdbbf")
                    z += 0.46
                return vec(x, self.lip + y, lip_depth(x, y) + z), c

            self.grid(25, 52, 8 if plane in ("inside", "top", "bottom") else 4, draw)

    def reshape(self):
        a = self.actor

        def data(i):
            return array(a.doc, a.buf, i)

        skin = self.mesh[1]["primitives"][2]["attributes"]
        section = data(skin["POSITION"]).reshape(87, 97, 3)[::-1, -1] * 1000
        for i in (1, 2, 8, 27):
            if i not in self.mesh:
                continue
            for pr in self.mesh[i]["primitives"]:
                attr = pr["attributes"]
                index = attr["POSITION"]
                p = data(index)
                src = p.astype(float) * 1000
                if i == 8:
                    src[:, 0] *= 1 - 0.195 * smooth(1420, 1468, src[:, 1])
                    q = src
                else:
                    q = sculpt(src, self.a, section)
                    if i == 1 and "TEXCOORD_0" in attr:
                        data(attr["TEXCOORD_0"])[:] = uv(q)
                        self.front = q.reshape(87, 97, 3)[::-1]
                    if i == 1 and pr is self.mesh[i]["primitives"][0]:
                        # Preserve clearance to the outline shell where the face
                        # is flattened for the eyes.
                        q[:, 2] -= (
                            1.25
                            * smooth(68, 58, abs(q[:, 0]))
                            * smooth(18, 60, q[:, 2])
                            * smooth(25, 19, abs(q[:, 1] - self.e))
                            * smooth(6, 14, abs(q[:, 0]))
                        )
                    if i == 1 and pr is self.mesh[i]["primitives"][3]:
                        q[:, 2] -= (
                            3
                            * smooth(1545, 1564, q[:, 1])
                            * smooth(68, 56, abs(q[:, 0]))
                        )
                        q[:, 2] -= (
                            3
                            * smooth(38, 22, abs(q[:, 0]))
                            * smooth(1495, 1508, q[:, 1])
                        )
                    if i in (2, 27):
                        x, y, z = q.T
                        nose = abs(x) < 10
                        x[nose] *= 0.72
                        y[nose] = self.e - 30 + (y[nose] - np.mean(y[nose])) * 0.77
                        z[nose] = self.depth(x[nose], y[nose]) + 0.52
                        if i == 27:
                            y[~nose] -= 5
                            z[~nose] = self.depth(x[~nose], y[~nose]) + 2.2
                    for t in pr.get("targets", []):
                        delta = data(t["POSITION"])
                        delta[:, 1] *= 0.86
                        bounds(a.doc["accessors"][t["POSITION"]], delta)
                p[:] = q * 0.001
                bounds(a.doc["accessors"][index], p)

    def build(self):
        self.reshape()
        a = self.actor
        complexion(a, self.e, self.lip)
        for s in (1, -1):
            self.eye(s)
        self.mouth()
        self.finish()
