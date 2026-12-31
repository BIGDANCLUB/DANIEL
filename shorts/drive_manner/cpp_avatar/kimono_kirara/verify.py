"""Schema, skeleton and byte-for-byte regression checks on the exported actors."""

import json
import subprocess
from pathlib import Path

import numpy as np
from jsonschema import Draft4Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT4

import sys

sys.path.insert(0, "../shrine")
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


def binds(d):
    v = d["extensions"]["VRMC_vrm"]
    return {
        key: [
            (d["nodes"][bind["node"]]["name"], bind["index"], bind["weight"])
            for bind in ch["morphTargetBinds"]
        ]
        for group in v["expressions"].values()
        for key, ch in group.items()
    }


def verify(name, source):
    out = Path("out/" + name + "_v1.vrm")
    assert out.stat().st_size < 45000000
    d, buf = read(out)
    src, raw = read(source)
    vrm = d["extensions"]["VRMC_vrm"]
    schema.validate(vrm)
    assert vrm["humanoid"] == src["extensions"]["VRMC_vrm"]["humanoid"]
    assert binds(d) == binds(src)
    names = {m["name"]: m for m in src["meshes"]}
    skin = d["skins"][0]
    for i in skin["joints"]:
        assert d["nodes"][i] == src["nodes"][i]
    assert np.array_equal(
        array(d, buf, skin["inverseBindMatrices"]),
        array(src, raw, src["skins"][0]["inverseBindMatrices"]),
    )
    for m in d["meshes"]:
        for n, pr in enumerate(m["primitives"]):
            a = pr["attributes"]
            weights = array(d, buf, a["WEIGHTS_0"])
            if weights.dtype.kind == "u":
                weights = weights / np.iinfo(weights.dtype).max
            assert np.allclose(weights.sum(1), 1, atol=1e-5)
            assert array(d, buf, a["JOINTS_0"]).max() < len(skin["joints"])
            prefix = m["name"][:2]
            if m["name"] not in names:
                continue
            if prefix not in ["05", "08"]:
                original = names[m["name"]]["primitives"][n]
                for attr in a:
                    assert np.array_equal(
                        array(d, buf, a[attr]),
                        array(src, raw, original["attributes"][attr]),
                    )
    assert d["extras"]["galmomPerformance"] == src["extras"]["galmomPerformance"]
    print(
        name,
        len(skin["joints"]),
        "joints",
        len(binds(d)),
        "expressions",
        out.stat().st_size,
        "bytes",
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
    })
    """,
            str(out),
        ],
        check=True,
    )


verify("kirara_kimono", "../galmom/out/galmom_v1.vrm")
