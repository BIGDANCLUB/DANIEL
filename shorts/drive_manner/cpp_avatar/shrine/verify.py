"""Schema, skeleton and byte-for-byte regression checks on the exported actors."""

import json
import subprocess
from pathlib import Path

import numpy as np
from jsonschema import Draft4Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT4

from model import actors, array, read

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


for name, (source, _) in actors.items():
    out = Path("out/" + name + "_v1.vrm")
    assert out.stat().st_size < 30000000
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
            if name != "priest" and prefix in {
                "01",
                "02",
                "08",
                "20",
                "21",
                "22",
                "23",
                "24",
                "25",
                "26",
            }:
                source_mesh = names[m["name"]]
                keys = m.get("extras", {}).get("targetNames", [])
                assert keys == source_mesh.get("extras", {}).get("targetNames", [])
                assert len(pr.get("targets", [])) == len(keys)
                p = array(d, buf, a["POSITION"])
                for target in pr.get("targets", []):
                    delta = array(d, buf, target["POSITION"])
                    assert delta.shape == p.shape and np.isfinite(delta).all()
                    assert abs(delta).max() < 0.05
                if prefix == "08":
                    old = source_mesh["primitives"][n]["attributes"]
                    q = array(src, raw, old["POSITION"])
                    np.testing.assert_allclose(
                        p[q[:, 1] <= 1.42], q[q[:, 1] <= 1.42], atol=1e-7
                    )
                continue
            if prefix in ["01", "02", "03", "08", "12"] or 20 <= int(prefix) <= 26:
                old = names[m["name"]]["primitives"][n]
                pairs = [
                    (a, old["attributes"]),
                    ({"i": pr["indices"]}, {"i": old["indices"]}),
                ]
                pairs += list(
                    zip(pr.get("targets", []), old.get("targets", []), strict=True)
                )
                for cur, prev in pairs:
                    for k in prev:
                        assert np.array_equal(
                            array(d, buf, cur[k]), array(src, raw, prev[k])
                        )
    for key in [
        "aa",
        "ih",
        "ou",
        "ee",
        "oh",
        "happy",
        "angry",
        "sad",
        "surprised",
        "relaxed",
        "blink",
    ]:
        active = []
        for bind in vrm["expressions"]["preset"][key]["morphTargetBinds"]:
            mesh = d["meshes"][d["nodes"][bind["node"]]["mesh"]]
            for pr in mesh["primitives"]:
                target = pr["targets"][bind["index"]]
                active.append(
                    abs(array(d, buf, target["POSITION"])).max() * bind["weight"]
                )
        assert max(active) > 0.0001, (name, key)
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
