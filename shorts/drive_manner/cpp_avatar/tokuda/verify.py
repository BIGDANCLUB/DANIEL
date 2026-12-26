"""Check VRM 1.0 metadata and skeleton against actual delivered files."""

import json
import struct
from pathlib import Path
from urllib.request import urlopen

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
    parents = {
        child: node["name"] for node in nodes for child in node.get("children", [])
    }
    assert all(nodes[v["node"]]["name"] == k for k, v in human.items())
    return {k: parents.get(v["node"]) for k, v in human.items()}


doc = load("out/tokuda_v1.vrm")
glb = load("out/tokuda_v1.glb")
v = doc["extensions"]["VRMC_vrm"]


def schema_refs(data):
    if isinstance(data, dict):
        for k, v in data.items():
            if k == "$ref" and not v.startswith("#"):
                yield v.split("#")[0]
            else:
                yield from schema_refs(v)
    if isinstance(data, list):
        for v in data:
            yield from schema_refs(v)


def get_schema(name):
    # Reuse v3/staff/Kanamori caches. Cache only missing official VRM
    # or glTF schema files here on a new checkout.
    assert name.endswith(".schema.json") and Path(name).name == name
    for folder in [
        ".cache/schemas",
        "../staff/.cache/schemas",
        "../v3/.cache/schemas",
        "../kanamori/.cache/v2/schemas",
    ]:
        file = Path(folder, name)
        if file.is_file():
            return json.loads(file.read_text())
    base = "https://raw.githubusercontent.com/"
    spec = (
        "vrm-c/vrm-specification/master/specification/VRMC_vrm-1.0/schema/"
        if name.startswith("VRMC_vrm.")
        else "KhronosGroup/glTF/main/specification/2.0/schema/"
    )
    target = Path(".cache/schemas", name)
    with urlopen(base + spec + name, timeout=25) as res:
        parsed = json.load(res)
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_text(json.dumps(parsed))
    return parsed


schemas = {}
pending = {"VRMC_vrm.schema.json"}
while pending:
    name = pending.pop()
    schemas[name] = get_schema(name)
    pending.update(set(schema_refs(schemas[name])).difference(schemas))
registry = Registry().with_resources(
    (k, Resource.from_contents(s, default_specification=DRAFT4))
    for k, s in schemas.items()
)
Draft4Validator(schemas["VRMC_vrm.schema.json"], registry=registry).validate(v)
assert v["meta"]["authors"] == ["ざまぁドライブ"]
assert v["meta"]["commercialUsage"] == "personalProfit"
assert (
    v["meta"]["avatarPermission"] == "onlyAuthor"
    and v["meta"]["allowRedistribution"] is False
)
assert v["meta"]["name"] == "得田さん"
assert len(tree(doc)) == len(doc["skins"][0]["joints"]) == 52
assert doc["nodes"] == glb["nodes"] and doc["meshes"] == glb["meshes"]
refs = [
    "../galmom/out/galmom_v1.vrm",
    "../out/minase_v6.vrm",
    "../kanamori/out/kanamori_v2.vrm",
]
for file in refs:
    assert tree(load(file)) == tree(doc)
assert (
    set(doc["extras"]["tokudaPerformance"]["takes"])
    == {clip["name"] for clip in glb["animations"]}
    == {"Stand", "Pay", "Walk", "Type", "TypeSeated", "Fan", "Laugh", "Shock", "Drive"}
)
expressions = v["expressions"]["preset"] | v["expressions"]["custom"]
assert {
    "blink",
    "blinkLeft",
    "blinkRight",
    "smug",
    "scheme",
    "scheme_glint",
    "typing",
    "pale",
    "pale_marks",
    "laugh",
    "lap",
    "typeGrip",
    "happy",
    "surprised",
    "sad",
    "relaxed",
    "lookUp",
    "lookDown",
    "lookLeft",
    "lookRight",
    "aa",
    "ih",
    "ou",
    "ee",
    "oh",
    "angry",
} <= expressions.keys()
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


for k in [
    "shadeColorFactor",
    "shadingToonyFactor",
    "shadingShiftFactor",
    "giEqualizationFactor",
]:
    assert skin(doc)[k] == skin(load(refs[0]))[k]
stats = {
    "VRMC_vrm": "1.0",
    "meta": v["meta"],
    "matchesHumanoidOf": refs,
    "jointCounts": {
        key: {"humanoid": len(tree(data)), "skin": len(data["skins"][0]["joints"])}
        for key, data in [("tokuda_v1", doc)] + [(Path(f).stem, load(f)) for f in refs]
    },
    "parents": tree(doc),
    "sameGeometryAndRig": True,
    "expressions": list(expressions),
    "MToon": skin(doc),
    "vertices": sum(
        doc["accessors"][p["attributes"]["POSITION"]]["count"]
        for m in doc["meshes"]
        for p in m["primitives"]
    ),
    "meshes": len(doc["meshes"]),
    "triangles": sum(
        doc["accessors"][p["indices"]]["count"] // 3
        for m in doc["meshes"]
        for p in m["primitives"]
    ),
}
Path("out/structure.json").write_text(
    json.dumps(stats, ensure_ascii=False, indent=2) + "\n"
)
print(
    "VRM 1.0 schema, metadata, MToon, 52 human bones, three reference hierarchies, expressions, clips OK"
)
