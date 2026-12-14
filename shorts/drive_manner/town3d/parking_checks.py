"""Check the two delivered files against the scene marks and the unmodified vehicle buffers."""

import hashlib
import io
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from embreex import mesh_construction, rtcore_scene
from PIL import Image

from beginner import OUTPUT, SOURCE, array, read_glb


def van_floor(mark, lo, hi):
    # Clip the actual undertray triangles against the plan rectangle swept
    # by the flap. Some long faces extend from one axle to the other.
    def clipped(triangle):
        poly = list(triangle)
        for ax, edge, side in [(0, lo[0], 1), (0, hi[0], -1), (2, lo[1], 1), (2, hi[1], -1)]:
            points = []
            for k, v in enumerate(poly):
                u = poly[k - 1]
                a, b = (u[ax] - edge) * side, (v[ax] - edge) * side
                if (a < 0) != (b < 0):
                    points.append(u + (v - u) * a / (a - b))
                if b >= 0:
                    points.append(v)
            poly = points
        return min((p[1] for p in poly), default=np.inf)

    doc, buf = read_glb(SOURCE.with_name("van.glb"))
    assert mark["yaw"] == 0

    def heights(i, origin, axes):
        node = doc["nodes"][i]
        assert "scale" not in node and "matrix" not in node
        origin = origin + axes * node.get("translation", [0, 0, 0])
        if "rotation" in node:
            assert node["rotation"] == [0, 1, 0, 0]
            axes = axes * [-1, 1, -1]
        if "mesh" in node:
            for p in doc["meshes"][node["mesh"]]["primitives"]:
                pos = origin + axes * array(doc, buf, p["attributes"]["POSITION"])
                if pos[:, 1].min() > 0.30 or np.any(pos.max(0)[::2] < lo) or np.any(pos.min(0)[::2] > hi):
                    continue
                tris = pos[array(doc, buf, p["indices"]).reshape(-1, 3)]
                hits = (tris.max(1)[:, ::2] >= lo).all(1) & (tris.min(1)[:, ::2] <= hi).all(1)
                for tri in tris[hits & (tris[:, :, 1].min(1) < 0.21)]:
                    yield clipped(tri)
        for child in node.get("children", []):
            yield from heights(child, origin, axes)

    (root,) = doc["scenes"][doc.get("scene", 0)]["nodes"]
    return min(heights(root, np.array(mark["position"]), np.ones(3)))


def marks():
    original, source = read_glb(SOURCE)
    doc, buf = read_glb(OUTPUT)
    assert buf[: len(source)] == source
    for k in ("meshes", "materials", "images", "bufferViews", "accessors"):
        assert doc[k][: len(original[k])] == original[k]
    old = original["nodes"]
    assert doc["nodes"][1 : len(old)] == old[1:]
    assert doc["nodes"][0]["children"][:-2] == old[0]["children"]
    report = {"originalBinaryPreserved": True, "sha256": hashlib.sha256(OUTPUT.read_bytes()).hexdigest()}
    frame = next(n for n in doc["nodes"] if n["name"] == "Frame")
    body = next(
        p
        for p in doc["meshes"][frame["mesh"]]["primitives"]
        if doc["materials"][p["material"]]["name"] == "Body"
    )
    scene = rtcore_scene.EmbreeScene()
    _model = mesh_construction.TriangleMesh(
        scene,
        array(doc, buf, body["attributes"]["POSITION"]),
        array(doc, buf, body["indices"]).reshape(-1, 3).astype("i"),
    )
    for n, sign in zip(doc["nodes"][-2:], (1, -1)):
        (p,) = doc["meshes"][n["mesh"]]["primitives"]
        v = array(doc, buf, p["attributes"]["POSITION"]) + n["translation"]
        assert np.allclose(np.ptp(v[:, :2], axis=0), [0.116, 0.185], atol=0.00002)
        assert (sign * v[:, 2] > 1.5).all() and v[:, 1].min() > 0.4 and v[:, 1].max() < 1.2
        c = array(doc, buf, p["attributes"]["COLOR_0"])
        local = (v[:, 0] - n["translation"][0]) * sign
        assert local[(c[:, 0] > 0.9) & (c[:, 2] < 0.1)].mean() < -0.01
        assert local[(c[:, 0] < 0.05) & (c[:, 1] > 0.16)].mean() > 0.01
        # Test the centroid of every front-facing triangle against the underlying
        # paint, excluding the narrow wrap-around cut edge.
        f = array(doc, buf, p["indices"]).reshape(-1, 3)
        normals = array(doc, buf, p["attributes"]["NORMAL"])
        q = v[f[sign * normals[f[:, 0], 2] > 0.8]].mean(1)
        ray = np.zeros_like(q, dtype="f")
        ray[:, 2] = -sign
        gap = scene.run((q - 0.02 * ray).astype("f"), ray, output=1)["tfar"] - 0.02
        assert len(gap) > 1000 and gap.min() > 0.0006 and gap.max() < 0.0015
        report[n["name"]] = {
            "sampledFilmOffsetMM": [round(float(d) * 1000, 3) for d in (gap.min(), gap.max())]
        }
    return report


def check(layout, nodes, mesh_array, doc, buffer):
    p = layout["coinParking"]
    screen = p["meter"]["display"]
    report = {"locks": {}, "kei": marks()}
    for item in [p["meter"], screen, *p["signs"]]:
        assert np.allclose(nodes[item["node"]], item["position"])
    states = screen["states"]
    content = [(Path("out") / state["file"]).read_bytes() for state in states.values()]
    assert len(set(content)) == 4
    assert all(Image.open(io.BytesIO(b)).size == (1248, 576) for b in content)
    material = next(m for m in doc["materials"] if m["name"] == screen["material"])
    tex = material["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    assert material["emissiveTexture"]["index"] == tex
    assert buffer(doc["images"][doc["textures"][tex]["source"]]["bufferView"]) == content[0]
    report["screens"] = list(states)
    with ZipFile(Path("out") / p["timer"]["archive"]) as images:
        assert len(images.infolist()) == 63
        report["timerFrames"] = len(images.infolist())
        for t in range(238, 301):
            path = Path("out") / (p["timer"]["file"] % t)
            png = images.read(path.name)
            if t in (238, 280, 300):
                assert path.read_bytes() == png
            frame = Image.open(io.BytesIO(png))
            assert (
                frame.size == (660, 321)
                and frame.mode == "RGBA"
                and frame.getchannel("A").getextrema() == (0, 255)
            )
    mark = layout["blocking"]["straddle"]
    for bay in layout["bays"]:
        i = bay["id"]
        tag, lock = bay["numberSign"], bay["lock"]
        for item in (tag, lock):
            assert np.allclose(nodes[item["node"]], item["position"])
        assert np.allclose(nodes[lock["flap"]], lock["pivot"])
        assert lock["axis"] == [1, 0, 0] and lock["down"] == 0
        fixed = mesh_array(lambda n, m, lock=lock: n == lock["node"])
        moving = mesh_array(lambda n, m, lock=lock: n == lock["flap"])
        x, y, z = lock["pivot"]
        dx, dy, dz = (moving - [x, y, z]).T
        assert np.all(abs(dx) < 0.68) and np.all(abs(fixed[:, 0] - x) < 1.04)
        times = np.linspace(lock["down"], lock["up"], 49)[:, None]
        heights = y + dy * np.cos(times) - dz * np.sin(times)
        depth = z + dy * np.sin(times) + dz * np.cos(times)
        peak = heights.max(1)
        assert np.all(np.diff(peak) > 0) and peak[0] < 0.06 and 0.15 < peak[-1] < 0.17
        assert heights.min() > 0.01 and fixed[:, 1].max() < 0.10
        data = {"downHeightM": round(float(peak[0]), 5), "upHeightM": round(float(peak[-1]), 5)}
        if i in mark["bays"]:
            floor = van_floor(mark, [x + dx.min(), depth.min()], [x + dx.max(), depth.max()])
            print("Bay and swept height, undertray height", i, peak.max(), floor)
            assert np.isfinite(floor) and floor > peak.max()
            data["minVanClearanceMM"] = round(float(floor - peak.max()) * 1000, 3)
        report["locks"][i] = data
    return report
