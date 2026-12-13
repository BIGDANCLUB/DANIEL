import numpy as np
from kid import (
    Camera,
    KID_STYLE,
    at,
    colors,
    cos,
    ease,
    kid,
    pi,
    puppy,
    rod,
    rx,
    ry,
    sin,
    vec,
)
from bedroom import (
    bed,
    blanket,
    game,
    hug,
    inside,
    new,
    outside,
    pillow,
    pretend,
    puff,
    room,
)
from props import bear, hallshot, ripples, screen, starbursts
from timeline import D, sec, shot


def scene(f, k=KID_STYLE):
    key, u = shot(f)
    t = f / 30
    v = ease(u)
    blink = 1 - max(0, cos(t * 2.78 + 0.37)) ** 260
    play = key in ("leak", "click", "phones", "socks", "dark")
    s = new("glow" if play else "sunrise" if key in ("sun", "one", "loop") else "night")
    s.nod = sin(pi * u) if key == "mom" else 0
    s.undershirt = key in ("decoy", "knew", "dark", "warm", "sun", "bedtime", "loop")

    def wide(**kw):
        return outside(s, t, **kw)

    def lens(cam, scale=1, shift=(0, 0, 0), eye=None):
        return Camera(cam.o + shift, cam.B[2] if eye is None else eye, cam.span * scale)

    def hideout():
        bed(s, False)
        blanket(s, opening=True, layer=1, breath=0.009 * sin(t * 3))

    def glance(mood="smile", phones=0, sock=0):
        return inside(
            s,
            k,
            t,
            mood,
            phones,
            sock,
            0.09 * sin(4 * t),
            blink,
            layer=int(key != "leak"),
        )

    def teddy(tuck=0, live=False):
        room(s, 0.768, True)
        bed(s, False)
        pillow(s, (0, -0.458, 0.146), 0.18)
        bear(s, k, (0.014, -0.307, 0.447), rx(0.69) @ ry(0.15), -1)
        with at(s, (0, -0.014 * tuck, 0.016 * tuck)):
            blanket(
                s,
                0,
                layer=1,
                tuck=0.66 + 0.14 * tuck,
                breath=0.039 * sin(t * 4) if live else 0,
            )
        return Camera((0, -0.174, 0.324), (0.12, 1, 0.71), 0.982)

    if key == "bed":
        cam = lens(wide(rise=0), 1 - 0.068 * v)
    elif key == "dive":
        room(s)
        bed(s, False)
        with at(s, (0, 0.25 - 0.28 * v, 0.555 - 0.047 * sin(pi * v))):
            kid(
                s,
                k,
                "grin",
                t,
                ry(0.21 - 0.38 * v) @ rx(-0.118 + 0.26 * v),
                mode="hold",
            )
        blanket(s, opening=True, pull=ease(u, 0.15, 0.95), breath=0.05 * sin(u * pi))
        puppy(s, (0.116, 0.965, 0), t, "chin", -0.79, 0.88, nod=0.22, turn=0.39)
        cam = Camera(
            (0, 0.24, 0.381), (0.21 - 0.27 * v, 1, 0.183 - 0.083 * v), 1.51 - 0.22 * v
        )
    elif key == "base":
        cam = lens(
            wide(
                rise=0.82 + 0.18 * ease(u, 0, 0.24) + 0.039 * sin(u * 12) * sin(pi * u)
            ),
            0.939 - 0.083 * v,
        )
        starbursts(s, 0, 0.33, 1.029, t - sec(key) - 0.24)
        if u > 0.56:
            starbursts(s, -0.056, 0.26, 1.05, t - sec(key) - 1.1)
    elif key == "leak":
        cam = lens(glance("grin"), 1.085 - 0.055 * v)
        s.lamps = [(p, r, np.array(c) * ease(u, 0, 0.29)) for p, r, c in s.lamps]
    elif key == "beacon":
        cam = lens(
            wide(glow=0.91 + 0.11 * sin(8 * t)),
            0.78 + 0.22 * v,
            eye=(-0.21 + 0.43 * v, 1, 0.453),
        )
    elif key == "cover":
        a = ease(u, 0.08, 0.89)
        cam = lens(
            wide(glow=1 - ease(a, 0.42, 0.89), layer=a),
            0.92,
            (0, 0, 0.038),
            (-0.347 + 0.16 * v, 1, 0.72),
        )
    elif key == "black":
        cam = lens(wide(layer=1), 0.84 + 0.094 * v, eye=(0.36, 1, 0.39 + 0.13 * v))
        starbursts(s, 0, 0.52, 0.96, t - sec(key))
    elif key == "click":
        cam = lens(glance("wow"), 1.027, (0, 0, -0.062), (-0.165, 1, 0.044))
        ripples(s, (0, 0.39, 0.311), t)
    elif key == "hall":
        cam = lens(hallshot(s, t), 1 - 0.12 * v, (-0.071, 0, 0.072))
        ripples(s, (-0.792, -0.64, 0.346), t)
    elif key == "phones":
        cam = lens(
            glance("smile", max(0.001, ease(u, 0, 0.59))),
            1.033,
            (0, 0, -0.001),
            (0.20, 1, 0.014),
        )
    elif key == "socks":
        cam = lens(glance("grin", 1, 1), 0.94, (0, 0, -0.081), (-0.192, 1, 0.106))
    elif key == "mute":
        cam = lens(
            wide(layer=1), 0.473 - 0.035 * v, (0.291, 0.78, -0.172), (0.12, 1, 0.43)
        )
    elif key == "feet":
        # Hall side of the threshold. Low camera, warm boards and soft slippers.
        for j in range(-6, 7):
            s.box(
                (j * 0.18, 0, -0.032),
                (0.18, 4.5, 0.061),
                s.mat("f7b270", "d58156", 0.63, 4, lit=0.51),
            )
        s.box((0, -0.786, 0.56), (2.7, 0.06, 1.15), s.mat("ffd078", lit=1))
        s.box((0, -0.725, 0.056), (2.7, 0.063, 0.11), s.mat("965e61"))
        for i in [-1, 1]:
            p = ease(u, 0.06 + 0.24 * (i + 1), 0.48 + 0.24 * (i + 1))
            h = 0.066 + 0.136 * sin(pi * p)
            x = i * 0.136
            y = -0.46 + 0.687 * p
            col = s.mat("583752", "382349", 0.86, 1)
            rod(s, (x, y, h), (x, -0.08, h + 1.02), 0.092, col)
            s.oval(
                (x, y + 0.058, h),
                (0.112, 0.181, 0.064),
                s.mat("b46c9e", "724574"),
                n=36,
            )
            puff(
                s,
                (x, y + 0.12, h + 0.014),
                (0.117, 0.132, 0.068),
                s.mat("f2a5a4", "b3607c"),
                ex=0.79,
            )
        cam = Camera((0, 0, 0.21), (0.29, 1, 0.26), 0.873 - 0.096 * v)
    elif key == "door":
        cam = hallshot(s, t, 0.008 + 0.87 * ease(u, 0, 0.81), True, True)
    elif key in ("drop", "eyes", "act"):
        mood = (
            ("wow" if key == "drop" else "fake") if key != "act" or u < 0.52 else "peek"
        )
        lift = 0.131 * (1 - ease(u, 0.07, 0.72)) if key == "drop" else 0
        cam = pretend(
            s, k, t, mood, 0.08 + 0.169 * sin(pi * u) if key == "drop" else 0.126, lift
        )
        if key == "drop":
            cam = lens(cam, 1.3 - 0.27 * v, (0, 0, lift * 0.77))
        if key == "eyes":
            cam = lens(cam, 1 - 0.124 * v, eye=(0.167, 1, 0.78))
        if key == "act":
            cam = lens(cam, 1.048 + 0.078 * v, eye=(-0.37, 1, 0.831))
    elif key in ("fail", "fall", "one"):
        cam = screen(s, u, key == "fall", key == "one")
        if key == "fall":
            cam = lens(cam, 0.961 - 0.056 * v)
        if key == "one":
            cam = lens(cam, 0.995 - 0.083 * v)
    elif key == "dress":
        room(s, 0.56, True)
        bed(s)
        a = ease(u, 0.2, 0.69)
        bear(s, k, (0, 0.18, 0.54 + 0.013 * sin(u * 2 * pi)), ry(0.099 * cos(6 * u)), a)
        starbursts(s, 0, 0.28, 0.736, (u - 0.57) * 2.2)
        cam = Camera((0, 0.18, 0.385), (-0.28 + 0.45 * v, 1, 0.113), 1.026 - 0.14 * v)
    elif key == "decoy":
        if u < 0.44:
            cam = glance("grin", 1, 1)
        else:
            cam = lens(teddy(), 1.32 - 0.23 * v)
    elif key == "still":
        cam = (
            lens(hallshot(s, t, 0.76, True, True), 0.776, (0.08, 0, 0.211))
            if u < 0.41
            else lens(teddy(), 0.92 - 0.139 * v, eye=(-0.31, 1, 0.72))
        )
    elif key == "invite":
        room(s, 0.78, True)
        bed(s, False)
        blanket(s, 0.35 + 0.65 * v, opening=True, layer=1, breath=0.012 * sin(t * 3))
        puppy(
            s,
            (0.132, 0.914, 0),
            t,
            "down",
            -0.79,
            0.89,
            nod=0.26 + 0.31 * v,
            turn=0.37,
            blink=1 - ease(u, 0.17, 0.37),
        )
        cam = Camera((0, 0.413, 0.407), (0.048, 1, 0.28), 1.58 - 0.22 * v)
    elif key == "dog":
        hideout()
        puppy(
            s,
            (-0.046, 0.59 - 0.581 * v, 0),
            t,
            "walk",
            pi - 0.075,
            0.833,
            nod=0.033,
            turn=-0.63,
        )
        cam = Camera((0, 0.254, 0.375), (-0.417, 1, 0.246), 1.42 - 0.26 * v)
    elif key == "snore":
        hideout()
        puppy(
            s, (0, 0.012, 0), t, "chin", -0.441, 1.08, nod=0.141, turn=0.24, roll=-0.12
        )
        cam = Camera((0.13, 0.24, 0.219), (-0.044, 1, 0.207), 0.814 - 0.109 * v)
    elif key == "live":
        cam = lens(teddy(live=True), 1.55, (0, 0.256, -0.017), (0.16, 1, 0.4))
        puppy(s, (-0.163, 0.791, 0), t, "chin", -0.47, 0.833, nod=0.17, turn=0.23)
    elif key == "tuck":
        a = ease(u, 0.115, 0.67)
        cam = lens(teddy(a, True), 1.079)
        p = vec(
            -0.277 - 0.59 * (1 - ease(u, 0, 0.19) + ease(u, 0.718, 1)),
            0.038 - 0.068 * a,
            0.339 + 0.052 * a,
        )
        rod(
            s,
            p + [-0.53, 0.01, 0.143],
            p + [-0.082, 0, 0],
            0.087,
            s.mat("d995b7", "7d4e85"),
        )
        s.oval(p, (0.137, 0.074, 0.068), colors(s, k)[1], ry(-0.27))
        s.oval(p + [0.032, 0.006, 0.044], (0.077, 0.042, 0.048), colors(s, k)[1])
    elif key == "mom":
        cam = lens(
            hallshot(s, t, 0.802, True, True), 0.91 - 0.092 * v, (0.06, 0, 0.138)
        )
    elif key == "knew":
        if u < 0.595:
            cam = lens(glance("wow", 1, 1), 1.026, (0, 0, 0.014), (0.024, 1, 0))
        else:
            cam = lens(
                hallshot(s, t, 0.83 * (1 - ease(u, 0.59, 0.98)), True, True), 1.018
            )
    elif key == "dark":
        hideout()
        a = ease(u, 0, 0.8)
        with at(s, (0, 0, 0.55)):
            kid(s, k, "tired", t, ry(-0.114) @ rx(-0.147), mode="play", release=a)
            game(
                s,
                (0.321 * a, 0.312 + 0.147 * sin(pi * a), -0.263 - 0.237 * a * a * a),
                rx(-0.31 - 1.16 * a),
                t,
            )
        s.lamps = [(p, r, np.array(c) * (1 - a)) for p, r, c in s.lamps]
        cam = Camera((0, 0.11, 0.436), (0.24, 1, 0.21), 1.03)
    elif key in ("warm", "bedtime", "sun", "loop"):
        if key == "loop" and u > 0.598:
            s = new()
            cam = outside(s, t - D, rise=0)
        else:
            mood = {
                "warm": "tired" if u < 0.72 else "sleep",
                "bedtime": "sleep",
                "sun": "sleep" if u < 0.37 else "wow",
                "loop": "grin",
            }[key]
            cam = hug(s, k, t, mood, v if key == "warm" else 1 - int(key == "loop"))
            game(s, (0.367, 0.289, 0.05), rx(-1.47), t)
            s.lamps.pop()
            if key == "warm":
                cam = lens(cam, 1.094 - 0.18 * v, eye=(0.245 - 0.17 * v, 1, 0.102))
            if key == "bedtime":
                cam = lens(cam, 0.997 + 0.257 * v, eye=(-0.287, 1, 0.168 + 0.136 * v))
            if key == "sun":
                cam = lens(cam, 1.08 - 0.16 * v, eye=(0.14, 1, 0.125))
            if key == "loop":
                cam = lens(cam, 0.993, (0, 0, 0.023), (-0.14, 1, 0.19))
    else:
        raise ValueError(key)
    # Lift the bed when faces approach the bottom caption line. Keep the loop
    # identical to the first frame and leave room for the title bounce.
    lift = dict(
        bed=134,
        dive=92,
        click=38,
        base=154,
        leak=108,
        beacon=132,
        cover=164,
        black=135,
        phones=110,
        socks=66,
        decoy=111,
        mute=64,
        invite=77,
        snore=75,
        live=103,
        knew=73,
        dark=88,
        warm=112,
        bedtime=105,
        sun=105,
        loop=134,
        dress=72,
    ).get(key, 0)
    cam.o = cam.o + cam.B[1] * (lift * cam.span / 1080)
    return s, cam
