"""Compare each GLB with its own production asset, including seating variants."""

import io
import sys

import numpy as np
from PIL import Image

from check import bounds
from fleet import FleetCar, HERE, OUT, MODELS, number


def image_bytes(car, image):
    view = car.doc["bufferViews"][image["bufferView"]]
    start = view["byteOffset"]
    return car.data[start : start + view["byteLength"]]


def clearance(car, half_width):
    # Sample long triangle edges as well as vertices near each wheel.
    wheels = car.doc["nodes"][0]["extras"]["wheels"]
    radius = wheels["radius"]
    body = {"Frame", "Door_L", "Door_R", "Fascia", "Nose", "Liftgate", "Houses", "Cabin", "Cockpit"}
    for node, material, pr in car.parts():
        if node["name"] not in body:
            continue
        pos = car.array(pr["attributes"]["POSITION"]) + node.get("translation", [0, 0, 0])
        faces = car.array(pr["indices"]).reshape(-1, 3)
        for label, center in wheels["centers"].items():
            a = pos[faces] - center
            box = np.array([0.32, radius, radius + 0.06])
            a = a[((a.min(1) < box) & (a.max(1) > -box)).all(1)]
            if not len(a):
                continue
            points = [a.reshape(-1, 3)]
            for n in [1, 3, 7, 15, 31]:
                a = a[np.ptp(a, 1).max(1) > 0.042 * n]
                if not len(a):
                    break
                t = np.arange(1, n + 1)[None, :, None] / (n + 1)
                points.extend(
                    [
                        (a[:, i, None, :] * (1 - t) + a[:, (i + 1) % 3, None, :] * t).reshape(-1, 3)
                        for i in range(3)
                    ]
                )
                points.append(a.mean(1))
            x, y, z = np.concatenate(points).T
            for angle in ([-25, -15, 0, 15, 25] if label.startswith("F") else [0]):
                theta = np.deg2rad(angle)
                u = x * np.cos(theta) - z * np.sin(theta)
                r = np.hypot(y, z * np.cos(theta) + x * np.sin(theta))
                gap = np.maximum(
                    abs(u) - half_width * np.minimum(1, 0.82 + (radius - r) * 5), r - radius
                )
                assert gap.min() >= -0.001, (node["name"], material, label, angle, gap.min())


def check(name):
    src, kana, digits = MODELS[name]
    a = FleetCar(HERE.parent / (src + ".glb"))
    b = FleetCar(OUT / (name + "_v2.glb"))
    for key in ["scene", "scenes", "nodes"]:
        assert a.doc[key] == b.doc[key], key
    assert list(a.materials) == list(b.materials)
    assert np.array_equal(bounds(a), bounds(b)), name
    assert [m["name"] for m in a.doc["meshes"]] == [m["name"] for m in b.doc["meshes"]]
    assert not any("uri" in item for k in ["images", "buffers"] for item in b.doc[k])
    for i, im in enumerate(a.doc["images"]):
        assert b.doc["images"][i] == im

        assert image_bytes(a, im) == image_bytes(b, im)

    def untouched(node, m):
        return node not in [
            "Frame",
            "Nose",
            "LightOptics",
            "Liftgate",
            "Wheel_FL",
            "Door_R",
            "Door_L",
            "Greenhouse",
            "Fascia",
            "Coachwork",
        ] or m in [
            "Privacy",
            "Windshield",
            "Glass",
            "Hide",
            "Fabric",
            "Trim",
            "Thread",
            "Fascia",
            "Mirror",
            "Liner",
        ]

    count = 0
    plates = set()
    for (na, ma, pa), (nb, mb, pb) in zip(a.parts(), b.parts(), strict=True):
        assert (na, ma, pa["material"]) == (nb, mb, pb["material"])
        if untouched(na["name"], ma):
            assert pa == pb
            for i in [pa["indices"], *pa["attributes"].values()]:
                assert np.array_equal(a.array(i), b.array(i)), (name, na["name"], ma)
            count += 1
        if ma == "Plate":
            tex = b.materials[ma]["pbrMetallicRoughness"]["baseColorTexture"]
            im = b.doc["images"][b.doc["textures"][tex["index"]]["source"]]
            assert np.array_equal(
                Image.open(io.BytesIO(image_bytes(b, im))),
                number(kana, digits, name.startswith("kei")),
            )
            pos = b.array(pb["attributes"]["POSITION"])
            uv = b.array(pb["attributes"]["TEXCOORD_" + str(tex["texCoord"])])
            for sign in [-1, 1]:
                mask = pos[:, 2] * sign > 0
                if not mask.any():
                    continue
                plates.add(sign)
                u, v = uv[mask].T
                assert np.allclose(u, 0.5 + sign * pos[mask, 0] / 0.332)
                assert np.ptp(v) > 0.99 and abs(v.mean() - 0.5) < 0.01
                assert np.corrcoef(v, pos[mask, 1])[0, 1] < -0.9999
    assert len(plates) == 2
    clearance(b, 0.1325 if name == "sedan" else 0.084)
    print(
        name,
        len(a.doc["nodes"]),
        "nodes, identical bounds,",
        count,
        "untouched primitives, both plates OK",
    )


if __name__ == "__main__":
    for name in sys.argv[1:] or MODELS:
        check(name)
