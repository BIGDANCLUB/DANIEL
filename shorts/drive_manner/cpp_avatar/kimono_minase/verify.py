"""Compare rig and expression bindings to the source, then run glTF Validator."""

import json
import subprocess
from pathlib import Path

import numpy as np
from jsonschema import Draft4Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT4

import sys

sys.path.insert(0, "../shrine")
from miko import source
from model import array, read

schemas = Path("../staff/.cache/schemas")
reg = Registry().with_resources(
    (
        p.name,
        Resource.from_contents(
            json.loads(p.read_bytes()), default_specification=DRAFT4
        ),
    )
    for p in schemas.glob("*.schema.json")
)
schema = Draft4Validator(reg.contents("VRMC_vrm.schema.json"), registry=reg)
src, raw = read(source)
vrm = src["extensions"]["VRMC_vrm"]
bones = vrm["humanoid"]["humanBones"]


def bindings(d):
    result = {}
    for group in d["extensions"]["VRMC_vrm"]["expressions"].values():
        for key, expr in group.items():
            items = []
            for b in expr["morphTargetBinds"]:
                n = d["nodes"][b["node"]]
                m = d["meshes"][n["mesh"]]
                index = b["index"]
                assert m["extras"]["targetNames"][index] == key
                if (
                    key == "seatDrape"
                    and n["name"] != "Hands"
                    and "arms and hands" not in n["name"]
                ):
                    continue
                name = "Hands" if "arms and hands" in n["name"] else n["name"]
                items.append((name, index, b["weight"]))
            assert items
            result[key] = items
    return result


def verify(name):
    path = Path("out/" + name + "_v1.vrm")
    assert path.stat().st_size < 45_000_000
    d, data = read(path)
    v = d["extensions"]["VRMC_vrm"]
    schema.validate(v)
    assert v["lookAt"] == vrm["lookAt"]
    assert bindings(d) == bindings(src)
    skin = d["skins"][0]
    assert len(skin["joints"]) == len(bones) == 52
    assert set(bones) == set(v["humanoid"]["humanBones"])
    for key, b in bones.items():
        old = src["nodes"][b["node"]]
        new = d["nodes"][v["humanoid"]["humanBones"][key]["node"]]
        assert new["name"] == old["name"] and new["translation"] == old["translation"]
    original = array(src, raw, src["skins"][0]["inverseBindMatrices"])
    np.testing.assert_array_equal(
        array(d, data, skin["inverseBindMatrices"]),
        original[sorted(b["node"] for b in bones.values())],
    )
    for mesh in d["meshes"]:
        pr = mesh["primitives"][0]
        a = pr["attributes"]
        if mesh["name"] == "Kinchaku":
            assert "JOINTS_0" not in a
            continue
        assert array(d, data, a["JOINTS_0"]).max() < 52
        assert np.allclose(array(d, data, a["WEIGHTS_0"]).sum(1), 1, atol=1e-5)
        if mesh["name"] in [
            "Fringe",
            "Ears",
            "Neck",
            "Face",
            "Brow",
            "EyeWhite",
            "Iris",
            "Lash",
            "LidLine",
            "EyeShine",
            "Teeth",
            "Tongue",
            "MouthIn",
        ]:
            m = next(m for m in src["meshes"] if m["name"] == mesh["name"])
            original = m["primitives"][0]
            np.testing.assert_array_equal(
                array(d, data, pr["indices"]), array(src, raw, original["indices"])
            )
            for field in ["POSITION", "NORMAL", "TEXCOORD_0", "COLOR_0"]:
                if field in a:
                    np.testing.assert_array_equal(
                        array(d, data, a[field]),
                        array(src, raw, original["attributes"][field]),
                    )
            if not pr.get("targets"):
                continue
            assert mesh["extras"]["targetNames"] == m["extras"]["targetNames"]
            for target in pr["targets"]:
                acc = d["accessors"][target["POSITION"]]
                assert acc["count"] == d["accessors"][a["POSITION"]]["count"]
                assert np.isfinite(acc["min"] + acc["max"]).all()
    print(
        path, path.stat().st_size, "bytes", len(bindings(d)), "expressions", flush=True
    )
    subprocess.run(
        [
            "node",
            "-e",
            """
    const validator=require('../staff/.cache/node_modules/gltf-validator')
    validator.validateBytes(new Uint8Array(require('node:fs').readFileSync(process.argv[1]))).then(({issues:i})=>{
      console.log(i.numErrors,'errors',i.numWarnings,'warnings')
      if(i.numErrors||i.numWarnings) {console.error(i.messages.filter(m=>m.severity<2).slice(0,5));process.exitCode=1}
    })""",
            str(path),
        ],
        check=True,
    )


verify("minase_kimono")
