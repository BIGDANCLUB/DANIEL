"""Build one VRM at a time. Retain the humanoid and discard the café props."""

import json
import struct
import subprocess
import sys
from pathlib import Path
from PIL import Image

from_data = Path(".tmp/base.vrm")


def parse(file):
    raw = Path(file).read_bytes()
    n = 20 + int.from_bytes(raw[12:16], "little")
    return json.loads(raw[20:n]), raw[n:]


def write(doc, buf, target):
    js = json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode()
    js += b" " * (-len(js) % 4)
    header = struct.pack("<4sIIII", b"glTF", 2, 20 + len(js) + len(buf), len(js), 0x4E4F534A)
    Path(target).write_bytes(header + js + buf)


def build(i):
    label = ["会社員", "ボブの女性", "軽トラの男性"][i - 1]
    stem = f"mob{i}"
    thumb = Path(f"out/{stem}.png")
    if thumb.exists():
        Path(".tmp/thumb.png").write_bytes(thumb.read_bytes())
    else:
        Image.new("RGB", (32, 32), "#e7e4dc").save(".tmp/thumb.png")
    subprocess.run([".tmp/build", str(i)], check=True)
    doc, buf = parse(from_data)
    from_data.unlink()
    base, _ = parse("../staff/out/staff_v2.vrm")
    doc["asset"]["generator"] = "DM-007 / " + stem + " v1"
    doc["scenes"][0]["name"] = stem
    doc["extensionsUsed"] = ["KHR_materials_unlit", "VRMC_vrm", "VRMC_materials_mtoon"]
    del doc["extensions"]["VRMC_springBone"]
    avatar = doc["extensions"]["VRMC_vrm"]
    avatar["meta"]["name"] = f"DM-007 モブ{i}・{label}"
    doc["images"][avatar["meta"]["thumbnailImage"]]["name"] = stem
    for image in doc["images"]:
        image["name"] = image["name"].replace("Haakari | ", "")
    originals = {m["name"]: m for m in base["materials"]}
    for j, m in enumerate(doc["materials"]):
        name = m["name"]
        if name in ("Haakari | complexion", "Haakari | jaw outline"):
            original = originals[name]
            tex = "baseColorTexture"
            if tex in m["pbrMetallicRoughness"]:
                view = m["pbrMetallicRoughness"][tex]
                original["pbrMetallicRoughness"][tex] = view
                original["emissiveTexture"] = view
                # The worker is weathered by sun. MToon emission bypasses vertex tint.
                tint = [[0.99, 0.977, 0.944], [1, 0.99, 0.967], [0.897, 0.711, 0.552]][i - 1]
                original["emissiveFactor"] = [
                    round(x * y, 6) for x, y in zip(original["emissiveFactor"], tint)
                ]
                original["extensions"]["VRMC_materials_mtoon"]["shadeMultiplyTexture"] = view
            doc["materials"][j] = original
        doc["materials"][j]["name"] = (
            stem + " | " + name.replace("Haakari | ", "").replace("Black silk", "Hair")
        )
    # Same remapping as husband v1. Remove the auxiliary joints and end markers.
    nodes = doc["nodes"]
    skin = doc["skins"][0]
    skin["name"] = stem
    assert [nodes[j]["name"] for j in skin["joints"][-2:]] == ["RightTie", "LeftTie"]
    omit = {"LeftTie", "RightTie", "RightRibbonTip", "LeftRibbonTip", "ServingPlate"}
    keep = [j for j, n in enumerate(nodes) if n["name"] not in omit]
    remap = {j: k for k, j in enumerate(keep)}

    def indices(seq):
        return [remap[j] for j in seq if j in remap]

    skin["joints"] = indices(skin["joints"])
    doc["accessors"][skin["inverseBindMatrices"]]["count"] = len(skin["joints"])
    doc["nodes"] = [nodes[j] for j in keep]
    doc["scenes"][0]["nodes"] = indices(doc["scenes"][0]["nodes"])
    for node in doc["nodes"]:
        if "children" in node:
            node["children"] = indices(node["children"])
    for annotation in avatar["firstPerson"]["meshAnnotations"]:
        annotation["node"] = remap[annotation["node"]]
    expr = avatar["expressions"]
    expr["custom"]["haa"] = expr["preset"].pop("haa")
    for group in expr.values():
        for channel in group.values():
            for target in channel["morphTargetBinds"]:
                target["node"] = remap[target["node"]]
    result = subprocess.run(
        ["node", "bake.mjs"],
        check=True,
        stdout=subprocess.PIPE,
        input=json.dumps({"id": i, "nodes": doc["nodes"][:52]}).encode(),
    )
    doc["extras"] = {"driver": json.loads(result.stdout)}
    write(doc, buf, f"out/{stem}_v1.vrm")


if __name__ == "__main__":
    for which in sys.argv[1:] or [1, 2, 3]:
        build(int(which))
