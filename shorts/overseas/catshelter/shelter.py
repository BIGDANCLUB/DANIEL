"""Hinged and removable layers in a long-axis section. Entrance on -X."""

from cat import at, cos, np, ry, sin, unit

X, Y, H = 0.36, 0.226, 0.396
DOOR = 0.186
BIG = 0.342
RISE = 0.091
PAL = 0.089
FLOOR = 0.042


def board(s, c, d, g=15):
    m = s.mat(c, d, 0.87, g)
    if not hasattr(s, "boards"):
        s.boards = set()
    if s.weather == "winter":
        # Moon-facing shell. Retain two tones even when the fence is in shade.
        palette = {
            15: ("e0efff", "a4c4e5"),
            16: ("b9daf6", "739bc7"),
            17: ("4ed4ca", "158899"),
            18: ("a4f5e2", "4ec3c2"),
            19: ("f4e7dc", "b2a5b5"),
            20: ("efb65e", "b07046"),
            21: ("85dedb", "398d9a"),
            22: ("e9ae70", "966254"),
            23: ("ffc979", "bd7e58"),
            24: ("9dd6ef", "78aacd"),
            25: ("63c5cf", "377e99"),
            26: ("6984b3", "35466b"),
            27: ("7ba8cc", "53739d"),
            28: ("f6fcff", "d2ebff"),
        }
        if g in palette:
            a, b = palette[g]
            s.materials[m][:12] = list(bytes.fromhex(a + b)) * 2
    s.boards.add(m)
    return m


def pallet(s):
    wood = board(s, "e9a159", "a3593b", 22)
    top = board(s, "ffc170", "be7444", 23)
    for x in [-0.336, 0, 0.336]:
        for y in [-0.186, 0.186]:
            s.box((x, y, 0.036), (0.068, 0.09, 0.072), wood)
    for x in np.linspace(-0.372, 0.372, 8):
        s.box((x, 0, 0.080), (0.099, 0.56, 0.018), top)


def bedding(
    s, p=(0, 0, 0), size=(0.264, 0.146, 0.079), hay=False, wet=0, seed=44, volume=1
):
    # Interleaved stalks, some bent and some broken.
    rng = np.random.default_rng(seed)

    def tint(a, b):
        return bytes(
            np.rint(
                np.array(list(bytes.fromhex(a))) * (1 - wet)
                + np.array(list(bytes.fromhex(b))) * wet
            ).astype("uint8")
        ).hex()

    cols = (
        ["f6c053", "ffde7d", "e69739", "ffe7a1"]
        if not hay
        else ["e5bf58", "f8d27e", "c59742", "eee594"]
    )
    mats = [
        s.mat(
            tint(c, "78734a" if j % 2 else "a18c56"),
            "ae632d" if wet < 0.4 else "5b5443",
            0.22,
            9,
            warm=0.5,
        )
        for j, c in enumerate(cols)
    ]
    w, d, h = size
    h = h * volume * (1 - wet * 0.53)
    with at(s, p):
        s.box((0, 0, h * 0.34), (2 * w, 2 * d, h * 0.65), mats[0])
        # Batch a few hundred straws into four meshes.
        from look import BOX, NORMAL, QUADS, SIDES

        for j, m in enumerate(mats):
            count = 94
            a, b, angle, z = rng.uniform(-1, 1, (4, count))
            a *= w * 0.94
            b *= d * 0.99
            side = np.arange(count) < 32
            b[side] = -d
            z = np.where(side, (z + 1) * 0.36, 0.72 + 0.205 * z) * h
            angle = np.where(side, angle * 0.3, angle * 2.6)
            v = np.stack(
                [
                    np.cos(angle),
                    np.sin(angle),
                    rng.uniform(-0.49, 0.49, count) * (1 - wet * 0.88),
                ],
                1,
            )
            v = unit(v)
            e = unit(np.cross(v, [0, 0, 1]))
            rot = np.stack([v, e, np.cross(v, e)], 1)
            length = rng.uniform(0.046, 0.127, (count, 1))
            thick = 0.007 * (0.75 + volume * 0.25)
            sz = np.hstack([length, np.full((count, 2), thick)])
            pos = (
                np.stack([a, b, z], 1)[:, None, :]
                + (BOX[SIDES.ravel()] * sz[:, None, :]) @ rot
            )
            pos[:, :, 0] = np.clip(pos[:, :, 0], -w, w)
            pos[:, :, 1] = np.clip(pos[:, :, 1], -d - 0.009, d)
            pos[:, :, 2] = np.maximum(pos[:, :, 2], 0.001)
            s.mesh(
                pos,
                NORMAL @ rot,
                (QUADS + np.arange(count)[:, None, None] * 24).reshape(-1, 3),
                m,
            )


def endwall(s, x, y, z, h, m, w, sill, high, cut=False):
    if not w:
        s.box((x, y if cut else 0, z + h / 2), (0.014, 2 * y, h), m)
        return
    for i in (-1, 1):
        if i < 0 and cut:
            continue
        s.box((x, i * (y + w / 2) / 2, z + h / 2), (0.014, y - w / 2, h), m)
    for a, b in [(z, sill), (high, z + h)]:
        if b - a > 0.0001:
            s.box((x, 0, (a + b) / 2), (0.014, w, b - a), m)


def faceplate(s, w, sill, high, cut, amount):
    """Cover the original cut with a bolted inset. Leave the aperture empty."""
    plate = board(s, "b7deeb", "8fbace", 24)
    teal = board(s, "51b7bd", "2f818f", 25)
    bevel = board(s, "99bfce", "59819b", 27)
    ice = board(s, "f9ffff", "d6e9ef", 28)
    x = -X - 0.005
    half = w / 2
    top = 0.346
    for i in (-1, 1):
        if i < 0 and cut:
            continue
        s.box((x, i * (0.187 + half) / 2, 0.174), (0.010, 0.187 - half, 0.344), plate)
        s.box(
            (x + 0.012, i * (half + 0.005), (sill + high) / 2),
            (0.036, 0.010, high - sill),
            bevel,
        )
        s.box(
            (x - 0.006, i * (half + 0.006), (sill + high) / 2),
            (0.004, 0.012, high - sill + 0.02),
            teal,
        )
        for z in (0.032, 0.314):
            if amount > 0.15:
                s.oval((x - 0.006, i * 0.159, z), (0.004, 0.011, 0.011), teal, n=14)
                s.oval((x - 0.009, i * 0.159, z), (0.003, 0.007, 0.007), ice, n=12)
    for a, b in ((0.002, sill), (high, top)):
        if b > a:
            s.box((x, 0, (a + b) / 2), (0.010, w, b - a), plate)
    for z in (sill - 0.005, high + 0.005):
        s.box((x + 0.012, 0, z), (0.036, w, 0.010), bevel)
        s.box((x - 0.006, 0, z), (0.004, w, 0.010), teal)
    s.box((x - 0.008, 0, sill - 0.0018), (0.005, w, 0.0036), ice)


def binhouse(
    s,
    w=DOOR,
    sill=RISE,
    cut=False,
    inner=1,
    pack=1,
    bed=1,
    flap=None,
    lid=0,
    rope=0,
    opened=False,
    channel=False,
    patch=None,
):
    wall = board(s, "e4ebed", "a0b7ca")
    edge = board(s, "b3ccd7", "7994b0", 16)
    aqua = board(s, "21b5ad", "087689", 17)
    rim = board(s, "79e2d1", "209595", 18)
    liner = board(s, "fff2d4", "c4a487", 19)
    high = sill + (0.319 if w > DOOR else 0.238)

    if patch is None:
        patch = 1 if w == DOOR else 0
    if patch:
        high = sill + 0.319 - 0.081 * patch
        faceplate(s, w, sill, high, cut, patch)

    def shell(x, y, z, h, m):
        # The cavity is in shadow. Use the actual far and side walls for depth.
        back = board(s, "637fa1", "3f526e", 26) if not cut and w else m
        if cut and s.weather == "winter":
            back = board(s, "accde6", "7f9ec7", 27) if m == wall else m
        floor = back if w and not cut else m
        s.box((0, 0, z + 0.007), (x * 2, y * 2, 0.014), floor)
        for i in (1, -1):
            if i == 1 or not cut:
                s.box(
                    (0, i * (y - 0.007), z + h / 2),
                    (x * 2 - 0.028, 0.014, h),
                    back if i == 1 else m,
                )
        s.box((x - 0.007, 0, z + h / 2), (0.014, y * 2, h), back)
        endwall(s, 0.007 - x, y, z, h, m, w, sill, high, cut)

    shell(X, Y, 0, H, wall)
    if inner:
        with at(s, (0, 0, (1 - inner) * 0.46)):
            shell(0.29, 0.161, 0.028, 0.317, liner)
            if not opened:
                s.box((0, 0, 0.346), (0.592, 0.338, 0.015), liner)
    if pack:
        gold = board(s, "ffc358", "cc793a", 20)
        for x, h in [(0.322, 0.338), (-0.322, 0.348 - high)]:
            s.box((x, 0, 0.014 + (0.348 - h) + h / 2), (0.057, 0.392, h * pack), gold)
            for j in range(round(h * pack / 0.011)):
                s.box(
                    (x, -0.197, 0.362 - h * (0.5 + pack * 0.5) + 0.007 + 0.011 * j),
                    (0.056, 0.005, 0.006),
                    s.mat(["ffdd81", "f0993c", "ffe399"][j % 3], width=0.17, group=9),
                    ry(0.2 * sin(j * 4.0)),
                )
        for i in [-1, 1]:
            if i == 1 or not cut:
                s.box((0, 0.186 * i, 0.18), (0.573, 0.046, 0.328 * pack), gold)
            if i < 0 and cut and channel:
                continue
            s.box((-0.321, 0.144 * i, 0.18), (0.059, 0.096, 0.327 * pack), gold)
        if not opened:
            s.box((0, 0, 0.373), (0.684, 0.409, 0.033 * pack), gold)
            for j in range(20):
                s.box(
                    (-0.323 + 0.034 * j, -0.205, 0.373),
                    (0.035, 0.007, 0.018 * pack),
                    s.mat("ffe698", width=0.2, group=9),
                    ry(0.33 * cos(j * 4)),
                )
    if bed:
        bedding(s, (0, 0, FLOOR), volume=bed)
    if not opened:
        with at(s, (0, 0, lid)):
            s.box((0, 0, H), (0.758, 0.484, 0.038), aqua)
            s.box((0, 0, H + 0.024), (0.729, 0.456, 0.015), rim)
            for i in (-1, 1):
                s.box((0.38 * i, 0, H - 0.022), (0.018, 0.161, 0.044), aqua)
                s.box((0.39 * i, 0, H - 0.024), (0.008, 0.128, 0.017), rim)
                if i < 0 and cut:
                    continue
                for x in [-0.319, 0.319]:
                    s.box((x, i * 0.226, 0.182), (0.019, 0.013, 0.342), edge)
    if flap is not None:
        with at(s, (-0.373, 0, high + 0.006), ry(-flap)):
            for i in [-1, 1]:
                s.box(
                    (0, i * 0.05, -0.123),
                    (0.007, 0.099, 0.246),
                    board(s, "70d8cd", "379799", 21),
                )
            s.box((0, 0, 0), (0.023, 0.226, 0.023), aqua)
            for i in [-1, 1]:
                s.oval((-0.012, 0.08 * i, 0), (0.005, 0.007, 0.007), liner)
    if rope and not opened:
        cord = s.mat("ff824b", "b54137", 0.75, 8)
        for x in [-0.225, 0.225]:
            for a, b in [
                ((x, -0.241, 0.437), (x, 0.241, 0.437)),
                ((x, 0.241, 0.437), (x, 0.279, -0.043)),
                ((x, -0.241, 0.437), (x, -0.279, -0.043)),
            ]:
                if cut and a[1] < 0 and b[1] < 0:
                    continue
                s.cylinder(a, np.array(a) + (np.subtract(b, a)) * rope, 0.009, cord)
            if not cut:
                s.cylinder((x, -0.28, -PAL), (x, -0.28, 0.062), 0.014, edge)
                s.oval((x, -0.28, 0.017), (0.022, 0.016, 0.022), cord)
