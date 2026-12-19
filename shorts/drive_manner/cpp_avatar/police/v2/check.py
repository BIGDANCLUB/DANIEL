"""Compare both containers, down to animation samples, skin and uniform bytes."""

import json
import struct
from pathlib import Path

from jsonschema import Draft4Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT4


class Asset:
    def __init__(self, version, ext):
        self.data = Path(f"out/police_{version}.{ext}").read_bytes()
        magic, revision, size, n, kind = struct.unpack_from("<4sIII4s", self.data)
        assert (magic, revision, size, kind) == (b"glTF", 2, len(self.data), b"JSON")
        self.doc = json.loads(self.data[20 : 20 + n])
        length, kind = struct.unpack_from("<I4s", self.data, 20 + n)
        assert kind == b"BIN\0" and 28 + n + length == size
        self.start = 28 + n

    def view(self, i):
        bv = self.doc["bufferViews"][i]
        start = self.start + bv.get("byteOffset", 0)
        return self.data[start : start + bv["byteLength"]]

    def attribute(self, i):
        accessor = dict(self.doc["accessors"][i])
        data = self.view(accessor.pop("bufferView"))
        return accessor, data

    def material(self, i):
        mat = self.doc["materials"][i]
        tex = mat["pbrMetallicRoughness"].get("baseColorTexture")
        if not tex:
            return mat, None
        image = self.doc["images"][self.doc["textures"][tex["index"]]["source"]]
        return mat, self.view(image["bufferView"])


def check_vrm(doc):
    vrm = doc["extensions"]["VRMC_vrm"]
    schemas = Path("../staff/.cache/schemas").glob("*.schema.json")
    reg = Registry().with_resources(
        (p.name, Resource.from_contents(json.loads(p.read_bytes()), default_specification=DRAFT4))
        for p in schemas
    )
    Draft4Validator(reg.contents("VRMC_vrm.schema.json"), registry=reg).validate(vrm)
    meta = vrm["meta"]
    assert meta["authors"] == ["ざまぁドライブ"] and meta["commercialUsage"] == "personalProfit"
    bones = vrm["humanoid"]["humanBones"]
    assert len(bones) == 52
    assert all(doc["nodes"][info["node"]]["name"] == key for key, info in bones.items())
    expressions = vrm["expressions"]["preset"] | vrm["expressions"]["custom"]
    assert len(expressions) == 22
    for name, expression in expressions.items():
        for b in expression["morphTargetBinds"]:
            mesh = doc["meshes"][doc["nodes"][b["node"]]["mesh"]]
            target = mesh["extras"]["targetNames"][b["index"]]
            assert target == name or (name == "blink" and target in ("blinkLeft", "blinkRight"))
            assert all(len(p["targets"]) > b["index"] for p in mesh["primitives"])
    takes = doc["extras"]["policePerformance"]["takes"]
    assert len(takes) == 8
    return {
        "schema": "VRMC_vrm 1.0 OK",
        "metadata": meta,
        "bones": list(bones),
        "expressions": list(expressions),
        "springChains": len(doc["extensions"].get("VRMC_springBone", {}).get("springs", [])),
        "matchedTakes": {k: v["frames"] + 1 for k, v in takes.items()},
    }


def check(ext):
    old, new = Asset("v1", ext), Asset("v2", ext)
    a, b = old.doc, new.doc
    # Includes the full VRM extension, metadata, binds and policePerformance.
    for key in ["nodes", "skins", "scenes", "samplers", "extensions", "extras"]:
        assert a.get(key) == b.get(key), key
    skin = b["skins"][0]
    assert len(skin["joints"]) == 52
    index = skin["inverseBindMatrices"]
    assert old.attribute(index) == new.attribute(index)
    unchanged = []
    count = 0
    assert len(a["meshes"]) == len(b["meshes"])
    for first, second in zip(a["meshes"], b["meshes"]):
        name = first["name"]
        for field in ("name", "extras", "weights"):
            assert first.get(field) == second.get(field), (name, field)
        if int(name[:2]) not in (3, 7) and not 8 <= int(name[:2]) < 20:
            continue
        assert len(first["primitives"]) == len(second["primitives"])
        for p, q in zip(first["primitives"], second["primitives"]):
            assert old.material(p["material"]) == new.material(q["material"]), name
            assert old.attribute(p["indices"]) == new.attribute(q["indices"]), name
            assert p["attributes"].keys() == q["attributes"].keys()
            for key, value in p["attributes"].items():
                assert old.attribute(value) == new.attribute(q["attributes"][key]), (name, key)
            assert p.get("targets") is None and q.get("targets") is None
        unchanged.append(name)
    report = {
        "v1Bytes": len(old.data),
        "v2Bytes": len(new.data),
        "sameNodesAndSkin": True,
        "sameMorphNames": True,
        "unchangedMeshes": unchanged,
        "meshCount": len(b["meshes"]),
        "triangles": sum(
            b["accessors"][p["indices"]]["count"] // 3 for m in b["meshes"] for p in m["primitives"]
        ),
    }
    if ext == "vrm":
        report.update(check_vrm(b))
        assert old.view(a["images"][4]["bufferView"]) != new.view(b["images"][4]["bufferView"])
    else:
        assert len(a["animations"]) == len(b["animations"]) == 8
        for x, y in zip(a["animations"], b["animations"]):
            assert x["name"] == y["name"] and x["channels"] == y["channels"]
            assert len(x["samplers"]) == len(y["samplers"])
            for p, q in zip(x["samplers"], y["samplers"]):
                assert p["interpolation"] == q["interpolation"]
                for field in ("input", "output"):
                    assert old.attribute(p[field]) == new.attribute(q[field]), x["name"]
                count += 1
        report["matchedAnimationSamplers"] = count
    return report


report = {ext: check(ext) for ext in ("vrm", "glb")}
Path("out/v2/structure.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
print(
    "Matched rig, face keys, metadata and performance. GLB samplers:",
    report["glb"]["matchedAnimationSamplers"],
)
