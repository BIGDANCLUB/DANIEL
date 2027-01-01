"""V8 identity checks, including sparse morph payloads and bind matrices."""

import sys
import subprocess
import json
from pathlib import Path
import numpy as np
from jsonschema import Draft4Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT4

sys.path.insert(0, "../shrine")
from model import read, array

file = Path("out/coat_minase_v1.vrm")
assert file.stat().st_size <= 30000000
src, b = read("../out/minase_v8.vrm")
d, data = read(file)
reg = Registry().with_resources(
    (
        p.name,
        Resource.from_contents(
            json.loads(p.read_bytes()), default_specification=DRAFT4
        ),
    )
    for p in Path("../staff/.cache/schemas").glob("*.schema.json")
)
v = d["extensions"]["VRMC_vrm"]
Draft4Validator(reg.contents("VRMC_vrm.schema.json"), registry=reg).validate(v)
assert src["nodes"][:84] == d["nodes"][:84]
assert src["extras"] == d["extras"]
assert src["extensions"]["VRMC_springBone"] == d["extensions"]["VRMC_springBone"]
for field in ["humanoid", "expressions", "lookAt", "firstPerson"]:
    assert src["extensions"]["VRMC_vrm"][field] == v[field]


def payload(doc, buf, i):
    def view(o):
        bv = doc["bufferViews"][o["bufferView"]]
        k = bv.get("byteOffset", 0)
        return buf[k : k + bv["byteLength"]]

    acc = doc["accessors"][i]
    result = [view(acc)] if "bufferView" in acc else []
    if "sparse" in acc:
        result.extend(view(acc["sparse"][k]) for k in ["indices", "values"])
    return result


def appearance(doc, buf, primitive):
    # Compare each actual image, regardless of its new index after repacking.
    mat = json.loads(json.dumps(doc["materials"][primitive["material"]]))
    for block in [mat, mat["pbrMetallicRoughness"]]:
        for name, ref in block.items():
            if name.endswith("Texture"):
                index = doc["textures"][ref["index"]]["source"]
                view = doc["bufferViews"][doc["images"][index]["bufferView"]]
                start = view.get("byteOffset", 0)
                ref["index"] = buf[start : start + view["byteLength"]]
    return mat


for x, y in zip(src["skins"], d["skins"], strict=True):
    assert x["joints"] == y["joints"]
    assert payload(src, b, x["inverseBindMatrices"]) == payload(
        d, data, y["inverseBindMatrices"]
    )
for node in [*range(84, 96), 98, 99, 101, 102, 103, 112, 113, 114]:
    old, new = [doc["meshes"][doc["nodes"][node]["mesh"]] for doc in [src, d]]
    assert old.get("extras") == new.get("extras")
    p, q = [m["primitives"][0] for m in (old, new)]
    assert appearance(src, b, p) == appearance(d, data, q)
    for x, y in zip(
        [p["attributes"]] + p.get("targets", []),
        [q["attributes"]] + q.get("targets", []),
        strict=True,
    ):
        assert x.keys() == y.keys()
        for field in x:
            assert payload(src, b, x[field]) == payload(d, data, y[field])
    f = array(src, b, p["indices"]).reshape(-1, 3)
    if node == 98:
        x = abs(array(src, b, p["attributes"]["POSITION"])[:, 0])
        f = f[(x[f] > 0.48).all(1)]
    np.testing.assert_array_equal(f, array(d, data, q["indices"]).reshape(-1, 3))
for group in v["expressions"].values():
    for key, expr in group.items():
        for bind in expr["morphTargetBinds"]:
            mesh = d["meshes"][d["nodes"][bind["node"]]["mesh"]]
            assert mesh["extras"]["targetNames"][bind["index"]] == key
print(
    file.stat().st_size,
    "bytes, 84 bones,",
    sum(map(len, v["expressions"].values())),
    "expressions",
)
subprocess.run(
    [
        "node",
        "-e",
        """
require('../staff/.cache/node_modules/gltf-validator')
.validateBytes(new Uint8Array(require('node:fs').readFileSync(process.argv[1])))
.then(({issues:i})=>{
 console.log(i.numErrors,'errors',i.numWarnings,'warnings')
 if(i.numErrors||i.numWarnings){console.error(i.messages.filter(m=>m.severity<2).slice(0,5));process.exitCode=1}
})
""",
        str(file),
    ],
    check=True,
)
