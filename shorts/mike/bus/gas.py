"""Advected multilayer density fields. Additive fire and tinted extinction in camera space."""

from stage import *


def field(t, smoke=False, n=256, detail=6):
    y, x = np.mgrid[0 : n * 2, 0:n].astype("f") / n
    x = x * 2 - 1
    rng = np.random.default_rng(180)

    def noise(x, y, f):
        a = rng.standard_normal((128, 128), dtype="f")
        return cv2.remap(a, x * f + 48, y * f + 48, cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)

    z = y - t * (0.46 if smoke else 1.55)
    u = x + 0.16 * noise(x, y * 0.54 - t * 0.51, 2.5) + 0.06 * noise(x, z * 0.76, 6)
    v = z + 0.12 * noise(x, z * 0.71, 3)
    f = sum(0.6**i * noise(u + 0.025 * t * i, v * 0.7, 5 * 2**i) for i in range(detail))
    out = np.ones((*x.shape, 4), np.float32)
    if smoke:
        a = np.clip((0.94 - abs(x) * 1.25 - (y - 1) ** 2 * 0.78 + f * 0.21) * 1.5, 0, 1)
        a *= np.clip((1 - abs(x)) * 6, 0, 1) * np.clip((2 - y) * 4, 0, 1) * np.clip(y * 5, 0, 1)
        out[:, :, :3] = np.maximum(0.01, 0.1 + 0.05 * f)[:, :, None] * np.array([0.8, 0.87, 1.1])
        out[:, :, 3] = a
    else:
        heat = 1.12 - y * 0.75 - abs(u) * 1.19 + 0.31 * f + 0.07 * np.sin(10 * t + 9 * u)
        heat *= np.clip((1 - abs(x)) * 8, 0, 1) * np.clip((2 - y) * 5, 0, 1) * np.clip(y * 10, 0, 1)
        h = np.clip(heat, 0, 1)
        out[:, :, 0] = h**1.25 * 7.3
        out[:, :, 1] = h**2.1 * 3.42 + 0.08 * h
        out[:, :, 2] = h**5 * 0.67
        out[:, :, 3] = 1
    return out


def layer(p, w, h, smoke=False, par=None, angle=0, seed=0, detail=6, jets=False):
    n = 256 if state.full else 128
    im = bpy.data.images.new("gas", n, 2 * n, alpha=True, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    m = bpy.data.materials.new("gas")
    m.use_nodes = True
    m.cycles.emission_sampling = "NONE"
    a = node(m, "TexImage")
    a.image = im
    tr = node(m, "BsdfTransparent")
    em = node(m, "Emission")
    wire(m, a, em)
    if smoke:
        op = node(m, "MixShader")
        wire(m, a, op, 1, 0)
        wire(m, tr, op, 0, 1)
        wire(m, em, op, 0, 2)
    else:
        op = node(m, "AddShader")
        wire(m, em, op)
        wire(m, tr, op, 0, 1)
    wire(m, op, m.node_tree.nodes["Material Output"])
    o = mesh(p, [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [(0, 1, 2, 3)], m, par)
    uv = o.data.uv_layers.new()
    for l, v in zip(uv.data, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        l.uv = v
    o.rotation_euler.z = angle
    o.visible_shadow = False
    o.visible_diffuse = False

    def step(t):
        a = rising(t + seed, smoke, n) if jets else field(t + seed, smoke, n, detail)
        im.pixels.foreach_set(a.ravel())
        im.update()

    return o, step


if __name__ == "__main__":
    for deep in (False, True):
        reset()
        box((0, 0, -0.05), (12, 12, 0.1), mat("363943", 0.24, 0.27, grain=6))
        lamp((0, -0.3, 0.58), 140, "ff7727", 0.48)
        cam((1, -5, 1.12), (0, 0, 1.6), 44)
        ls = [layer((0, 0.32, 0.5), 3.8, 4, True), layer((0, 0, 0), 2.5, 3, detail=6 if deep else 3)]
        if deep:
            ls.append(layer((0.1, -0.35, 0.02), 2.3, 2.1, seed=4, angle=0.47))
        for i in range(3):
            for o, f in ls:
                f(i * 0.12)
            print("test", deep, render(W / f"test{int(deep)}{i}.jpg"), flush=True)


def rising(t, smoke, n):
    """Exterior flame jets, each with its own height, shear and narrowing tips."""
    y, x = np.mgrid[0 : 2 * n, 0:n].astype("f") / n
    x = x * 2 - 1
    rng = np.random.default_rng(1573)
    out = np.ones((*x.shape, 4), "f")

    def noise(scale, rate):
        a = rng.standard_normal((128, 128), dtype="f")
        return cv2.remap(
            a,
            x * scale + 45,
            (y - rate * t) * scale * 0.84 + 50,
            cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_WRAP,
        )

    if smoke:
        f = (
            0.49 * noise(5, 0.51)
            + 0.28 * noise(12, 0.54)
            + 0.16 * noise(24, 0.61)
            + 0.07 * noise(57, 0.67)
        )
        width = 0.17 + 0.37 * y
        mass = 0.87 - abs(x + 0.095 * y + 0.063 * f) / width + 0.33 * f
        opacity = np.clip(mass * 2.25, 0, 1) * np.clip(y * 6, 0, 1) * np.clip((2 - y) * 2.67, 0, 1)
        light = np.array((0.005, 0.007, 0.009)) + np.clip(0.57 + 0.45 * f, 0, 1)[
            ..., None
        ] ** 2 * np.array([0.025, 0.033, 0.042])
        out[:, :, :3] = light + np.exp(-y[..., None] * 7) * [0.41, 0.072, 0.009]
        out[:, :, 3] = opacity * np.clip((1 - abs(x)) * 11, 0, 1)
        return out
    v = (
        noise(13, 1.38) * 0.57
        + noise(29, 1.72) * 0.33
        + noise(64, 1.84) * 0.15
        + noise(136, 2.2) * 0.085
    )
    heat = np.zeros_like(x)
    # Small overlapping jets without closed isotherms across the plume.
    for j in range(21):
        origin = -0.865 + 0.086 * j
        phase = rng.uniform(-3.14, 3.14)
        col = int((origin + 1) * 0.5 * n)
        region = np.s_[:, max(0, col - n // 6) : col + n // 6]
        xx = x[region]
        yy = y[region]
        high = (1 - 0.48 * abs(origin)) * (
            1.28
            + 0.32 * sin(7 * t + phase * 9)
            + 0.24 * cos(11 * t + phase)
            + 0.155 * sin(13 * t + 3 * j)
        )
        level = yy / high
        centre = (
            origin
            + yy
            * (
                0.054 * np.sin(yy * 6 - 6 * t + phase)
                + 0.052 * np.sin(yy * 9 - 9 * t + 4 * phase)
                - 0.049
            )
            + v[region] * 0.019
        )
        width = np.maximum(0.003, (0.122 + 0.04 * sin(j * 2)) * (1 - level) + 0.012)
        strength = np.clip(1.10 - level + 0.085 * v[region], 0, 1) * np.clip(
            1.25 - np.abs(xx - centre) / width, 0, 1
        )
        heat[region] = np.maximum(heat[region], strength)
    heat *= np.clip(y * 7, 0, 1) * np.clip((1 - abs(x)) * 12, 0, 1) * np.clip((2 - y) * 7, 0, 1)
    out[:, :, 0] = heat**0.86 * 5.24
    out[:, :, 1] = heat**1.94 * 1.82
    out[:, :, 2] = heat**4 * 0.29
    return out
