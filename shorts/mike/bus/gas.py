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
    o = mesh(
        p, [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [(0, 1, 2, 3)], m, par
    )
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
        ls = [
            layer((0, 0.32, 0.5), 3.8, 4, True),
            layer((0, 0, 0), 2.5, 3, detail=6 if deep else 3),
        ]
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
    # Transport sheets of hot gas upwards. The larger eddies pinch off the
    # tips, the fine ones corrugate the edge. Independent fuel pockets keep
    # the tip lengths irregular without changing the random field per frame.
    coarse = noise(4.8, 1.47)
    detail = (
        0.56 * noise(11, 1.68)
        + 0.32 * noise(25, 1.81)
        + 0.2 * noise(51, 1.94)
        + 0.12 * noise(88, 1.99)
    )
    swirl = 0.048 * coarse + 0.034 * detail
    velocity = 0.5 * noise(7, 1.52) + 0.44 * detail
    heat = np.zeros_like(x)
    opacity = np.zeros_like(x)
    for j in range(17):
        broad = j < 6
        origin = (-0.74 + 0.284 * j if broad else -0.85 + 0.168 * (j - 6)) + rng.uniform(
            -0.055, 0.055
        )
        col = int((1 + origin) * n / 2)
        sl = np.s_[:, max(0, col - n // 3) : col + n // 3]
        xx, yy = x[sl], y[sl]
        phase = rng.uniform(-math.pi, math.pi)
        height = (1 - 0.33 * abs(origin)) * (
            rng.uniform(1.18, 1.64) if broad else rng.uniform(0.61, 1.27)
        )
        width = rng.uniform(0.185, 0.272) if broad else rng.uniform(0.066, 0.124)
        z = yy[:, 0:1]
        drift = phase + 6.5 * t - 4.2 * z
        centre = origin + z * (0.046 * np.sin(drift) + 0.021 * np.sin(2.28 * drift + phase) - 0.041)
        level = yy / (
            height * (1 + 0.213 * np.sin(drift + phase) + 0.082 * np.cos(11 * t + 5 * phase))
        )
        d = abs(xx - centre + swirl[sl] * (0.58 + 0.44 * yy))
        core = d / (width * np.maximum(0.105, 1.08 - 0.94 * level**1.64))
        f = velocity[sl]
        mass = np.minimum(1.04 - core + 0.29 * f, (1 - level + 0.15 * f) * 2.86)
        dens = np.clip(1.66 * mass + 0.22, 0, 1)
        temp = np.clip(1.075 - 0.71 * level - 0.30 * core + 0.18 * f, 0, 1)
        np.maximum(heat[sl], temp * dens, out=heat[sl])
        np.maximum(opacity[sl], dens, out=opacity[sl])
    # Separate extinction from temperature, so even the soft edges of a
    # bright lobe remain amber. Deep red is confined to detached cool tips.
    q = heat / np.maximum(0.001, opacity)
    q = np.clip(q + 0.075 * (1 - y), 0, 1)
    fade = (
        np.clip((y + 0.062 * detail - 0.047) * 5.5, 0, 1)
        * np.clip((1 - abs(x)) * 5, 0, 1)
        * np.clip((2 - y) * 5, 0, 1)
    )
    power = (
        opacity
        * fade
        * (0.63 + 0.33 * np.clip(velocity + 0.37, 0, 1))
        * np.clip(0.35 + 0.95 * q, 0, 1)
    )
    out[:, :, 0] = power * (0.69 + 2.58 * q + 1.36 * q**4)
    out[:, :, 1] = power * (0.025 + 1.03 * q**1.32 + 1.51 * q**4)
    out[:, :, 2] = power * (0.003 + 0.028 * q + 0.29 * q**7)
    return out
