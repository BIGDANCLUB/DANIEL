"""Minase v8 -> DM-023. Keep the face rig, sparse shapes, UVs and articulated hands."""

import io
import sys

import numpy as np
from PIL import Image

import robes
from fabric import col, smooth
from model import Actor, array, bounds, read

sys.path.insert(0, "../v8/merge")
from neck import turn

source = "../out/minase_v8.vrm"


class Miko(Actor):
    priest = False

    def __init__(self, name):
        assert name in ("miko_a", "miko_b")
        self.name = name
        self.a = name == "miko_a"
        self.doc, data = read(source)
        self.buf = bytearray(data)
        d = self.doc
        d.pop("extras", None)
        d["asset"]["generator"] = "DM-023 / shrine v2"
        d["extensions"].pop("VRMC_springBone")
        d["extensionsUsed"] = ["VRMC_vrm", "KHR_materials_unlit"]
        self.vrm = v = d["extensions"]["VRMC_vrm"]
        v["meta"].update(name="巫女" + name[-1].upper(), version="2.0")
        # Strip pendant, hair springs and skirt joints. Both skins have the same rest rig.
        nodes, meshes = d["nodes"], d["meshes"]
        keep = sorted(b["node"] for b in v["humanoid"]["humanBones"].values())
        ids = {i: j for j, i in enumerate(keep)}
        for bone in v["humanoid"]["humanBones"].values():
            bone["node"] = ids[bone["node"]]
        d["nodes"] = [nodes[i] for i in keep]
        for node in d["nodes"]:
            children = [ids[i] for i in node.pop("children", []) if i in ids]
            if children:
                node["children"] = children
        ibm = array(d, data, d["skins"][0]["inverseBindMatrices"])[keep]
        self.rest = -ibm[:, 12:15] * 1000
        view = self.buffer(ibm.tobytes())
        d["accessors"].append(
            {
                "bufferView": view,
                "componentType": 5126,
                "type": "MAT4",
                "count": len(keep),
            }
        )
        d["skins"] = [
            {
                "name": name,
                "skeleton": 0,
                "joints": list(range(len(keep))),
                "inverseBindMatrices": len(d["accessors"]) - 1,
            }
        ]
        d["meshes"] = []
        d["scenes"] = [{"name": name, "nodes": [0]}]
        v["firstPerson"]["meshAnnotations"] = []
        lookup = np.array([ids.get(i, 0) for i in range(len(nodes))])
        for i in [*range(84, 96), 98, 99]:
            m = meshes[nodes[i]["mesh"]]
            pr = m["primitives"][0]
            attr = pr["attributes"]
            js = array(d, self.buf, attr["JOINTS_0"])
            js[:] = lookup[js]
            del js
            if i == 98:
                # Cut inside the cuff. Do not leave an upper arm or shoulder sticking out.
                faces = array(d, data, pr["indices"]).reshape(-1, 3)
                x = abs(array(d, data, attr["POSITION"])[:, 0])
                indices = faces[(x[faces] > 0.474).all(1)]
                subset, inv = np.unique(indices, return_inverse=True)
                pr["indices"] = self.attribute(inv.reshape(-1, 1), 5123)
                for group in [attr, *pr["targets"]]:
                    for k, j in group.items():
                        acc = d["accessors"][j]
                        group[k] = self.attribute(
                            (
                                array(d, data, j)[subset]
                                if k != "JOINTS_0"
                                else lookup[array(d, data, j)[subset]]
                            ),
                            acc["componentType"],
                            k == "POSITION",
                            acc.get("normalized", False),
                        )
                m["name"] = "Hands"
            elif i == 99:
                m["name"] = "Nails"
            elif i == 84 or 86 <= i <= 91:
                self.shape(pr, m["name"])
            ids[i] = self.add(m)
            v["firstPerson"]["meshAnnotations"].append({"node": ids[i], "type": "both"})
        for group in v["expressions"].values():
            for ex in group.values():
                binds = ex["morphTargetBinds"]
                binds[:] = [b for b in binds if b["node"] in ids]
                for b in binds:
                    b["node"] = ids[b["node"]]
                assert binds
        self.fringe = array(
            d,
            data,
            meshes[nodes[113]["mesh"]]["primitives"][0]["attributes"]["POSITION"],
        ).copy()
        self.palette()
        self.mat = len(d["materials"])
        d["materials"].append(
            {
                "name": "Shrine silk and trim",
                "doubleSided": True,
                "pbrMetallicRoughness": {"metallicFactor": 0, "roughnessFactor": 1},
                "extensions": {"KHR_materials_unlit": {}},
            }
        )

    def fit(self, m, p, w, delta):
        if m.name.endswith("Sode"):
            w = m.joint(p)
            scale = np.array([0.970, 0.845, 0.795])
            if callable(delta):
                delta = delta(p, None, None)
            if delta is not None:
                delta = delta * scale
            p = p * scale + np.array(
                [0, 1317.176 - 1368 * scale[1], -16.70 + 11 * scale[2]]
            )
            p[..., 0] -= np.sign(p[..., 0]) * 38
            shoulder = smooth(150, 86, abs(p[..., 0]))
            p[..., 1] -= shoulder * smooth(1318, 1373, p[..., 1]) * 17
            p[..., 2] *= 1 - 0.23 * shoulder
        elif m.name == "Kosode":
            # Smooth front panel and closed throat. The last ring sinks into the neck.
            x, y, z = np.moveaxis(p, -1, 0)
            y1 = np.interp(
                y,
                [1084, 1128, 1210, 1345, 1390, 1420, 1442, 1453, 1462, 1480],
                [1084, 1128, 1198, 1290, 1330, 1355, 1371, 1378, 1383, 1396],
            )
            f = smooth(1410, 1462, y)
            x1 = x * (0.855 - 0.19 * f)
            z1 = (z + 5) * (0.90 - 0.345 * f) - 5
            y1 -= smooth(1430, 1462, y) * smooth(-26, 46, z) * 14
            # Bring the crossover forward of the neck. Sink the inner edge into the stand.
            z1 += smooth(1412, 1453, y) * smooth(8, 48, z) * 13
            y1 += smooth(1412, 1453, y) * smooth(8, 48, z) * 8
            z1 += smooth(1120, 1190, y) * smooth(1415, 1330, y) * smooth(5, 90, z) * 19
            y1 -= smooth(30, 0, abs(x1)) * smooth(5, 40, z) * smooth(1400, 1460, y) * 13
            p = np.stack([x1, y1, z1], -1)
        elif m.name == "ObiHimo":
            p = p * [0.807, 1, 0.91]
        return p, w, delta

    def palette(self):
        d = self.doc

        def pbr(i):
            return d["materials"][i]["pbrMetallicRoughness"]

        def dye(k, colors):
            # A luminance ramp keeps the painted iris, pupil and individual hair fibres.
            image = d["images"][d["textures"][k]["source"]]
            v = d["bufferViews"][image["bufferView"]]
            o = v["byteOffset"]
            lum = Image.open(io.BytesIO(self.buf[o : o + v["byteLength"]])).convert("L")
            x, rgb = zip(*colors)
            lut = np.array(
                [
                    np.interp(np.arange(256), x, c)
                    for c in np.array([col(h) for h in rgb]).T
                ]
            ).T.astype("u1")
            result = Image.fromarray(lut[np.asarray(lum)])
            f = io.BytesIO()
            result.save(f, "PNG")
            image["bufferView"] = self.buffer(f.getvalue())

        dye(
            2,
            zip(
                [0, 17, 36, 70, 120, 180, 217, 255],
                (
                    (
                        "110809",
                        "2d1211",
                        "52241b",
                        "92512d",
                        "c28145",
                        "f3b762",
                        "ffd999",
                        "ffffff",
                    )
                    if self.a
                    else (
                        "060d18",
                        "0d1929",
                        "183344",
                        "345461",
                        "54858c",
                        "8ab9b9",
                        "bde1d9",
                        "ffffff",
                    )
                ),
            ),
        )
        dye(
            20,
            [
                (0, "000000"),
                (35, "714231" if self.a else "191c2e"),
                (255, "ffe6d0" if self.a else "c3d0ff"),
            ],
        )
        pbr(6)["baseColorFactor"] = (
            [0.102, 0.036, 0.025, 1] if self.a else [0.014, 0.016, 0.029, 1]
        )
        pbr(15).pop("baseColorTexture")
        pbr(15).update(baseColorFactor=[1, 0.715, 0.61, 1], roughnessFactor=0.57)

    def shape(self, pr, name):
        # Apply the same smooth deformation to the skin and every layer of the eye.
        def warp(p):
            q = p.copy()
            x, y, z = p.T * 1000
            u = abs(x)
            w = (
                smooth(0, 13, u)
                * smooth(27, 54, z)
                * smooth(1468, 1486, y)
                * smooth(1535, 1515, y)
                * smooth(74, 60, u)
            )
            h = (u - 34) / 23
            scale = 0.052 if self.a else -0.094
            q[:, 1] += (
                w * ((-2.85 if self.a else 2.05) * h + scale * (y - 1501)) * 0.001
            )
            q[:, 0] += w * np.sign(x) * (u - 34) * (-0.024 if self.a else 0.075) * 0.001
            if name == "Face":
                f = (
                    smooth(1412, 1440, y)
                    * smooth(1495, 1461, y)
                    * smooth(14, 45, u)
                    * smooth(-40, 24, z)
                )
                q[:, 0] += np.sign(x) * f * (0.0026 if self.a else -0.0017)
                q[:, 1] += (
                    smooth(1440, 1414, y)
                    * smooth(20, 55, z)
                    * (0.0025 if self.a else -0.002)
                )
            return q

        a = pr["attributes"]
        p = array(self.doc, self.buf, a["POSITION"])
        n = array(self.doc, self.buf, a["NORMAL"])
        orig = p.astype(float)
        out = warp(orig)
        if name == "Brow":
            u = np.clip((abs(orig[:, 0]) - 0.012) / 0.053, 0, 1)
            arc = np.sin(np.pi * u)
            out[:, 1] += (
                -0.002 + 0.0019 * arc if self.a else -0.001 - 0.0035 * arc + 0.0013 * u
            )
            out[:, 2] += 0.00065
        # Warp both endpoints so that blink/viseme seams stay closed.
        for target in pr["targets"]:
            acc = self.doc["accessors"][target["POSITION"]]
            if "sparse" in acc:
                sp = acc["sparse"]

                def field(key, dtype, n, sp=sp):
                    ref = sp[key]
                    offset = self.doc["bufferViews"][ref["bufferView"]][
                        "byteOffset"
                    ] + ref.get("byteOffset", 0)
                    return np.frombuffer(
                        self.buf, dtype, count=n * sp["count"], offset=offset
                    ).reshape(-1, n)

                ix = field(
                    "indices",
                    {5121: "u1", 5123: "<u2", 5125: "<u4"}[
                        sp["indices"]["componentType"]
                    ],
                    1,
                ).ravel()
                delta = field("values", "<f4", 3)
                start = orig[ix]
            else:
                delta = array(self.doc, self.buf, target["POSITION"])
                start = orig
            delta[:] = warp(start + delta) - warp(start)
            bounds(
                acc,
                (
                    np.vstack([delta, np.zeros((1, 3), "f")])
                    if len(delta) < len(p)
                    else delta
                ),
            )
        n[:] = turn(warp, orig, n)
        p[:] = out
        bounds(self.doc["accessors"][a["POSITION"]], p)


def build(name):
    from tied import hair

    a = Miko(name)
    hair(a)
    robes.top(a)
    for s in [1, -1]:
        robes.sleeve(a, s)
    robes.hakama(a)
    robes.sash(a)
    robes.footwear(a)
    a.save("v2")


if __name__ == "__main__":
    for name in sys.argv[1:] or ["miko_a", "miko_b"]:
        build(name)
