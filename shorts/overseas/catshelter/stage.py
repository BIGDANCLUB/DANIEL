"""CS-005 blocking. The world origin is the middle of the lawn."""

from cat import cat

# isort: split
# The episode bootstrap above makes the shared rendering modules importable.

from birds import Camera, Scene, at, cos, ease, np, pi, raccoon, ry, rz, sin, vec

from script import LINES
from shelter import BIG, DOOR, FLOOR, PAL, RISE, bedding, binhouse, pallet
from winter import (
    PORCH,
    SPOT,
    burst,
    deep_bowl,
    domestic,
    glove,
    gloved_cut,
    liquid,
    snowdrifts,
    spill,
    stream,
    worktop,
    yard,
)

NAMES = [l["scene"] for l in LINES]
SIDE = 1.5 * pi
FRONT = (-1, -0.092, 0.134)
PROFILE = (-0.16, -1, 0.18)
WIDE = (-0.37, -1, 0.95)


def interp(a, b, u):
    return np.array(a) * (1 - u) + np.array(b) * u


def visitor(s, p, stuck, t, sleep=False, tilt=0):
    """Reuse the BH-004 raccoon. Fold tail back along the spine when crouched."""
    start = len(s.verts)
    raccoon(s, (0, 0, 0), 0, 0.42, 1.3 if sleep else t, tilt=tilt)
    n = len(s.heads[-1])
    first = len(s.verts)
    while n > 0:
        first -= 1
        n -= len(s.verts[first])
    for j in range(start, len(s.verts)):
        v = s.verts[j]
        x, y, z = v[:, :3].copy().T
        if j < start + 9:
            x, y = 0.038 - 0.09 * x, -x + 0.026
        if stuck:
            if j >= first:
                x *= 0.66
                y += 0.111
                z = (z - 0.263) * 0.73 + 0.139
            else:
                y += 0.042 * (z / 0.24)
                z *= 0.76
        else:
            z *= 0.77
        R = rz(SIDE if stuck else pi / 2)
        v[:, :3] = np.stack([x, y, z], 1) @ R.T + p
        v[:, 3:6] = v[:, 3:6] @ R.T
    s.heads[-1] = np.concatenate([v[:, :3] for v in s.verts[first:]])
    if stuck:
        s.contact = [
            float(max(v[:, 0].max() for v in s.verts[start:first])),
            float(np.abs(s.heads[-1][:, 1]).max()),
        ]


def frame_props(cam, c, v):
    """Leave room for the unchanged one-word subtitle during a close-up."""
    lift = {
        "cut": 52,
        "beads": 79 * ease(v, 0.35, 0.9),
        "out": 114 * v,
        "sun": 42 + 123 * v,
        "today": 107 + 104 * v,
        "checkbase": 135 * v,
    }.get(c, 0)
    if lift:
        cam.o = cam.o + cam.B[1] * (cam.span * lift / 1080)


def scene(c, u, t):
    j = NAMES.index(c)

    def after(name):
        return j >= NAMES.index(name)

    v = ease(u)
    late = (
        after("move")
        and c not in ("loop", "pets", "checkdoor")
        and not (c == "lesson" and u < 0.59)
    )
    offset = (
        SPOT * (ease(u, 0.13, 0.72) if c == "move" else 1) if late else vec(0, 0, 0)
    )
    weather = (
        "snow"
        if j < 3 or c in ["loop", "replay"]
        else (
            "winter"
            if j < 18 or c in ["perfect", "pets"]
            else "noon" if j < 36 else "gust" if j < 48 else "dawn"
        )
    )
    s = Scene(weather)
    s.clear_snow = c in ("morning", "tracks", "perfect", "pull")
    fx = []
    cam = None

    def shot(aim, eye, span, detail=True, follow=True):
        nonlocal cam
        cam = Camera(np.array(aim) + (offset if follow else 0), eye, span)
        frame_props(cam, c, v)
        yard(s, cam, detail, late)
        snowdrifts(s, cam, c, v)

    def kitty(pos, pose="sit", yaw=pi, **kw):
        return cat(s, offset + pos, yaw, t, pose, eye=cam.B[2], **kw)

    def bin_at(z=0, dx=0, ang=0, **kw):
        with at(s, offset + [dx, 0, z], ry(ang)):
            binhouse(s, **kw)

    def outside(z=PAL, **kw):
        with at(s, offset):
            pallet(s)
        bin_at(z, **kw)

    def heat(x, z, r, h, power=0.73):
        fx.append(("glow", offset + [x, 0, z], r, h, power))

    def wide(sp=3.61):
        shot((0, 0, 0.256), WIDE, sp)

    bare = {"inner": 0, "pack": 0, "bed": 0, "sill": 0.014}
    if c in ("plain", "loop", "replay"):
        d = ease(u, 0.39, 1) if c == "plain" else 0
        shot(
            (-0.045 * d, 0, 0.256 - 0.041 * d),
            interp(WIDE, (-0.91, -0.71, 0.42), d),
            3.61 - 2.677 * d,
        )
        bin_at(w=BIG if c == "replay" else 0, **bare)
        if c == "replay":
            fx.append(("ring", 1))
    elif c == "cut":
        shot((-0.356, 0, 0.2), (-1, -0.11 + 0.17 * v, 0.115), 0.538 - 0.052 * v)
        bin_at(w=BIG if u > 0.77 else 0, **bare)
        gloved_cut(s, u)
    elif c == "built":
        shot(
            (-0.197 + 0.10 * v, 0, 0.192),
            (-1, -0.32 - 0.48 * v, 0.415),
            0.691 + 0.213 * v,
        )
        bin_at(w=BIG, **bare)
        fx.append(("spark", (-0.355, -0.157, 0.345), u))
    elif c == "storm":
        if u < 0.29:
            wide(3.61 - 0.65 * v)
            bin_at(w=BIG, **bare)
        else:
            shot(
                (-0.266 + 0.128 * v, 0, 0.167),
                (-0.34 + 0.24 * v, -1, 0.164),
                0.807 - 0.27 * v,
            )
            bin_at(w=BIG, cut=True, **bare)
            burst(s, t, 0.318, 0.178)
            fx.append(("wind", (-0.64, 0, 0.215), (0.082, 0, 0.12)))
    elif c == "return":
        x = -1.24 + 0.657 * u
        shot(
            (x + 0.011 + 0.048 * v, 0, 0.119),
            (0.14, -1, 0.31 - 0.11 * v),
            0.517 - 0.165 * v,
        )
        kitty((x, 0, 0), "walk", SIDE, phase=12.9 * t)
        bin_at(w=BIG, **bare)
    elif c == "guest":
        shot((-0.32, 0, 0.178), (-1, -0.12, 0.14), 0.431 - 0.11 * v)
        bin_at(w=BIG, **bare)
        visitor(s, (-0.227, 0, 0.015), False, t, True, 0.17)
    elif c == "eyes":
        shot((-0.422, 0, 0.154), (-0.52, -1, 0.141), 0.688 - 0.053 * v)
        bin_at(w=BIG, cut=True, **bare)
        visitor(s, (-0.227, 0, 0.015), False, t, u < 0.19, 0.17 - 0.39 * v)
        kitty(
            (-0.617, 0, 0),
            "sit",
            SIDE,
            turn=-1.02,
            mood="surprise" if u < 0.76 else "worried",
            tilt=0.14 * sin(5 * u),
        )
    elif c == "size":
        closing = ease(u, 0.035, 0.303)
        shot((-0.374, 0, 0.161 - 0.04 * v), (-1, -0.132, 0.142), 0.492 - 0.126 * v)
        w = BIG - (BIG - DOOR) * closing
        bin_at(w=w, patch=closing, **bare)
        fx.append(
            ("dim", (-0.374, -w / 2, 0.135), (-0.374, w / 2, 0.135), "measure", closing)
        )
    elif c in ["pass", "stuck"]:
        if c == "pass":
            shot((-0.505 + 0.592 * v, 0, 0.086), (-0.073, -1, 0.102), 0.448 - 0.038 * v)
        else:
            approach = ease(u, 0, 0.335)
            shot(
                (-0.608 + 0.155 * approach, 0, 0.112),
                (-0.082, -1, 0.108),
                0.547 - 0.068 * approach - 0.015 * v,
            )
        bin_at(cut=True, **bare)
        if c == "pass":
            a = kitty(
                (-0.629 + 0.722 * v, 0, 0.016), "enter", SIDE, phase=19 * t, turn=-0.57
            )
            s.clearance = clearance(a)
        else:
            x = -0.785 + 0.276 * ease(u, 0, 0.335) - 0.085 * ease(u, 0.72, 0.98)
            visitor(s, (x, 0, 0.016), True, t, tilt=0.088 * sin(13 * t))
            if 0.34 < u < 0.72:
                fx.append(("stress", (-0.512, 0, 0.293)))
    elif c == "door":
        shot((-0.373, 0, 0.110), (-1, -0.21, 0.153), 0.322 - 0.037 * v)
        bin_at(**bare)
        kitty(
            (-0.246 - 0.045 * ease(u, 0, 0.68), 0, 0.016), "enter", pi / 2, tilt=0.113
        )
    elif c in ["cold", "heat", "space", "warm", "double"]:
        hot = c in ["warm", "double"]
        span = {
            "cold": 0.326 - 0.052 * v,
            "heat": 0.283 + 0.102 * v,
            "space": 0.404 + 0.242 * v,
            "warm": 0.643 - 0.271 * v,
            "double": 0.503 + 0.171 * v,
        }[c]
        eye = (0.08 - 0.174 * v, -1, 0.197 if c != "double" else 0.21 + 0.26 * v)
        aim = {
            "cold": 0.082,
            "heat": 0.086 + 0.008 * v,
            "space": 0.094 + 0.075 * v,
            "warm": 0.152 - 0.033 * v,
            "double": 0.143 + 0.028 * v,
        }[c]
        shot((0.032 if c in ("cold", "heat") else 0, 0, aim), eye, span)
        if hot:
            bin_at(cut=True, sill=0.014, bed=0)
        else:
            bin_at(cut=True, **bare)
        kitty(
            (0, 0, FLOOR if hot else 0.015),
            "loaf" if hot else "shiver",
            pi + 0.42,
            mood=(
                "happy"
                if hot and (c == "double" or u > 0.6)
                else "normal" if hot else "worried"
            ),
        )
        a = ease(u, 0.22, 0.86) if c == "warm" else int(hot)
        if c != "cold":
            heat(
                0,
                0.133 + 0.044 * a,
                0.166 + 0.237 * a,
                0.119 + 0.139 * a,
                0.81 * (v if c == "heat" else 1),
            )
    elif c in ["inner", "fill"]:
        a = ease(u, 0.05, 0.88) if c == "inner" else 1
        shot(
            (0, 0, 0.443 - 0.244 * a),
            (0.156, -1, 0.257 + 0.26 * v if c == "inner" else 0.33),
            0.858 - 0.11 * v,
        )
        bin_at(
            cut=True,
            sill=0.014,
            inner=max(a, 0.001),
            pack=0 if c == "inner" else v,
            bed=0,
            opened=c == "inner" or u < 0.63,
            lid=0.38 * (1 - ease(u, 0.6, 0.95)),
        )
        if c == "inner":
            glove(
                s,
                (0.248, 0, 0.412 + (1 - a) * 0.46 + 0.32 * ease(u, 0.86, 1)),
                0.71,
                ry(-0.9),
            )
    elif c in ["hard", "soft", "damp", "hay", "loose", "burrow", "straw", "checkbed"]:
        top = c in ("straw", "checkbed")
        span = {
            "hard": 0.354,
            "soft": 0.681,
            "damp": 0.558,
            "hay": 0.589,
            "loose": 0.625,
            "burrow": 0.415,
            "straw": 0.404,
            "checkbed": 0.672,
        }[c]
        z = {
            "hard": 0.152,
            "damp": 0.124,
            "burrow": 0.176,
            "straw": 0.148,
            "checkbed": 0.158,
        }.get(c, 0.14)
        shot(
            (0, 0, z),
            (
                0.145 - 0.27 * v,
                -1,
                1.69 if top else 0.105 if c == "hard" else 0.265 + 0.248 * v,
            ),
            span - 0.048 * v,
        )
        bin_at(
            cut=True,
            bed=0,
            sill=RISE if late else 0.014,
            opened=top or c in ["soft", "hay", "loose"],
            flap=0 if late else None,
        )
        if c == "hard":
            kitty((0, 0, FLOOR), "sit", pi + 0.29, mood="worried", nod=-0.24 * v)
        elif c in ["soft", "damp"]:
            down = 1 - ease(u, 0, 0.61) if c == "soft" else 0
            wet = ease(u, 0.17, 0.58) if c == "damp" else 0
            with at(s, (0, 0, FLOOR + 0.349 * down)):
                for k in range(3):
                    s.oval(
                        (0, 0, 0.014 + 0.019 * k),
                        (0.256, 0.139, 0.019),
                        s.mat(
                            "ee847d" if wet < 0.44 else "7391ca",
                            "93547a" if wet < 0.44 else "415278",
                            0.6,
                            5,
                        ),
                    )
                    for x in np.linspace(-0.21, 0.21, 12):
                        s.cylinder(
                            (x, -0.123, 0.015 + 0.019 * k),
                            (x, -0.15, 0.012 + 0.019 * k),
                            0.004,
                            s.mat("ffe8bf", width=0, lit=0.8),
                        )
            if c == "soft":
                glove(
                    s,
                    (0.143, 0, 0.159 + 0.349 * down + 0.34 * ease(u, 0.63, 1)),
                    0.68,
                    ry(-0.85),
                )
            else:
                for a in range(6):
                    k = ease(u, 0.046 * a, 0.23 + 0.046 * a)
                    if k < 1:
                        liquid(s, (-0.156 + 0.057 * a, 0, 0.317 - 0.213 * k))
                fx.append(("cool", (0, 0, 0.107), 0.32, 0.143, wet))
        elif c == "checkbed":
            with at(s, offset):
                a = ease(u, 0.13, 0.49)
                if a < 1:
                    bedding(s, (0, 0, FLOOR + 0.46 * a), hay=False, wet=0.96)
                if u > 0.47:
                    bedding(s, (0, 0, FLOOR + 0.46 * (1 - ease(u, 0.47, 0.85))))
        else:
            bed = ease(u, 0.025, 0.84) if c in ("hay", "loose") else 1
            if bed:
                bedding(s, (0, 0, FLOOR), hay=c == "hay", volume=bed)
            if c == "burrow":
                kitty((0, 0, 0.108 - 0.061 * v), "sniff", pi + 0.36, nod=-0.45 * v)
            if c == "straw":
                kitty((0, 0, 0.094), "curl")
    elif c in ["twins", "drops", "soggy", "squish", "beads"]:
        both = c in ("twins", "drops")
        hay = c != "beads"
        shot(
            (0, 0, 0.124),
            (
                (-0.28 + 0.07 * v, -1, 1.35 + 0.6 * v)
                if c == "drops"
                else (0.134 - 0.26 * v, -1, 0.527)
            ),
            (0.857 if both else 0.402) - 0.044 * v,
            False,
        )
        worktop(s)
        for i in ([-1, 1] if both else [-1 if hay else 1]):
            x = 0.217 * i if both else 0
            wet = (
                (
                    ease(u, 0.54, 1) * 0.28
                    if c == "drops"
                    else 0.28 + 0.72 * v if c == "soggy" else 1 if c == "squish" else 0
                )
                if i < 0
                else 0
            )
            push = sin(pi * u) ** 2 if c == "squish" else 0
            bedding(
                s,
                (x, 0, 0.071),
                (0.164, 0.107, 0.119),
                i < 0,
                wet,
                volume=1 - 0.55 * push,
            )
            if c == "squish":
                glove(s, (0.018, 0, 0.29 - 0.125 * push), 0.79, ry(-0.38))
                spill(s, (0, -0.12, 0.067), 0.127, ease(u, 0, 0.53))
            if c in ["drops", "soggy", "beads"]:
                for k in range(6):
                    a = ease(u, 0.055 * k, 0.49 + 0.055 * k)
                    roll = ease(u, 0.43 + 0.028 * k, 0.85 + 0.028 * k) if i > 0 else 0
                    if a < 1 or roll:
                        liquid(
                            s,
                            (
                                x + 0.118 * cos(42 * k) + 0.083 * roll,
                                -0.05 + 0.041 * sin(k * 36) - 0.151 * roll,
                                0.382 - 0.186 * a - 0.107 * ease(roll, 0.29, 0.88),
                            ),
                            0.016,
                            1.35 - 0.53 * a,
                        )
        if both:
            fx.append(("pair",))
    else:
        return second(c, u, t, s, fx, offset, late)
    return s, cam, fx


def clearance(a):
    tunnel = a[(a[:, 0] > -0.377) & (a[:, 0] < -0.274)]
    if not len(tunnel):
        return []
    return [
        float(abs(tunnel[:, 1]).max()),
        float(tunnel[:, 2].min()),
        float(tunnel[:, 2].max()),
    ]


def arriving(s, offset, cam, x, z, t, flap, paw=None):
    # Follow the turn from the alley. Wrap the tail back along the wall.
    first = len(s.verts)
    cat(
        s,
        offset + [x, 0, z],
        SIDE,
        t,
        "enter",
        eye=cam.B[2],
        phase=t * 19 if paw is None else pi + 6 * (paw - 0.214),
        turn=-0.57,
        reach=0 if paw is None else 0.116 * sin(pi * min(1, paw / 0.428)) ** 2,
    )
    for a in s.verts[first:]:
        # As the hind paws land, draw the tail around the hip so the flap
        # can fall clear of its white tip.
        arc = np.maximum(0, offset[0] + x - 0.105 - a[:, 0])
        k = ease(x, -0.083, 0.052)
        phi = arc / 0.054
        a[:, 0] += k * (arc - 0.054 * np.sin(phi))
        a[:, 1] -= k * 0.054 * (1 - np.cos(phi))
        dx = np.maximum(0, offset[0] - 0.53 - a[:, 0])
        d = np.minimum(dx / 0.088, pi / 2)
        a[:, 0] += dx - 0.088 * np.sin(d)
        a[:, 1] -= 0.088 * (1 - np.cos(d)) + np.maximum(0, dx - 0.088 * pi / 2)
        a[:, :3][a[:, 2] < 0.002, 2] = 0.002
    a = np.concatenate([q[:, :3] for q in s.verts[first:]]) - offset
    s.clearance = clearance(a)
    # Signed separation from both halves of the swinging flap.
    q = a - [-0.373, 0, PAL + RISE + 0.244]
    coords = q @ ry(-flap)
    y = np.minimum(abs(coords[:, 1]), 0.099)
    closest = np.stack(
        [
            coords[:, 0],
            abs(coords[:, 1]) - y,
            coords[:, 2] - np.clip(coords[:, 2], -0.246, 0),
        ],
        1,
    )
    s.flap_gap = float(np.linalg.norm(closest, axis=1).min() - 0.0035)


def second(c, u, t, s, fx, offset, late):
    v = ease(u)
    cam = None

    def shot(aim, eye, span, detail=True, follow=True):
        nonlocal cam
        cam = Camera(np.array(aim) + (offset if follow else 0), eye, span)
        frame_props(cam, c, v)
        yard(s, cam, detail, late, section=c == "wall")
        snowdrifts(s, cam, c, v)

    def kitty(pos, pose="sit", yaw=pi, **kw):
        return cat(s, offset + pos, yaw, t, pose, eye=cam.B[2], **kw)

    def house(
        cut=False,
        flap=0,
        rope=1,
        sill=RISE,
        z=PAL,
        dx=0,
        ang=0,
        bed=1,
        opened=False,
        base=0,
    ):
        with at(s, offset):
            if z >= PAL - 0.001:
                with at(s, (base, 0, 0)):
                    pallet(s)
            with at(s, (dx, 0, z), ry(ang)):
                binhouse(
                    s,
                    cut=cut,
                    flap=flap,
                    rope=rope,
                    sill=sill,
                    bed=bed,
                    opened=opened,
                    channel=True,
                )

    def outdoor_bowl(lift=0):
        deep_bowl(s, offset + [0.156, -0.433, 0.003 + lift])

    def wide(span=3.61):
        shot((0, 0, 0.256), WIDE, span, follow=False)

    def warm(power):
        fx.append(("glow", offset + [0.021, 0, 0.266], 0.409, 0.284, power))

    if c == "thaw":
        wide(3.61 - 0.65 * v)
        house(z=0, rope=0, sill=0.014, flap=None)
        stream(s, u * 0.46, -0.336)
        fx.append(("spark", (-0.58, -0.05, 0.052), u))
    elif c == "flood":
        shot((-0.218 + 0.05 * v, 0, 0.154), (-0.106, -1, 0.155), 0.622 - 0.187 * v)
        house(cut=True, z=0, rope=0, sill=0.014, flap=None)
        stream(s, 0.29 + u * 0.73, 0.087)
        if u > 0.335:
            water = ease(u, 0.335, 0.781)
            # Run the stream up the low entrance and into the straw.
            xs = np.linspace(-0.334, -0.334 + 0.196 * water, 27)
            rise = np.clip((xs + 0.328) / 0.112, 0, 1)
            z = 0.051 + 0.072 * rise + 0.003 * np.sin(22 * t + 55 * xs)
            rib = np.stack([xs, -0.047 - 0.072 * rise, z], 1)
            s.line(
                rib, 0.009 + 0.008 * rise, s.mat("54cdf4", "299cd4", 0.28, 9, 0.41), 12
            )
            s.line(rib + [0, -0.012, 0.008], 0.002, s.mat("b9f7ff", width=0, lit=1))
            spill(s, (-0.19, -0.122, 0.124), 0.085, ease(water, 0.542, 1))
            for k in range(6):
                f = ease(water, 0.082 * k, 0.52 + 0.073 * k)
                liquid(
                    s,
                    (
                        -0.305 + 0.129 * f,
                        -0.079 + 0.034 * cos(k * 8),
                        0.061 + 0.067 * f + 0.012 * sin(pi * f),
                    ),
                    0.012,
                    0.74,
                )
        kitty((-0.055, 0.01, 0.105), "loaf", pi - 0.921, mood="surprise", nod=-0.24 * v)
    elif c == "lift":
        shot((0, 0, 0.274), (-0.641, -1, 0.448 + 0.284 * v), 1.052 - 0.112 * v)
        z = 0.242 * ease(u, 0.07, 0.42) - (0.242 - PAL) * ease(u, 0.64, 0.94)
        house(
            z=z, flap=None, rope=0, sill=0.014, base=1.22 * (1 - ease(u, 0.39, 0.701))
        )
        for i in (-1, 1):
            glove(
                s,
                (i * (0.388 + 0.46 * ease(u, 0.78, 1)), 0, z + 0.347),
                0.54,
                rz(0 if i == 1 else pi) @ ry(-0.29),
            )
    elif c == "sill":
        shot((-0.362, 0, 0.241), (-1, 0.068 + 0.185 * v, 0.201), 0.556 - 0.079 * v)
        bottom = 0.014 + (RISE - 0.014) * ease(u, 0.155, 0.59)
        house(rope=0, sill=bottom, flap=None)
        fx.append(
            (
                "dim",
                (-0.384, -0.132, PAL + 0.015),
                (-0.384, -0.132, PAL + bottom),
                "height",
            )
        )
    elif c in ["under", "raised"]:
        shot(
            (-0.217 + 0.229 * v, 0, 0.18) if c == "under" else (-0.115, 0, 0.229),
            (-0.096 if c == "under" else -0.737, -1, 0.071 + 0.046 * v),
            0.637 + 0.156 * v if c == "under" else 0.894 - 0.129 * v,
        )
        house(cut=c == "under", flap=None, rope=0)
        stream(s, 0.29 + u * 0.86 if c == "under" else 1.68, 1.19)
        if c == "under":
            kitty(
                (-0.055, 0.01, PAL + 0.105),
                "loaf",
                pi - 0.921,
                mood="happy",
                nod=-0.157 * v,
            )
    elif c == "wind":
        wide(3.61 - 0.663 * v)
        house(rope=0, flap=None)
        burst(s, t, 0.324, 0.298)
    elif c == "tip":
        angle = 0.256 * sin(pi * ease(u, 0.293, 0.826))
        d = 0.149 * ease(u, 0.08, 0.361) - 0.035 * ease(u, 0.57, 0.87)
        shot((0.045, 0, 0.317), (-0.64 + 0.39 * v, -1, 0.298), 1.065 - 0.216 * v)
        house(
            cut=u > 0.616, z=PAL + sin(angle) * 0.32, dx=d, ang=angle, rope=0, flap=None
        )
        burst(s, t, 0.28, 0.306)
        if u > 0.644:
            fx.append(("wind", (-0.56, 0, 0.336), (0.269, 0, 0.238)))
    elif c in ("tie", "tied"):
        shot(
            (0.044, 0, 0.278) if c == "tie" else (0.208, -0.193, 0.171),
            (-0.42 - 0.342 * v, -1, 0.415 - 0.182 * v),
            0.986 - 0.19 * v if c == "tie" else 0.614 - 0.089 * v,
        )
        q = ease(u, 0.016, 0.678) if c == "tie" else 1
        house(rope=max(0.001, q), flap=None if c == "tie" else 0)
        if c == "tie":
            glove(
                s,
                (0.265 + 0.56 * ease(u, 0.734, 1), -0.313, 0.57 - 0.453 * q),
                0.64,
                ry(-0.68),
            )
    elif c == "flap":
        shot((-0.374, 0, 0.292), (-1, -0.335 + 0.22 * v, 0.21), 0.55 - 0.082 * v)
        a = ease(u, 0.013, 0.765)
        house(flap=-1.368 * (1 - a))
        glove(
            s,
            (-0.441, -0.14, 0.474 + 0.31 * ease(u, 0.617, 0.96)),
            0.578,
            rz(-pi / 2) @ ry(-1.228),
        )
    elif c == "gust":
        shot(
            (-0.183 + 0.183 * v, 0, 0.291),
            (-1, -0.448 - 0.761 * v, 0.29),
            0.678 + 0.295 * v,
        )
        house(flap=0.069 + 0.176 * abs(sin(12 * t)))
        burst(s, t, -0.396, 0.3)
        fx.append(("wind", (-0.758, 0, 0.365), (-0.415, 0, 0.315)))
    elif c == "bowl":
        shot((0, 0, 0.297), (0.104, -1, 0.46), 0.698 - 0.148 * v)
        house(cut=True, opened=True, rope=0)
        z = 0.202 + 0.32 * (1 - ease(u, 0.06, 0.63))
        deep_bowl(s, (0.026, -0.042, z))
        glove(s, (0.088, 0, z + 0.056 + 0.36 * ease(u, 0.64, 0.98)), 0.557, ry(-0.94))
    elif c in ("spill", "dry"):
        spill_it = c == "spill"
        shot(
            (-0.114 + (0.092 if spill_it else 0.189) * v, 0, 0.261),
            (0.033, -1, 0.181),
            0.638 - 0.134 * v if spill_it else 0.665 - 0.151 * v,
        )
        a = ease(u, 0, 0.281) if spill_it else ease(u, 0.023, 0.84)
        b = ease(u, 0.206, 0.429) if spill_it else 0
        x = -0.292 + 0.104 * a if spill_it else -0.292 + 0.348 * a
        flap = 1.472 if spill_it else 1.472 * (1 - ease(u, 0.801, 0.99))
        house(cut=True, flap=flap, bed=1 if spill_it else 1.04)
        arriving(s, offset, cam, x, 0.201, t, flap, u if spill_it else None)
        if spill_it:
            deep_bowl(s, (0.026 + 0.073 * b, -0.042, 0.201 + 0.048 * b), 1.542 * b)
            w = ease(u, 0.296, 0.746)
            spill(s, (0.159, -0.044, 0.231), 0.11, w)
            if w:
                for k in range(8):
                    a = (u * 2.53 + 0.146 * k) % 1
                    liquid(
                        s,
                        (
                            0.13 + 0.079 * a,
                            -0.066 + 0.033 * sin(4 * k),
                            0.236 + 0.133 * sin(pi * a) * (1 - w),
                        ),
                        0.01,
                        0.94,
                    )
                fx.append(("cool", (0.16, -0.051, 0.225), 0.157, 0.089, w))
    elif c == "out":
        shot((0.156, -0.423, 0.108), (-0.471, -1, 0.532), 0.447 - 0.171 * v)
        house()
        z = 0.337 * (1 - ease(u, 0.02, 0.6))
        outdoor_bowl(z)
        glove(
            s, (0.236 + 0.49 * ease(u, 0.62, 0.99), -0.427, 0.079 + z), 0.593, ry(-0.39)
        )
    elif c in ["water", "perfect", "morning", "tracks", "pull", "reveal"]:
        if c == "water":
            shot((0, -0.097, 0.243), (-0.755, -1, 0.633), 0.992 - 0.105 * v)
        if c == "perfect":
            shot((0, 0, 0.244), (-0.99, -0.856, 0.506), 1.056 - 0.171 * v)
            fx.append(("spark", (-0.379, -0.213, 0.514), u))
        if c == "morning":
            shot(
                (-0.095 - 0.281 * v, -0.048, 0.304 - 0.166 * v),
                (-1, -0.667, 0.81),
                1.053 - 0.28 * v,
            )
        if c == "tracks":
            shot(
                (-0.49 - 0.103 * v, 0, 0.084 - 0.054 * v),
                (-1, -0.217 + 0.167 * v, 0.866 + 0.366 * v),
                0.865 - 0.086 * v,
            )
        if c == "pull":
            shot(
                (0, 0, 0.256),
                interp((-0.914, -0.743, 0.436), WIDE, v),
                0.999 + 2.611 * v,
            )
        if c == "reveal":
            wide(3.61 + 0.272 * v)
            fx.append(("ring", 1))
        house()
        outdoor_bowl()
    elif c == "porch" or (c == "why" and u < 0.425):
        if c == "porch":
            shot(
                PORCH + [0.045 * v, 0, 0.143 - 0.055 * v],
                (-0.164 + 0.244 * v, -1, 0.133),
                0.892 - 0.548 * v,
            )
        else:
            shot(PORCH + [0.048, 0, 0.082], (0.19, -1, 0.409), 0.291 + 0.069 * v)
        cat(s, PORCH, pi + 0.28, t, "curl", eye=cam.B[2])
    elif c == "why":
        shot((0, 0, 0.249), (0.029, -1, 0.315), 0.786 - 0.211 * v)
        house(cut=True)
    elif c == "open":
        if u < 0.38:
            wide(3.47 - 1.42 * v)
        else:
            shot(
                (-0.756, -0.245, 0.159 - 0.065 * v),
                (-0.145, -1, 0.25),
                0.543 - 0.224 * v,
            )
        house()
        outdoor_bowl()
        kitty(
            (-0.756, -0.245, 0),
            "sit",
            pi + 0.504,
            turn=0.298 - 0.999 * v,
            mood="worried",
            tilt=0.076 * sin(6 * u),
        )
    elif c == "move":
        d = ease(u, 0.13, 0.72)
        height = 0.183 * sin(pi * d)
        shot(
            offset * 0.72 + [0, 0, 0.28],
            (0.218, -1, 1.056),
            3.66 - 2.235 * v,
            follow=False,
        )
        with at(s, [0, 0, height]):
            house(rope=1 - ease(u, 0, 0.11) + ease(u, 0.72, 0.97))
        outdoor_bowl(0.159 * sin(pi * d))
        cat(s, PORCH, pi + 0.15, t, "loaf", eye=cam.B[2])
    elif c in ["sun", "today", "checkbase"]:
        if c == "checkbase":
            shot(
                (0.014 - 0.197 * v, 0, 0.138 + 0.138 * v),
                (0.082 + 0.364 * v, -1, 0.102 + 0.688 * v),
                0.844 + 0.354 * v,
            )
        else:
            shot(
                (-0.149, 0, 0.29),
                (0.134 + 0.205 * v, -1, 0.691),
                1.344 - 0.248 * v if c == "sun" else 1.181 - 0.178 * v,
            )
        house()
        outdoor_bowl()
        if c == "sun":
            fx.append(("spark", (-1.489, 0.89, 0.522), u))
    elif c in ["wall", "gap"]:
        shot(
            (
                -0.302 if c == "wall" else -0.472,
                0 if c == "wall" else -0.316 + 0.274 * v,
                0.216,
            ),
            (
                (-0.843, -1, 1.21 + 0.682 * v)
                if c == "wall"
                else (0.106, -0.5, 1.396 + 0.919 * v)
            ),
            1.083 - 0.207 * v if c == "wall" else 0.719 - 0.126 * v,
        )
        house()
        outdoor_bowl()
        if c == "gap":
            kitty(
                (-0.546, -0.42 + 0.426 * u, 0),
                "walk",
                0,
                turn=-1.11 - 0.112 * v,
                nod=0.55,
            )
        else:
            fx.append(
                (
                    "dim",
                    offset + [-0.364, -0.172, 0.271],
                    offset + [-0.658, -0.172, 0.271],
                    "gap",
                )
            )
    elif c == "sniff":
        shot((-0.467, 0, 0.124), (-0.015, -1, 0.217), 0.383 - 0.054 * v)
        house()
        a = sin(2 * pi * u) ** 2
        kitty(
            (-0.567 + 0.028 * a, -0.027, 0.002),
            "sit",
            SIDE,
            turn=-0.49,
            tilt=0.138 * cos(6 * u),
            nod=0.105 + 0.168 * a,
        )
    elif c == "enter" and u < 0.656:
        q = u / 0.656
        shot(
            (-0.422 + 0.458 * ease(q), 0, 0.135 + 0.142 * ease(q, 0, 0.182)),
            (0.015, -1, 0.119),
            0.489 + 0.042 * ease(q),
        )
        x = -0.583 + 0.678 * ease(q, 0.077, 0.989)
        z = 0.008 + 0.193 * ease(q, 0, 0.182)
        flap = 1.445 * ease(q, 0.073, 0.241) * (1 - ease(q, 0.821, 0.998))
        house(cut=True, flap=flap)
        arriving(s, offset, cam, x, z, t, flap)
    elif c == "enter":
        shot((0.024, 0, 0.247), (0.112, -1, 0.253), 0.467 - 0.094 * v)
        house(cut=True)
        kitty(
            (0.023, 0, 0.197 - 0.058 * ease(u, 0.681, 1)),
            "sniff",
            pi + 0.256,
            nod=-0.427 * ease(u, 0.681, 1),
        )
    elif c == "spot" or (c == "lesson" and u >= 0.59):
        spot = c == "spot"
        shot(
            (0.046, 0, 0.254),
            (0.18 - 0.28 * v, -1, 0.207 if spot else 1.072),
            0.687 - 0.324 * v if spot else 0.434 - 0.062 * v,
        )
        house(cut=True, opened=not spot)
        kitty((0.026, 0, 0.178), "curl")
        warm(0.326 + 0.496 * v if spot else 0.632)
    elif c == "lesson":
        shot((0, 0, 0.238), (-0.169, -1, 0.342), 0.791 + 0.553 * v)
        house(cut=True)
    elif c == "checkdoor":
        shot((-0.374, 0, 0.273), (-1, -0.132, 0.146), 0.456 - 0.082 * v)
        house(flap=1.472)
        fx.append(("dim", (-0.374, -DOOR / 2, 0.304), (-0.374, DOOR / 2, 0.304)))
    elif c == "pets":
        cam = Camera((0, 0, 0.281), (0.132, -1, 0.106), 1.103 - 0.237 * v)
        domestic(s)
    else:
        raise KeyError(c)
    return s, cam, fx
