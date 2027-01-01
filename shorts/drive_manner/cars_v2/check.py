"""Check the exported buffers against the actual production GLB."""

import numpy as np

from build import OUT, Car, read


def check():
    source = Car()
    v2 = Car()
    v2.doc, v2.data = read(OUT / "van_v2.glb")
    for key in ("scene", "scenes", "nodes"):
        assert v2.doc[key] == source.doc[key], key
    assert [m["name"] for m in v2.doc["materials"]] == list(source.materials)
    for a, b in zip(source.doc["meshes"], v2.doc["meshes"], strict=True):
        assert a["name"] == b["name"]
        for p, q in zip(a["primitives"], b["primitives"], strict=True):
            assert p["material"] == q["material"]
    assert not any("uri" in item for k in ["images", "buffers"] for item in v2.doc[k])
    for node, m, prim in v2.parts():
        if node["name"] in ["Cabin", "Cockpit", "SteeringWheel"] or m in [
            "Privacy",
            "Windshield",
            "Glass",
            "Hide",
            "Fabric",
            "Trim",
            "Thread",
            "Fascia",
        ]:
            for i in [*prim["attributes"].values(), prim["indices"]]:
                assert np.array_equal(source.array(i), v2.array(i)), (node["name"], m)
    a, b = bounds(source), bounds(v2, True)
    assert np.array_equal(a, b), (a, b)
    print(
        len(v2.doc["nodes"]),
        "nodes, matching extras, transforms, interior, windows and bounds",
        b,
    )
    print("Wheel clearance OK at 0, +/-15, +/-25 degrees")


def bounds(car, check_wheels=False):
    doc = car.doc
    rig = doc["nodes"][0]["extras"]
    pts = []

    def walk(i, t):
        node = doc["nodes"][i]
        t = t + node.get("translation", [0] * 3)
        if "mesh" in node:
            for prim in doc["meshes"][node["mesh"]]["primitives"]:
                p = car.array(prim["attributes"]["POSITION"])
                if "rotation" in node:
                    assert node["rotation"] == [0, 1, 0, 0]
                    p = p * [-1, 1, -1]
                pts.append(p + t)
                if check_wheels and not node["name"].startswith(
                    ("Wheel", "Axle", "Steer")
                ):
                    for label, o in rig["wheels"]["centers"].items():
                        near = (p + t) - o
                        if (abs(near) < [0.32, 0.38, 0.42]).all(1).any():
                            clearance(
                                near, car.array(prim["indices"]).reshape(-1, 3), label
                            )
        for child in node.get("children", []):
            walk(child, t)

    walk(0, np.zeros(3))
    return np.stack([np.concatenate(pts).min(0), np.concatenate(pts).max(0)])


def clearance(p, f, label):
    # Same rounded tyre envelope and edge sampling as cars3d/verify.py.
    a = p[f]
    box = np.array([0.3, 0.369, 0.409])
    a = a[((a.min(1) < box) & (a.max(1) > -box)).all(1)]
    if not len(a):
        return
    samples = [a.reshape(-1, 3)]
    for n in [1, 3, 7, 15, 31]:
        a = a[np.ptp(a, 1).max(1) > 0.042 * n]
        if not len(a):
            break
        t = np.arange(1, n + 1)[None, :, None] / (n + 1)
        samples.extend(
            [
                (a[:, i, None, :] * (1 - t) + a[:, (i + 1) % 3, None, :] * t).reshape(
                    -1, 3
                )
                for i in [0, 1, 2]
            ]
        )
        samples.append(a.mean(1))
    x, y, z = np.concatenate(samples).T
    for theta in np.deg2rad([-25, -15, 0, 15, 25] if label.startswith("F") else [0]):
        u = x * np.cos(theta) - z * np.sin(theta)
        r = np.hypot(y, z * np.cos(theta) + x * np.sin(theta))
        assert (
            np.maximum(
                abs(u) - 0.121 * np.minimum(1, 0.82 + (0.369 - r) * 5), r - 0.369
            ).min()
            >= -0.001
        ), label


if __name__ == "__main__":
    check()
