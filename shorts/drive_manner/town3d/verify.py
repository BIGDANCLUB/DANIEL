"""Metre and sight-line checks on the actual delivered buffers, independent of the builder."""

import sys, struct, json, io, math, hashlib
from pathlib import Path
import numpy as np
from PIL import Image

sys.path.insert(0, ".cache/packages")
from embreex import rtcore_scene, mesh_construction
from parking_checks import check

out = Path("out")
layout = json.loads((out / "layout.json").read_text())
glb = (out / "town.glb").read_bytes()
magic, version, length, size, tag = struct.unpack_from("<4sIIII", glb, 0)
assert magic == b"glTF" and version == 2 and length == len(glb) and tag == 0x4E4F534A
doc = json.loads(glb[20 : 20 + size])
raw = memoryview(glb)[28 + size :]


def buffer(i):
    view = doc["bufferViews"][i]
    return raw[view["byteOffset"] : view["byteOffset"] + view["byteLength"]]


def data(i):
    access = doc["accessors"][i]
    a = np.frombuffer(
        buffer(access["bufferView"]), {5126: "f", 5125: "I", 5123: "H", 5121: "B"}[access["componentType"]]
    )
    assert np.isfinite(a).all()
    return a


def read_nodes(i, base):
    node = doc["nodes"][i]
    pos = base + np.array(node.get("translation", [0, 0, 0]))
    assert not {"matrix", "rotation", "scale"}.intersection(node)
    nodes[node["name"]] = pos
    if "mesh" in node:
        for p in doc["meshes"][node["mesh"]]["primitives"]:
            m = doc["materials"][p["material"]]
            v = data(p["attributes"]["POSITION"]).reshape(-1, 3) + pos
            f = data(p["indices"]).astype("i").reshape(-1, 3)
            assert f.max() < len(v) and f.min() >= 0
            chunks.append((node["name"], m["name"], m.get("alphaMode", "OPAQUE"), v, f))
    for j in node.get("children", []):
        read_nodes(j, pos)


chunks = []
nodes = {}
for i in doc["scenes"][0]["nodes"]:
    read_nodes(i, np.zeros(3))
triangles = sum(len(c[4]) for c in chunks)
assert triangles == json.loads((out / "stats.json").read_text())["triangles"]
assert len(doc["extensions"]["KHR_lights_punctual"]["lights"]) == 4
assert all("bufferView" in i for i in doc["images"])
assert np.allclose(nodes["Dessert"], layout["dessert"]["case"])
assert all(k in nodes for k in ["Spoon", "Entrance_door", "Door_bell", "Dessert_custard", "Last_card"])
report = {
    "sha256": hashlib.sha256(glb).hexdigest(),
    "triangles": triangles,
    "embeddedImages": len(doc["images"]),
    "checkedBays": len(layout["bays"]),
}


def mesh_array(test):
    return np.concatenate([v for n, m, a, v, f in chunks if test(n, m)])


def trace(select, origins, rays):
    scene = rtcore_scene.EmbreeScene()
    hit = []
    for n, m, a, v, f in chunks:
        if select(n, m, a):
            hit.append((n, m, v, f))
    off = np.cumsum([0] + [len(q[2]) for q in hit[:-1]])
    vertices = np.concatenate([q[2] for q in hit]).astype("f")
    faces = np.concatenate([q[3] + k for q, k in zip(hit, off)]).astype("i")
    obj = mesh_construction.TriangleMesh(scene, vertices, faces)
    cast = scene.run(
        np.ascontiguousarray(origins, dtype="f"), np.ascontiguousarray(rays, dtype="f"), output=1
    )
    return cast["tfar"], [
        hit[i][:2]
        for i in np.searchsorted(np.cumsum([len(o[3]) for o in hit]), cast["primID"], side="right")
    ]


# Check the served spoon's lower vertices against the top of the plate, rims and syrup.
sp = mesh_array(lambda n, m: n == "Spoon")
p = sp.copy()
p[:, 1] += 1
gap, _ = trace(lambda n, m, a: n == "Dessert" and m != "Contact", p, np.tile([0, -1, 0], (len(p), 1)))
gap = gap - 1
print("spoon clearance m", gap.min())
assert gap.min() > -0.00012 and gap.min() < 0.00075
report["spoonClosestVertexToPlateMM"] = round(float(gap.min() * 1000), 4)
# Image registration of the baked paint across long baselines (paint is deliberately chipped), compared to the JSON.
lot = next(i for i in doc["images"] if i["name"].startswith("Lot /"))
im = np.array(Image.open(io.BytesIO(buffer(lot["bufferView"]))).convert("L"))


def tone(x, z):
    u = round((x + 11) / 22 * im.shape[1])
    v = round(z / 14 * im.shape[0])
    return np.median(im[v - 6 : v + 7, u - 6 : u + 7])


assert len(layout["bays"]) == 6
for x in layout["paint"]["separatorX"]:
    assert np.median([tone(x, z) for z in np.arange(2.64, 7.6, 0.04)]) > 162 and tone(x, 7.6) > 151
    assert tone(x, 7.94) < 141
for bay in layout["bays"]:
    x, y, z = bay["center"]
    assert tone(x, z) < 150
    assert np.allclose(np.diff(bay["boundsXZ"], axis=0), [2.5, 5])
    stops = mesh_array(lambda n, m: n == "Parking_surface" and m == "Cement")
    for sx, _, sz in bay["wheelStops"]:
        footprint = stops[(abs(stops[:, 0] - sx) < 0.32) & (abs(stops[:, 2] - sz) < 0.111)]
        assert len(footprint) and 0.11 < footprint[:, 1].max() < 0.119
# Conservative tyre & body checks. Models under development are never imported.
vehicles = {
    "minivan": (1.91, 5.0, 1.97, 3.02, 0.36),
    "passenger": (1.8, 4.62, 1.52, 2.76, 0.334),
    "small": (1.49, 3.4, 1.67, 2.48, 0.293),
}
report["vehicleAssumptions"] = {}
for name, (w, l, h, base, rad) in vehicles.items():
    stopH = 0.12
    back = 4.8 if name != "small" else layout["blocking"]["minaseCar"]["position"][2]
    # Clearance to the far face of the upper bound at the stop height.
    clearance = (
        back
        - base / 2
        - math.sqrt(rad**2 - (rad - stopH) ** 2)
        - layout["bays"][0]["wheelStops"][0][2]
        - 0.095
    )
    r = {
        "width": w,
        "length": l,
        "height": h,
        "wheelbase": base,
        "radius": rad,
        "sideToStripeCenter": round((2.5 - w) / 2, 3),
        "tyreClearanceLowerBound": round(clearance, 4),
        "paintBeyondFront": round(layout["paint"]["z"][1] - (back + l / 2), 3),
    }
    assert clearance > 0 and w < 2.5 and l <= 5.0 and r["paintBeyondFront"] > 0.36
    report["vehicleAssumptions"][name] = r


def solid(n, m, a):
    return a == "OPAQUE" and n != "Sky"


orig = []
dirs = []
for bay in layout["bays"]:
    x, _, z = bay["center"]
    for i in np.linspace(-0.955, 0.955, 9):
        for j in np.linspace(-2.5, 2.5, 23):
            orig.append([x + i, 0.135, z + j])
            dirs.append([0, 1, 0])
t, _ = trace(solid, orig, dirs)
assert np.all(t > 1.97 - 0.135)
report["vanBodyTestPoints"] = len(t)
orig = []
dirs = []
for k in ["window", "staff_view", "dash"]:
    pos = np.array(layout["cameras"][k]["position"])
    orig.append(pos)
    dirs.append(np.array([0, 1.32, 4.8]) - pos)
t, hits = trace(solid, orig, dirs)
print("view to van", t, hits)
assert min(t) >= 1
report["vanCenterVisibleFrom"] = ["window", "staff_view", "dash"]
z = np.linspace(13.99, 16.6, 221)
p = np.array([[0.521, 1, zi] for zi in z])
toSurface, _ = trace(solid, p, np.tile([0, -1, 0], (len(p), 1)))
assert toSurface.max() < 1.135 and np.max(np.abs(np.diff(toSurface))) < 0.03
report["sampledDrivewayMaxStep"] = round(float(np.max(np.abs(np.diff(toSurface)))), 4)
report["coinParking"] = check(layout, nodes, mesh_array, doc, buffer)
print(json.dumps(report, indent=2))
(out / "checks.json").write_text(json.dumps(report, indent=2) + "\n")
