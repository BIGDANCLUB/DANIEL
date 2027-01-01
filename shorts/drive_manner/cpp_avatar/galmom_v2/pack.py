"""Replace selected tightly packed views in each original VRM, retaining its own rig and performance."""

import json
import struct
from pathlib import Path
import numpy as np

models = [
    (Path("../galmom/out/galmom_v1.vrm"), Path("out/galmom_v2.vrm")),
    (
        Path("../kimono_kirara/out/kirara_kimono_v1.vrm"),
        Path("out/kirara_kimono_v2.vrm"),
    ),
]


def views(doc, data):
    return [
        data[v["byteOffset"] : v["byteOffset"] + v["byteLength"]]
        for v in doc["bufferViews"]
    ]


def load(path):
    raw = path.read_bytes()
    (size,) = struct.unpack_from("<I", raw, 12)
    doc = json.loads(raw[20 : 20 + size])
    return doc, views(doc, raw[28 + size :])


def save(path, d, blocks):
    data = bytearray()
    for view, block in zip(d["bufferViews"], blocks, strict=True):
        view.update(byteOffset=len(data), byteLength=len(block))
        data += block
        data += bytes(-len(data) % 4)
    d["buffers"][0]["byteLength"] = len(data)
    info = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
    info += b" " * (-len(info) % 4)
    with path.open("wb") as f:
        f.write(
            struct.pack(
                "<4sIII4s", b"glTF", 2, len(data) + len(info) + 28, len(info), b"JSON"
            )
        )
        f.write(info)
        f.write(struct.pack("<I4s", len(data), b"BIN\0"))
        f.write(data)


def build(src, dest, kimono):
    doc, blocks = load(src)
    geom = json.loads(Path(".tmp/geometry.json").read_text())
    fresh = views(geom, Path(".tmp/geometry.bin").read_bytes())
    parts = {m["name"]: m for m in geom["meshes"]}
    for mesh in doc["meshes"]:
        if mesh["name"] not in parts:
            continue
        part = int(mesh["name"][:2])
        for old, new in zip(
            mesh["primitives"], parts[mesh["name"]]["primitives"], strict=True
        ):
            mat = doc["materials"][old["material"]]
            style = geom["materials"][new["material"]]
            assert mat["name"] == style["name"]
            # Preserve the kimono neckline, all morph bases and deltas.
            for key, idx in dict(old["attributes"], indices=old["indices"]).items():
                if key not in ("COLOR_0", "NORMAL", "TEXCOORD_0") and part not in (
                    4,
                    5,
                    6,
                    11,
                    14,
                    15,
                ):
                    continue
                source = geom["accessors"][
                    dict(new["attributes"], indices=new["indices"])[key]
                ]
                target = doc["accessors"][idx]
                view = target["bufferView"]
                block = fresh[source["bufferView"]]
                if part not in (4, 5, 6, 11, 14, 15):
                    assert source["count"] == target["count"]
                target.update(source, bufferView=view)
                if kimono and part == 5 and key == "POSITION":
                    # Same high knot fitting as kimono_kirara/build.py.
                    p = np.frombuffer(block, "<f4").reshape(-1, 3).copy()
                    f = np.clip((p[:, 1] - 1.474) / (1.595 - 1.474), 0, 1)
                    f = f * f * (3 - 2 * f)
                    p[:, 0] *= 1 + 0.24 * f
                    p[:, 1] += 0.074 * f
                    p[:, 2] = p[:, 2] * (1 + 0.20 * f) - 0.017 * f
                    block = p.tobytes()
                    target.update(min=p.min(0).tolist(), max=p.max(0).tolist())
                blocks[view] = block
            if style["texture"] >= 0:
                tex = mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]
                image = doc["images"][doc["textures"][tex]["source"]]
                blocks[image["bufferView"]] = fresh[
                    geom["images"][style["texture"]]["bufferView"]
                ]
    doc["asset"]["generator"] = "Kirara v2 / C++17"
    meta = doc["extensions"]["VRMC_vrm"]["meta"]
    meta["version"] = "2.0"
    thumb = Path("kimono_thumb.png" if kimono else "thumb.png")
    if thumb.exists():
        blocks[doc["images"][meta["thumbnailImage"]]["bufferView"]] = thumb.read_bytes()
    save(dest, doc, blocks)
    print(dest, dest.stat().st_size)


if __name__ == "__main__":
    for i, (src, dest) in enumerate(models):
        build(src, dest, bool(i))
