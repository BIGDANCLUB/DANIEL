"""Validate the exported humanoid, expressions, skin and pose without any network requests."""

import json
import struct
from pathlib import Path

import numpy as np
from jsonschema import Draft4Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT4

folder = Path(__file__).resolve().parent
data = (folder / "out/husband_v1.vrm").read_bytes()
magic, version, size, length, kind = struct.unpack_from("<4sIII4s", data)
assert (magic, version, size, kind) == (b"glTF", 2, len(data), b"JSON")
doc = json.loads(data[20 : 20 + length])
binary = memoryview(data)[28 + length :]
vrm = doc["extensions"]["VRMC_vrm"]
files = sorted((folder.parent / "staff/.cache/schemas").glob("*.schema.json"))
assert files, "Need the staff VRM schema cache"
reg = Registry().with_resources(
    (p.name, Resource.from_contents(json.loads(p.read_bytes()), default_specification=DRAFT4)) for p in files
)
Draft4Validator(reg.contents("VRMC_vrm.schema.json"), registry=reg).validate(vrm)
nodes = doc["nodes"]
skin = doc["skins"][0]
assert "VRMC_springBone" not in doc["extensions"]
assert not any(
    any(label in n["name"].lower() for label in ["apron", "bib", "tie", "ribbon", "shirt", "plate"])
    for n in nodes
)
bones = vrm["humanoid"]["humanBones"]
for name, desc in bones.items():
    assert nodes[desc["node"]]["name"] == name
pose = doc["extras"]["husbandPose"]
assert set(pose["radians"]) <= set(bones)
expressions = {**vrm["expressions"]["preset"], **vrm["expressions"]["custom"]}
assert set(pose["expressions"]) <= set(expressions)
for exp in expressions.values():
    for bind in exp["morphTargetBinds"]:
        mesh = doc["meshes"][nodes[bind["node"]]["mesh"]]
        assert 0 <= bind["index"] < len(mesh["weights"])
for m in doc["meshes"]:
    for p in m["primitives"]:
        a = doc["accessors"][p["attributes"]["JOINTS_0"]]
        assert a["componentType"] == 5121
        v = doc["bufferViews"][a["bufferView"]]
        indices = np.frombuffer(binary, dtype=np.uint8, count=4 * a["count"], offset=v.get("byteOffset", 0))
        assert indices.max() < len(skin["joints"])
report = {
    "VRMC_vrm": vrm["specVersion"],
    "schema": "passed",
    "humanBones": len(bones),
    "skinJoints": len(skin["joints"]),
    "expressions": len(expressions),
    "seatedJoints": len(pose["radians"]),
}
(folder / "out/schema.json").write_text(json.dumps(report, indent=2) + "\n")
print(report)
