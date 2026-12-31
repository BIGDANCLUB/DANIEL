"""DM-024. Draft in mm in Kirara's T pose. Reuse the shrine GLB writer."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shrine"))
from model import Actor, read, array, bounds
from fabric import (
    Cloth,
    vec,
    col,
    surface,
    profile,
    signed,
    mix,
    bell,
    smooth,
    sin,
    cos,
    pi,
    tau,
)

gold = col("ffca51")
light = col("fff6ba")
pink = col("e00061")
red = col("9a003e")
ink = col("230f27")
white = col("fffdf9")


class Kirara(Actor):
    def __init__(self):
        self.name = "kirara_kimono"
        d, data = read("../galmom/out/galmom_v1.vrm")
        self.doc, self.buf = d, bytearray(data)
        d["asset"]["generator"] = "DM-024 / Kirara"
        v = self.vrm = d["extensions"]["VRMC_vrm"]
        v["meta"]["name"] = "姫野キララ・初詣"
        nodes, meshes = d["nodes"], d["meshes"]
        d["nodes"], d["meshes"] = nodes[:52], []
        d["scenes"][0]["nodes"] = [0]
        mapping = {}
        for i, n in enumerate(nodes[52:], 52):
            k = int(n["name"][:2])
            if k in (7, 10, 11, 14, 15, 16, 17, 18, 19):
                continue
            mesh = meshes[n["mesh"]]
            mapping[i] = self.add(mesh)
            if k in (5, 8):
                for pr in mesh["primitives"]:
                    j = pr["attributes"]["POSITION"]
                    p = array(d, self.buf, j)
                    if k == 5:
                        f = smooth(1.474, 1.595, p[:, 1])
                        p[:, 0] *= 1 + 0.24 * f
                        p[:, 1] += 0.074 * f
                        p[:, 2] = p[:, 2] * (1 + 0.20 * f) - 0.017 * f
                    else:
                        p[:, [0, 2]] *= 1 - 0.36 * smooth(1.25, 1.12, p[:, 1, None])
                    bounds(d["accessors"][j], p)
        for group in v["expressions"].values():
            for ch in group.values():
                for bind in ch["morphTargetBinds"]:
                    bind["node"] = mapping[bind["node"]]
        v["firstPerson"]["meshAnnotations"] = [
            dict(b, node=mapping[b["node"]])
            for b in v["firstPerson"]["meshAnnotations"]
            if b["node"] in mapping
        ]
        self.mat = len(d["materials"])
        d["materials"].append(
            {
                "name": "Kinran",
                "doubleSided": True,
                "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": 1},
                "extensions": {"KHR_materials_unlit": {}},
            }
        )


from dress import body, Silk


def hem(a):
    m = Silk(a, "Susoyo", 0, a.silk)
    u, t = surface(144, 76)
    q = tau * (u - 0.5)
    w = smooth(0.0, 0.93, t)
    f = (4 * sin(13 * q + 2 * t) + 2 * cos(21 * q - 2 * t)) * w
    p = vec(
        (146 + 35 * w + f) * signed(sin(q), 0.7),
        934 - 760 * t,
        10 + (115 + 20 * w + f) * signed(cos(q), 0.73),
    )
    m.panel(
        p,
        u,
        t,
        0.92
        + 0.08 * cos(13 * q + t * 2)
        - 0.16 * sin(q) ** 2
        - 0.3 * bell((t - 0.1) / 0.06)
        - 0.27 * bell((q + 0.63 - 0.22 * t) / 0.026),
    )
    m.finish()


def sleeves(a, s, side):
    m = Silk(
        a,
        side + "Sleeve",
        lambda p: {
            7 if s == 1 else 30: 1 - smooth(299, 401, abs(p[..., 0])),
            8 if s == 1 else 31: smooth(299, 401, abs(p[..., 0])),
        },
        a.silk,
    )
    u, t = surface(64, 52)
    q = u * tau
    r = 66 - 18 * t + 5 * sin(4 * pi * t)
    p = vec(s * (101 + 430 * t), 1186 + r * cos(q), -13 + r * sin(q))
    m.panel(p, t * 0.49, 0.01 + u * 0.24, 0.77 + 0.18 * cos(q) + 0.05 * sin(18 * t))
    m.finish()
    # The lined wrist stays closed behind the palm even when seen end-on.
    j = 8 if s > 0 else 31
    m = Cloth(a, side + "Awase", j)
    u, t = surface(64, 14)
    q = tau * u
    m.grid(
        vec(
            s * (530 + t * 3), 1186 + 48 * (1 - t) * cos(q), -13 + 48 * (1 - t) * sin(q)
        ),
        mix(red, ink, smooth(0.12, 0.36, t)),
    )
    for start, end, c in [(535, 540, gold), (540, 555, ink), (555, 558, light)]:
        x = start + (end - start) * t - 27
        f = (x - 101) / 430
        r = 67 - 18 * f + 5 * sin(4 * pi * f)
        m.grid(
            vec(s * x, 1186 + r * cos(q), -13 + r * sin(q)),
            c * (0.87 + 0.13 * cos(q))[..., None],
        )
    m.ball(
        [s * 142, 1186, -13],
        [61, 64, 65],
        lambda q, t: mix(red, pink, 0.22 + 0.72 * t),
        w=j - 1,
    )
    m.finish()
    m = Silk(a, side + "Tamoto", 0, a.silk)
    u, t = surface(40, 72)
    for d in (1, -1):
        p = vec(
            s * (193 + 361 * u),
            1186 - 810 * t,
            -13 + d * (40 - 22 * t) * signed(sin(pi * u) * sin(pi * t), 0.32),
        )
        m.panel(
            p,
            u * 0.5,
            t,
            0.87
            + 0.1 * sin(15 * u + 2 * t)
            - 0.22 * bell((u - 0.034) / 0.02)
            - 0.2 * bell((u - 0.97) / 0.017),
        )
    m.finish()


def feet(a, s, side):
    j = 27 if s == 1 else 50
    m = Cloth(a, side + "Tabi", j)

    def foot(x, y, z):
        return vec(s * (116.8 + x + 0.036 * z), y, z)

    u, t = surface(80, 30)
    q = tau * u
    x = (48 + 5 * cos(q) + 2 * sin(pi * t)) * signed(sin(q), 0.76)
    z = 55 + 121 * signed(cos(q), 0.82)
    y = 1 + 58 * t + 6 * (z / 176) ** 4
    m.grid(
        foot(x, y, z),
        mix(
            gold,
            light,
            0.19
            + 0.24 * cos(7 * q)
            + 0.52 * bell((t - 0.73) / 0.09)
            - 0.67 * bell((t - 0.18) / 0.06),
        ),
    )
    for h in (1, 59):
        m.grid(foot(x * t, h + 6 * (z * t / 176) ** 4, 55 + (z - 55) * t), ink)
    w, c, l = profile(
        t,
        [
            (0, 42, 57, 116),
            (0.1, 47, 58, 116),
            (0.22, 45, 54, 112),
            (0.34, 42, 25, 84),
            (0.55, 35, 0, 47),
            (1, 39, -4, 42),
        ],
    )
    x = (w + 3 * cos(q)) * signed(sin(q), 0.87)
    gap = bell((x + 12) / 4) * smooth(0.68, 1, cos(q))
    b = smooth(0.44, 0.84, t)
    tabi = foot(
        x - 5 * b, 57 + 151 * t, c + l * signed(cos(q), 0.87) - 16 * gap + 7 * b
    )
    m.grid(
        tabi,
        mix(
            white,
            col("b5aec6"),
            0.11
            + 0.42 * sin(q) ** 2
            + 0.42 * gap
            + 0.11 * cos(23 * t)
            + 0.18 * bell((t - 0.94) / 0.02),
        ),
        {j: 1 - b, j - 1: b},
    )
    m.grid(mix(tabi[-1], foot(-5, 204, 3), t), col("c7bdd1"), j - 1)
    for height, c in [(6, ink), (12, gold), (48, light), (55, red)]:
        m.line(
            lambda t: foot(
                (51 + 5 * cos(t * tau)) * signed(sin(t * tau), 0.76),
                height + 6 * ((55 + 122 * signed(cos(t * tau), 0.82)) / 176) ** 4,
                55 + 122 * signed(cos(t * tau), 0.82),
            ),
            c,
            1.5,
            n=80,
        )
    m.ball(foot(-12, 104, 141), [9, 9, 8], gold)
    m.ball(foot(-12, 104, 148), [5, 5, 4], pink)
    for d in (-1, 1):

        def strap(t):
            return foot(
                -12 + (d * 50 + 12) * sin(t * pi * 0.5),
                97 + 27 * sin(t * pi) - 34 * t**4,
                132 - 108 * t,
            )

        m.line(strap, red, 10, m=12)
        m.line(lambda t: strap(t) + vec(0, 7, 0), gold, 5)
    m.line([foot(-12, 65, 132), foot(-12, 99, 132)], pink, 7)
    m.finish()
    m = Cloth(a, side + "Shin", j - 1)
    r = 23 + 14 * sin(t * pi)
    m.grid(
        foot(r * sin(q) - 30 * t, 140 + 388 * t, r * cos(q) + 26 * t),
        mix(col("ffc392"), col("ce7951"), 0.08 + 0.38 * sin(q) ** 2),
    )
    m.finish()


if __name__ == "__main__":
    actor = Kirara()
    body(actor)
    hem(actor)
    for s, side in [(1, "Left"), (-1, "Right")]:
        sleeves(actor, s, side)
        feet(actor, s, side)
    actor.save()
