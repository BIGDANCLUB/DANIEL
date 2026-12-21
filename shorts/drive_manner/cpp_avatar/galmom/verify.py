"""Check VRM 1.0 metadata and skeleton against actual delivered files."""

import json
import struct
from pathlib import Path

from jsonschema import Draft4Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT4


def load(name):
    with Path(name).open("rb") as f:
        magic, version, size, length, kind = struct.unpack("<4sIII4s", f.read(20))
        assert magic == b"glTF" and version == 2 and size == Path(name).stat().st_size
        assert kind == b"JSON"
        return json.loads(f.read(length))


def tree(doc):
    human = doc["extensions"]["VRMC_vrm"]["humanoid"]["humanBones"]
    nodes = doc["nodes"]
    parents = {child: node["name"] for node in nodes for child in node.get("children", [])}
    assert all(nodes[v["node"]]["name"] == k for k, v in human.items())
    return {k: parents.get(v["node"]) for k, v in human.items()}


doc = load("out/galmom_v1.vrm")
glb = load("out/galmom_v1.glb")
v = doc["extensions"]["VRMC_vrm"]
schema_dir = Path("../staff/.cache/schemas")
if not schema_dir.exists():
    schema_dir = Path("../v3/.cache/schemas")
schemas = {f.name: json.loads(f.read_text()) for f in schema_dir.glob("*.schema.json")}
registry = Registry().with_resources(
    (k, Resource.from_contents(s, default_specification=DRAFT4)) for k, s in schemas.items()
)
Draft4Validator(schemas["VRMC_vrm.schema.json"], registry=registry).validate(v)
assert v["meta"]["authors"] == ["ざまぁドライブ"]
assert v["meta"]["commercialUsage"] == "personalProfit"
assert v["meta"]["avatarPermission"] == "onlyAuthor" and v["meta"]["allowRedistribution"] is False
assert v["meta"]["name"] == "姫野キララ"
assert len(tree(doc)) == len(doc["skins"][0]["joints"]) == 52
assert doc["nodes"] == glb["nodes"] and doc["meshes"] == glb["meshes"]
refs = ["../out/minase_v4.vrm", "../kanamori/out/kanamori_v2.vrm"]
for file in refs:
    assert tree(load(file)) == tree(doc)
assert (
    set(doc["extras"]["galmomPerformance"]["takes"])
    == {clip["name"] for clip in glb["animations"]}
    == {"Drive","Window","ExitCar","Point","FoldArms","Rant","Phone"}
)
expressions = v["expressions"]["preset"] | v["expressions"]["custom"]
assert {"blink", "rant","phone","happy","surprised","sad","relaxed","lookUp","lookDown","lookLeft","lookRight", "aa", "ih", "ou", "ee", "oh", "angry"} <= expressions.keys()
for name, binding in expressions.items():
    for b in binding["morphTargetBinds"]:
        mesh = doc["meshes"][doc["nodes"][b["node"]]["mesh"]]
        key = mesh["extras"]["targetNames"][b["index"]]
        assert key == name or (name == "blink" and key in ["blinkLeft", "blinkRight"])
        assert all(len(p["targets"]) > b["index"] for p in mesh["primitives"])
mtoon = "VRMC_materials_mtoon"


def skin(asset):
    return next(
        m["extensions"][mtoon]
        for m in asset["materials"]
        if mtoon in m["extensions"] and "shadeColorFactor" in m["extensions"][mtoon]
    )


for k in ["shadeColorFactor", "shadingToonyFactor", "shadingShiftFactor", "giEqualizationFactor"]:
    assert skin(doc)[k] == skin(load(refs[0]))[k]
stats = {
    "VRMC_vrm": "1.0",
    "meta": v["meta"],
    "matchesHumanoidOf": refs,
    "parents": tree(doc),
    "sameGeometryAndRig": True,
    "expressions": list(expressions),
    "MToon": skin(doc),
    "vertices": sum(doc["accessors"][p["attributes"]["POSITION"]]["count"] for m in doc["meshes"] for p in m["primitives"]),
    "meshes": len(doc["meshes"]),
    "triangles": sum(
        doc["accessors"][p["indices"]]["count"] // 3 for m in doc["meshes"] for p in m["primitives"]
    ),
}
Path("out/structure.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n")
print("VRM 1.0 schema, metadata, MToon, 52 human bones, both reference hierarchies, expressions, clips OK")

