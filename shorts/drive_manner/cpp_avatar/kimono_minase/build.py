"""DM-024 水無瀬. Run from kimono_minase, with python3 -B."""

import sys

sys.path.insert(0, "../shrine")
from miko import Miko, source, turn
from model import read, array, bounds
import robes, fringe, side
from tied import Hair
from accessories import ornament, bag
from tailoring import lower, obi, sleeve, top
from fabric import col, vec, smooth, surface, tau, sin, cos, pi, norm, spline, np


class Minase(Miko):
    # Only use the rig/mesh remapper and the v8 garment block from shrine.
    def shape(self, pr, name):
        pass

    def palette(self):
        pass

    def __init__(self):
        super().__init__("miko_a")
        self.name = "minase_kimono"
        self.vrm["meta"].update(name="水無瀬・初詣", version="1.0")
        self.vrm["meta"].pop("thumbnailImage", None)
        self.doc["asset"]["generator"] = "DM-024 / Minase"
        self.doc["scenes"][0]["name"] = self.doc["skins"][0]["name"] = self.name
        self.doc["materials"][self.mat]["name"] = "Silk"
        self.hair()

    def fit(self, m, p, w, delta):
        if m.name == "Kosode":
            p, w, delta = super().fit(m, p, w, delta)
            x, y, z = np.moveaxis(p, -1, 0)
            z *= 1 - 0.22 * smooth(1270, 1150, y)
            x *= 1 - 0.055 * smooth(1270, 1150, y)
        return p, w, delta

    def hair(self):
        src, data = read(source)

        def gather(p):
            x, y, z = p.T * 1000
            u = smooth(1540, 1380, y)
            return (
                vec(
                    x * (1 - 0.88 * u),
                    1445
                    + 0.063 * (y - 1445)
                    + 0.937 * np.logaddexp(0, (y - 1445) / 16) * 16,
                    z * (1 - 0.82 * u) - 121 * u,
                )
                * 0.001
            )

        for i in [112, 113, 114]:
            m = src["meshes"][src["nodes"][i]["mesh"]]
            pr = m["primitives"][0]
            attr = pr["attributes"]
            j = array(self.doc, self.buf, attr["JOINTS_0"])
            w = array(self.doc, self.buf, attr["WEIGHTS_0"])
            j[:] = [5, 0, 0, 0]
            w[:] = [1, 0, 0, 0]
            if i != 113:
                p = array(self.doc, self.buf, attr["POSITION"])
                n = array(self.doc, self.buf, attr["NORMAL"])
                keep = np.zeros(len(p), bool)
                if i == 112:
                    for _, _, q, _, r, c, *_ in fringe.parts(
                        dict(src, meshes=[m]), data
                    ):
                        if side.lock(m, q):
                            keep[r == c] = True
                n[~keep] = turn(gather, p[~keep].astype(float), n[~keep])
                p[~keep] = gather(p[~keep].astype(float))
                bounds(self.doc["accessors"][attr["POSITION"]], p)
                pr.pop("targets")
                m.pop("weights", None)
                m.pop("extras", None)
            node = self.add(m)
            self.vrm["firstPerson"]["meshAnnotations"].append(
                dict(node=node, type="thirdPersonOnly")
            )


def bun(a):
    h = Hair(a, "Chignon")
    u, v = surface(100, 52)
    theta = u * tau + v * 2.7
    b = (v - 0.5) * (pi - 0.002)
    r = cos(b) * (1 + 0.037 * cos(u * tau * 14) + 0.016 * sin(u * tau * 41))
    q = vec(r * sin(theta), r * cos(theta), sin(b))
    h.grid([0, 1457, -143] + q * [66, 51, 46], norm(q), u * 14, v)
    # Tuck the hair behind each ear into the underside of the twist.
    for side_sign in (-1, 1):
        t = np.linspace(0, 1, 42)
        for i in range(16):
            k = i / 15
            p = spline(
                [
                    (63, 1515, -22 - 24 * k),
                    (71 - 4 * k, 1488 + 25 * k, -37 - 19 * k),
                    (52 + 18 * k, 1459 + 28 * k, -53 - 15 * k),
                    (33 + 27 * k, 1435 + 32 * k, -71 - 12 * k),
                    (21 + 25 * k, 1425 + 23 * k, -103),
                    (14 + 12 * k, 1441, -139),
                ],
                t,
            )
            p[:, 0] *= side_sign
            normal = norm(
                vec(side_sign * (1 - 0.5 * t), -0.5 - 0.32 * t, -0.36 + 0.67 * t)
            )
            h.ribbon(p, normal, 9 + 2 * cos(i), 1.1, 0.83)
    for i in range(52):
        t = np.linspace(0, 1, 44)
        b = (t - 0.5) * pi * 0.94
        theta = i * tau / 52 + t * 2.7 + 0.025 * sin(5 * t + i)
        r = cos(b) * (1 + 0.037 * cos(i * tau * 14 / 52) + 0.019 * sin(i))
        q = vec(r * sin(theta), r * cos(theta), sin(b))
        h.ribbon(
            [0, 1457, -143] + q * [67, 52, 47], norm(q), 8 * cos(b) + 1.1, 1.25, 0.94
        )
    h.finish()


if __name__ == "__main__":
    a = Minase()
    bun(a)
    ornament(a)
    bag(a)
    top(a)
    for s in (1, -1):
        sleeve(a, s)
    lower(a)
    obi(a)
    robes.white = col("fffffe")
    robes.red = col("dfb46f")
    robes.footwear(a)
    a.save()
