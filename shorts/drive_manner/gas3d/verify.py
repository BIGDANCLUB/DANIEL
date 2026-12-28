"""Read back final GLBs. Check dimensions, controller hierarchy and lane clearance."""

from io import BytesIO
import json
from pathlib import Path
import struct
import numpy as np
from PIL import Image

out = Path(__file__).resolve().parent / "out"


def verify(asset):
    raw = (out / (asset + ".glb")).read_bytes()
    magic, version, size, length, tag = struct.unpack_from("<4sIIII", raw)
    assert magic == b"glTF" and version == 2 and size == len(raw) and tag == 0x4E4F534A
    g = json.loads(raw[20 : 20 + length])
    data = memoryview(raw)[28 + length :]

    def view(i):
        v = g["bufferViews"][i]
        a = v.get("byteOffset", 0)
        return data[a : a + v["byteLength"]]

    def acc(i):
        a = g["accessors"][i]
        return np.frombuffer(
            view(a["bufferView"]), {5126: "<f4", 5121: "u1", 5123: "<u2", 5125: "<u4"}[a["componentType"]]
        ).reshape(a["count"], -1)

    for pic in g["images"]:
        with Image.open(BytesIO(view(pic["bufferView"]))) as image:
            assert max(image.size) <= 2048, (asset, pic, image.size)
    geom = []
    count = []
    for mesh in g["meshes"]:
        parts = []
        tris = 0
        for p in mesh["primitives"]:
            a = p["attributes"]
            pts = acc(a["POSITION"])
            idx = acc(p["indices"]).ravel()
            assert np.max(idx) < len(pts) and len(idx) % 3 == 0
            assert all(np.isfinite(acc(i)).all() and len(acc(i)) == len(pts) for i in a.values())
            assert np.max(abs(np.linalg.norm(acc(a["NORMAL"]), axis=1) - 1)) < 0.001
            if g["materials"][p["material"]]["name"] != "Contact":
                parts.append(pts)
            tris += len(idx) // 3
        count.append(tris)
        geom.append(np.vstack(parts) if parts else np.zeros((0, 3)))
    nodes = g["nodes"]
    total = sum(count[d["mesh"]] for d in nodes if "mesh" in d)
    assert size <= (45000000 if asset == "station" else 15000000)
    assert total <= (250000 if asset == "rescue" else 1500000) and len(g["materials"]) <= 60
    byname = {d["name"]: i for i, d in enumerate(nodes)}
    assert len(byname) == len(nodes)
    world = {}
    parents = {}

    def walk(i, M):
        d = nodes[i]
        m = np.eye(4)
        m[:3, 3] = d.get("translation", [0, 0, 0])
        x, y, z, w = d.get("rotation", [0, 0, 0, 1])
        v = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
        m[:3, :3] = (np.eye(3) + 2 * v @ (v + w * np.eye(3))) @ np.diag(d.get("scale", [1, 1, 1]))
        m = M @ m
        if "mesh" in d:
            world[d["name"]] = geom[d["mesh"]] @ m[:3, :3].T + m[:3, 3]
        for child in d.get("children", []):
            parents[nodes[child]["name"]] = d["name"]
            walk(child, m)

    for i in g["scenes"][0]["nodes"]:
        walk(i, np.eye(4))

    def span(key):
        return np.ptp(world[key], axis=0)

    print(
        f'{asset}  {size:,} bytes   {total:,} triangles   {len(g["materials"])} materials   {len(g["images"])} images'
    )
    if asset == "station":
        for key in ["Price205", "Price175"]:
            assert parents[key] == "PriceTower"
        assert sorted(map(tuple, world["Price205"])) == sorted(map(tuple, world["Price175"]))
        assert abs(world["PriceTower"][:, 1].max() - 5.5) < 0.001
        for key, x in [("Pump", 0), ("Pump_1", 7)]:
            p = world[key]
            assert np.allclose((p.max(0) + p.min(0))[[0, 2]] * 0.5, [x, 0], atol=0.003)
            assert abs(span(key)[2] - 5.5) < 0.005
        for x, w in [(-2.6, 2.34), (2.6, 1.9), (9.6, 2.34)]:
            for key, p in world.items():
                inside = (
                    (abs(p[:, 0] - x) < w / 2) & (abs(p[:, 2]) < 2.52) & (p[:, 1] > 0.027) & (p[:, 1] < 1.96)
                )
                assert not inside.any(), (key, p[inside][0])
    elif asset == "rescue":
        assert "Beacon" in byname
        assert len([k for k in byname if k.startswith("Wheel_")]) == 4
        p = np.vstack(list(world.values()))
        assert 5 <= np.ptp(p[:, 2]) <= 6 and abs(p[:, 1].min()) < 0.0001
        print("vehicle xyz", np.round(np.ptp(p, axis=0), 4))
    elif asset == "props":
        for k in ["Bill", "Ticket", "Triangle", "Can", "Cone", "Nozzle", "Meter", "Heater"]:
            assert parents[k] == "World"
        assert parents["FuelLamp"] == parents["FuelNeedle"] == "Meter" and parents["HeatKnob"] == "Heater"
        assert abs(span("Meter")[0] - 0.42) < 0.0001 and abs(span("Heater")[0] - 0.30) < 0.0001
        assert np.allclose(span("Ticket")[:2], [0.105, 0.148])
    else:
        assert np.isclose(nodes[byname["Guardrail"]]["translation"][2], -1.8)
        assert "EmergencyPhone" in world and "KilometrePost" in world


if __name__ == "__main__":
    for key in ["station", "rescue", "props", "roadside"]:
        verify(key)
    for key in "abcdefgh":
        with Image.open(out / "views" / (key + ".jpg")) as im:
            assert im.size == (1080, 1462)
    with Image.open(out / "overview.jpg") as im:
        print("overview", im.size)
