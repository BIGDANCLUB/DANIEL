"""A diamondback: one skinned tube along a path, a hinged head and a rattle."""

from paint import *
from set_bus import pipe


class Rattler:
    M, N = 190, 18

    def __init__(self, k=1.3):
        self.k = k
        M, N = self.M, self.N
        f = [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for i in range(M - 1) for j in range(N)]
        d = bpy.data.meshes.new("snake")
        d.from_pydata([(0, 0, 0)] * (M * N), [], f)
        d.polygons.foreach_set("use_smooth", [True] * len(f))
        u = np.linspace(0, 1, M)[:, None]
        q = np.arange(N)[None, :] / N * 2 * pi  # 0 is the spine
        w = np.abs(np.where(q > pi, q - 2 * pi, q)) / pi
        cell = np.abs((u * 24) % 1 - 0.5) * 2
        dia = cell * 0.52 + w * 1.05
        c = np.zeros((M, N, 3), "f") + np.array(col("b98f5c"), "f")
        c[dia < 0.62] = col("e9d3a4")
        c[dia < 0.52] = col("5a3a22")
        c[dia < 0.3] = col("8d6238")
        c[np.broadcast_to(w > 0.72, dia.shape)] = col("e8d8b4")
        band = np.broadcast_to(u < 0.075, dia.shape)
        c[band] = np.where((np.floor(u * 75) % 2 == 0)[..., None], np.array(col("efe6d2"), "f"), np.array(col("241c18"), "f")).repeat(N, 1)[band]
        a = d.color_attributes.new("Pattern", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.concatenate([c, np.ones((M, N, 1), "f")], -1).ravel())
        m = bpy.data.materials.new("Scales")
        m.use_nodes = True
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Roughness"].default_value = 0.5
        t = node(m, "VertexColor")
        t.layer_name = "Pattern"
        m.node_tree.links.new(t.outputs[0], p.inputs["Base Color"])
        d.materials.append(m)
        self.body = obj(d)
        self.head()
        self.rattle = obj()
        horn = mat("d9b981", 0.5)
        for j in range(7):
            s = 0.021 - 0.0018 * j
            ball((0, -0.011 * j, 0), (s * 1.3, 0.014, s), horn, self.rattle)

    def loft(self, rows, m, par, lid=True):
        """Rows of (y, half width, top, bottom). Superellipse sections."""
        n = 20
        v, f = [], []
        for y, w, a, b in rows:
            for j in range(n):
                q = 2 * pi * j / n
                c, s = cos(q), sin(q)
                z = (a if s > 0 else -b) * abs(s) ** 0.8
                v.append((w * math.copysign(abs(c) ** 0.8, c), y, z))
        for i in range(len(rows) - 1):
            for j in range(n):
                f.append((i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n))
        f += [tuple(range(n)), tuple((len(rows) - 1) * n + j for j in range(n))[::-1]]
        o = mesh((0, 0, 0), v, f, m, par)
        for q in o.data.polygons:
            q.use_smooth = len(q.vertices) == 4
        return o

    def head(self):
        h = self.h = obj()
        top, pale, pink = mat("a67a4a", 0.48, grain=60), mat("e3cfa3", 0.5), mat("d9808a", 0.35)
        self.up = obj(None, (0, 0, 0), h)
        self.loft([(0.03, 0.019, 0.017, 0.012), (0.012, 0.028, 0.02, 0.006), (-0.012, 0.037, 0.022, 0.003), (-0.04, 0.033, 0.0225, 0.002), (-0.066, 0.024, 0.02, 0.002), (-0.086, 0.017, 0.0155, 0.002), (-0.096, 0.009, 0.009, 0.001)], top, self.up)
        self.jaw = obj(None, (0, 0.012, -0.003), h)
        self.loft([(0.0, 0.026, 0.001, 0.011), (-0.024, 0.035, 0.001, 0.0125), (-0.056, 0.028, 0.001, 0.011), (-0.084, 0.018, 0.001, 0.0085), (-0.1, 0.008, 0.001, 0.005)], pale, self.jaw)
        ball((0, -0.05, 0.0015), (0.044, 0.085, 0.004), pink, self.jaw)
        ball((0, -0.035, -0.001), (0.05, 0.09, 0.004), pink, self.up)
        dark = mat("120d08", 0.2)
        for i in (-1, 1):
            ball((i * 0.0275, -0.045, 0.0105), (0.013, 0.017, 0.015), mat("e8a21c", 0.12, light=0.35), self.up)
            ball((i * 0.0325, -0.0465, 0.0105), (0.004, 0.0045, 0.013), dark, self.up)
            o = box((i * 0.0265, -0.045, 0.0195), (0.017, 0.028, 0.005), top, 0.002, self.up)
            o.rotation_euler = (0.12, i * 0.35, i * 0.25)
            ball((i * 0.0165, -0.079, 0.007), (0.004, 0.005, 0.004), dark, self.up)
            # Dark stripe behind the eye.
            o = box((i * 0.0335, -0.013, 0.0075), (0.003, 0.05, 0.008), mat("4a2f1c", 0.5), 0.001, self.up)
            o.rotation_euler.z = i * 0.1
        self.fangs = obj(None, (0, 0, 0), self.up)
        for i in (-1, 1):
            q = pipe([(i * 0.013, -0.078, 0.0), (i * 0.0135, -0.083, -0.014), (i * 0.0135, -0.078, -0.03)], 0.0032, "fbf7ea", self.fangs)
            for w, p in zip((1.2, 0.8, 0.1), q.data.splines[0].bezier_points):
                p.radius = w
        self.tongue = obj(None, (0, -0.092, 0.001), h)
        red = "3a1016"
        pipe([(0, 0.03, 0), (0, -0.014, 0.001), (0, -0.026, 0)], 0.0017, red, self.tongue)
        for i in (-1, 1):
            pipe([(0, -0.025, 0), (i * 0.004, -0.034, 0.001), (i * 0.009, -0.042, 0.004)], 0.0012, red, self.tongue)

    def radius(self, u):
        return np.interp(u, [0, 0.07, 0.3, 0.62, 0.86, 0.95, 1], [0.012, 0.019, 0.034, 0.036, 0.026, 0.019, 0.021]) * self.k

    def along(self, P, d, t=0, jaw=0.0, shake=1.0, flick=True, fang=None):
        """Skin the tube on a polyline from tail to neck, head facing d."""
        P = np.asarray(P, "f")
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        x = np.linspace(0, s[-1], self.M)
        P = np.stack([np.interp(x, s, P[:, k]) for k in range(3)], -1)
        for _ in range(3):
            P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        U = np.zeros_like(P)
        up = np.array([0, 0, 1.0])
        last = None
        for i in range(self.M):
            w = up if last is None else last * 0.85 + up * 0.15
            w = w - T[i] * w.dot(T[i])
            n = np.linalg.norm(w)
            w = w / n if n > 1e-3 else last
            U[i] = last = w
        S = np.cross(T, U)
        q = np.arange(self.N) / self.N * 2 * pi
        r = self.radius(np.linspace(0, 1, self.M))[:, None, None]
        v = P[:, None] + r * (np.cos(q)[None, :, None] * U[:, None] * 0.92 + np.sin(q)[None, :, None] * S[:, None])
        self.body.data.vertices.foreach_set("co", v.astype("f").ravel())
        self.body.data.update()
        d = V(d).normalized()
        q_ = (-d).to_track_quat("Y", "Z")
        self.h.location = V(P[-1]) + d * 0.012 * self.k
        self.h.rotation_euler = q_.to_euler()
        self.h.scale = (self.k * 1.12,) * 3
        self.jaw.rotation_euler.x = rad(58 * jaw)
        self.up.rotation_euler.x = -rad(30 * jaw)
        self.fangs.hide_render = jaw < 0.12
        for o in self.fangs.children:
            o.hide_render = jaw < 0.12
        out = flick and jaw < 0.1 and (t * 1.7) % 1 < 0.42
        for o in self.tongue.children:
            o.hide_render = not out
        self.tongue.rotation_euler.x = 0.5 * sin(t * 26)
        tail = V(P[0] - P[3]).normalized()
        self.rattle.location = V(P[0]) + tail * 0.006
        self.rattle.rotation_euler = ((-tail).to_track_quat("Y", "Z") @ Q((0, 0, 1), rad(17 * shake * sin(t * 71)))).to_euler()
        self.rattle.scale = (self.k,) * 3

    def coil(self, c, yaw, h, d, t=0, jaw=0.0, shake=1.0, reach=0.0):
        """Coiled on the ground at c, head at h looking along d."""
        c, h, d = V(c), V(h), V(d).normalized()
        k = self.k
        n = 84
        a = np.linspace(0, 1, n)
        th = rad(yaw) + a * 2 * pi * 2.35
        R = (0.23 - 0.12 * a) * k
        z = 0.036 * k + 0.062 * k * np.maximum(0, a - 0.35) / 0.65
        P = np.stack([c.x + R * np.cos(th), c.y + R * np.sin(th), c.z + z], -1)
        # Tail lifts beside the coil.
        lift = np.clip(1 - a / 0.1, 0, 1)
        P[:, 2] += 0.15 * k * lift**1.5
        P[:, 0] -= 0.05 * k * lift * np.cos(rad(yaw))
        p0 = V(P[-1])
        tan = V(P[-1] - P[-4]).normalized()
        back = V((-d.x, -d.y, 0))
        p1 = p0 + tan * 0.1 * k + V((0, 0, 0.1 * k * (1 - 0.6 * reach)))
        p2 = h - d * 0.13 * k + (back * 0.1 * k + V((0, 0, -0.02 * k))) * (1 - reach)
        bend = back.cross(V((0, 0, 1))) * 0.1 * k * (1 - reach)
        N = []
        for u in np.linspace(0, 1, 46)[1:]:
            q = (1 - u) ** 3 * p0 + 3 * u * (1 - u) ** 2 * (p1 + bend) + 3 * u * u * (1 - u) * (p2 - bend * 0.6) + u**3 * h
            N.append(q)
        self.along(np.r_[P, np.array(N)], d, t, jaw, shake)
