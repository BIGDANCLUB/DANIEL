"""Check the binary, human joints, all expression bindings and steering pose."""

import json
import struct
from pathlib import Path

import numpy as np
from jsonschema import Draft4Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT4
from finish import parse

cache = Path("../staff/.cache/schemas")
files = list(cache.glob("*.schema.json"))
if not files:
    raise RuntimeError("Populate staff/.cache/schemas with make -C ../staff verify")
registry = Registry().with_resources(
    (p.name, Resource.from_contents(json.loads(p.read_bytes()), default_specification=DRAFT4))
    for p in files
)
schema = Draft4Validator(registry.contents("VRMC_vrm.schema.json"), registry=registry)
base = parse("../staff/out/staff_v2.vrm")[0]["extensions"]["VRMC_vrm"]
reports = {}
for i in [1, 2, 3]:
    path = Path(f"out/mob{i}_v1.vrm")
    with path.open("rb") as stream:
        magic, version, size, n, kind = struct.unpack("<4sIII4s", stream.read(20))
    assert (magic, version, size, kind) == (b"glTF", 2, path.stat().st_size, b"JSON")
    doc, buf = parse(path)
    assert buf[4:8] == b"BIN\0"
    vrm = doc["extensions"]["VRMC_vrm"]
    schema.validate(vrm)
    assert vrm["humanoid"] == base["humanoid"]
    bones = vrm["humanoid"]["humanBones"]
    nodes = doc["nodes"]
    for name, b in bones.items():
        assert nodes[b["node"]]["name"] == name
    skin = doc["skins"][0]
    assert len(skin["joints"]) == len(bones) == 52
    assert not any(n["name"] in {"LeftTie", "RightTie", "ServingPlate"} for n in nodes)
    assert "VRMC_springBone" not in doc["extensions"]
    pose = doc["extras"]["driver"]
    assert pose["id"] == i and set(pose["rotations"]) == set(bones)
    assert np.allclose(np.linalg.norm(list(pose["rotations"].values()), axis=1), 1)
    assert pose["fps"] == 30
    assert set(pose["takes"]) == {str(7 + i), "12"}
    for cut, frames in pose["takes"].items():
        assert len(frames) == 46
        assert frames[0]["face"]["aa"] == frames[-1]["face"]["aa"] == 0
        assert max(f["face"]["aa"] for f in frames) == 1
        assert max(f["face"]["haa"] for f in frames) == 1
        assert all(0 <= v <= 1 for f in frames for v in f["face"].values())
        if cut == "12":
            assert 0.17 < np.ptp([f["yaw"] for f in frames]) < 0.20
    assert pose["belt"]["width"] == 0.045
    expr = vrm["expressions"]
    for group in ["custom", "preset"]:
        extra = {"haa"} if group == "custom" else set()
        assert set(expr[group]) == set(base["expressions"][group]) | extra
        for label, value in expr[group].items():
            assert value["morphTargetBinds"]
            for bind in value["morphTargetBinds"]:
                mesh = doc["meshes"][nodes[bind["node"]]["mesh"]]
                key = mesh["extras"]["targetNames"][bind["index"]]
                assert key == label or (label == "blink" and key in ["blinkLeft", "blinkRight"])
    vertex_count = 0
    triangle_count = 0
    for mesh in doc["meshes"]:
        for p in mesh["primitives"]:
            a = doc["accessors"][p["attributes"]["JOINTS_0"]]
            assert a["componentType"] == 5121
            view = doc["bufferViews"][a["bufferView"]]
            start = 8 + view.get("byteOffset", 0)
            joints = np.frombuffer(buf, dtype=np.uint8, count=4 * a["count"], offset=start)
            assert joints.max() < len(skin["joints"])
            vertex_count += a["count"]
            triangle_count += doc["accessors"][p["indices"]]["count"] // 3
    view = doc["bufferViews"][doc["images"][vrm["meta"]["thumbnailImage"]]["bufferView"]]
    at = 8 + view["byteOffset"]
    assert struct.unpack_from(">II", buf, at + 16) == (512, 512)
    reports[path.name] = {
        "VRMC_vrm": vrm["specVersion"],
        "schema": "passed",
        "humanBones": len(bones),
        "skinJoints": len(skin["joints"]),
        "expressions": sum(map(len, expr.values())),
        "seatedJoints": len(pose["rotations"]),
        "vertices": vertex_count,
        "triangles": triangle_count,
    }
    print(path, reports[path.name])
Path("out/schema.json").write_text(json.dumps(reports, indent=2) + "\n")
