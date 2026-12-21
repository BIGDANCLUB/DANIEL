"""Strip cafe takes, the serving-plate mount and apron springs. Keep v2's face settings."""

import json
import struct
from pathlib import Path


def read(name):
    buf = Path(name).read_bytes()
    n = int.from_bytes(buf[12:16], "little") + 20
    return json.loads(buf[20:n]), buf[n:]


def build():
    doc, buf = read(".tmp/base.vrm")
    original, _ = read("../staff/out/staff_v2.vrm")
    doc["asset"]["generator"] = "DM-006 / husband v1, staff v2 skeleton"
    doc["scenes"][0]["name"] = "Husband"
    doc["extensionsUsed"] = ["KHR_materials_unlit", "VRMC_vrm", "VRMC_materials_mtoon"]
    del doc["extensions"]["VRMC_springBone"]
    avatar = doc["extensions"]["VRMC_vrm"]
    avatar["meta"]["name"] = "キララの夫"
    doc["images"][avatar["meta"]["thumbnailImage"]]["name"] = "Husband"
    src = {x["name"]: x for x in original["materials"]}
    for i, m in enumerate(doc["materials"]):
        name = m["name"]
        if name in ("Haakari | complexion", "Haakari | jaw outline"):
            doc["materials"][i] = src[name]
        doc["materials"][i]["name"] = name.replace("Haakari | ", "Husband | ")

    # These two extra joints were the last entries of the staff skin. All the
    # retained skin indices and the humanoid rest pose stay identical.
    skin = doc["skins"][0]
    skin["name"] = "Husband"
    nodes = doc["nodes"]
    assert [nodes[i]["name"] for i in skin["joints"][-2:]] == ["RightTie", "LeftTie"]
    remove = {"LeftTie", "RightTie", "RightRibbonTip", "LeftRibbonTip", "ServingPlate"}
    keep = [i for i, n in enumerate(nodes) if n["name"] not in remove]
    remap = {i: j for j, i in enumerate(keep)}

    def indices(seq):
        return [remap[i] for i in seq if i in remap]

    skin["joints"] = indices(skin["joints"])
    doc["accessors"][skin["inverseBindMatrices"]]["count"] = len(skin["joints"])
    doc["nodes"] = [nodes[i] for i in keep]
    doc["scenes"][0]["nodes"] = indices(doc["scenes"][0]["nodes"])
    for node in doc["nodes"]:
        if "children" in node:
            node["children"] = indices(node["children"])
    for annotation in avatar["firstPerson"]["meshAnnotations"]:
        annotation["node"] = remap[annotation["node"]]
    for group in avatar["expressions"].values():
        for channel in group.values():
            for target in channel["morphTargetBinds"]:
                target["node"] = remap[target["node"]]

    # Absolute rotation in local joint frames. T-pose in the file as required by VRM 1.0.
    rotations = {
        "spine": [0.064, 0, 0],
        "chest": [0.062, 0, 0],
        "upperChest": [0.041, 0, 0],
        "neck": [0.057, 0.119, 0],
        "head": [0.124, 0.298, -0.046],
    }
    for side, s in [("right", -1), ("left", 1)]:
        rotations.update(
            {
                side + "Shoulder": [0, -0.102 * s, 0.057 * s],
                side + "UpperArm": [0, -0.42 * s, -1.451 * s],
                side + "LowerArm": [0, -1.15 * s, -0.62 * s],
                side + "Hand": [1.68 * s, -0.15 * s, -0.083 * s],
                side + "UpperLeg": [-1.776, 0.024 * s, 0.034 * s],
                side + "LowerLeg": [1.563, 0, 0],
                side + "Foot": [0.181, 0, 0],
            }
        )
        for finger in ["Index", "Middle", "Ring", "Little"]:
            for phalanx, r in [("Proximal", 0.46), ("Intermediate", 0.735), ("Distal", 0.33)]:
                rotations[side + finger + phalanx] = [0, 0, -s * r]
    doc["extras"] = {
        "husbandPose": {
            "rotationOrder": "ZXY",
            "radians": rotations,
            "expressions": {"troubled": 0.11, "sad": 0.86, "lookDown": 0.58, "lookLeft": 0.42},
        }
    }
    js = json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode()
    js += b" " * (-len(js) % 4)
    out = Path("out/husband_v1.vrm")
    out.write_bytes(
        struct.pack("<4sIIII", b"glTF", 2, 20 + len(js) + len(buf), len(js), 0x4E4F534A) + js + buf
    )
    print(out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    build()
