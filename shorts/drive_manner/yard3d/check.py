"""Read the shipped buffers, including all shared wheel instances and shape keys."""

import json
import sys
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "town3d/.cache/packages"))
from embreex import rtcore_scene, mesh_construction


class Model:
    def __init__(self, name):
        b = (here / "out" / (name + ".glb")).read_bytes()
        end = 20 + int.from_bytes(b[12:16], "little")
        self.d = json.loads(b[20:end])
        self.raw = b[end + 8 :]
        self.nodes = {n["name"]: n for n in self.d["nodes"]}

    def array(self, i):
        a = self.d["accessors"][i]
        v = self.d["bufferViews"][a["bufferView"]]
        dim = {"SCALAR": 1, "VEC3": 3}[a["type"]]
        typ = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        return np.frombuffer(self.raw, typ, a["count"] * dim, v["byteOffset"]).reshape(-1, dim)

    def points(self, n):
        for prim in self.d["meshes"][n["mesh"]]["primitives"]:
            p = self.array(prim["attributes"]["POSITION"])
            if "rotation" in n:
                # Mirrored wheels use a half turn, preserving orientation.
                assert abs(n["rotation"][1]) in [0, 1]
                if n["rotation"][1]:
                    p = p * [-1, 1, -1]
            yield p + n.get("translation", [0, 0, 0])

    def check_truck(self):
        assert len([n for n in self.nodes if n.startswith("Wheel")]) == 8
        pts = np.concatenate([p for n in self.nodes.values() if "mesh" in n for p in self.points(n)])
        print("Bounds", pts.min(0), pts.max(0))
        assert np.allclose(pts.min(0), [-1.25, 0, -6], atol=1e-5)
        assert np.allclose(pts.max(0), [1.25, 3.7, 6], atol=1e-5)
        assert {"Body", "Chrome", "Glass", "Windshield", "Rubber", "Livery"} <= {
            m["name"] for m in self.d["materials"]
        }

    def coverage(self, name):
        mesh = self.d["meshes"][self.nodes[name]["mesh"]]
        assert mesh["extras"]["targetNames"] == ["open"] and not any(mesh["weights"])
        prim = mesh["primitives"][0]
        p = self.array(prim["attributes"]["POSITION"])
        delta = self.array(prim["targets"][0]["POSITION"])
        faces = self.array(prim["indices"]).astype("i").reshape(-1, 3)
        u, y = np.meshgrid(np.linspace(-1, 1, 161), np.linspace(1.99, 2.925, 101))
        if name == "CurtainFront":
            starts = np.stack([u * 1.03, y, 0 * u + 6.1], 2)
            direction = [0, 0, -1]
        else:
            s = 1 if name == "CurtainL" else -1
            starts = np.stack(
                [u * 0 + s * 1.3, y, 4.391 + (u + 1) * 0.5 * (1.262 - 0.138 * (y - 1.99))], 2
            )
            direction = [-s, 0, 0]
        origins = np.ascontiguousarray(starts.reshape(-1, 3), dtype="f")
        dirs = np.tile(np.float32(direction), (len(origins), 1))
        values = []
        for t in (0, 0.5, 1):
            scene = rtcore_scene.EmbreeScene()
            mesh_construction.TriangleMesh(scene, np.ascontiguousarray(p + t * delta), faces)
            hit = scene.run(origins, dirs, output=1)["tfar"] < 0.48
            values.append(hit.mean())
        print(name, len(origins), "rays, coverage 0/0.5/1", np.round(values, 4))
        assert values[0] == 1 and 0.38 < values[1] < 0.75 and values[-1] < 0.21


def check():
    truck = Model("truck")
    truck.check_truck()
    Model("truck_far").check_truck()
    cab = truck.nodes["Cab"]["extras"]
    wheel = truck.nodes["SteeringWheel"]
    assert np.allclose(cab["steering_center"], wheel["translation"])
    assert np.isclose(np.linalg.norm(cab["steering_axis"]), 1)
    assert cab["driver_hip"][0] < 0
    assert "RestSign" in truck.nodes
    for s in ["Front", "R", "L"]:
        truck.coverage("Curtain" + s)
    yard = Model("yard")
    for n in ["HourHand", "MinuteHand"]:
        assert yard.d["nodes"].index(yard.nodes[n]) in yard.nodes["Clock"]["children"]
    assert {"SignLarge", "InfoDesk", "Departure18"} <= yard.nodes.keys()
    props = Model("props")
    for name in ["Coffee", "EmptyCones", "Phone", "Blanket"]:
        p = np.concatenate(list(props.points(props.nodes[name])))
        print(name, "size", np.round(np.ptp(p, axis=0), 4))


if __name__ == "__main__":
    check()
