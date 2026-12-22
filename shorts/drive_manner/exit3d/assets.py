"""Reuse the mesh writer without touching any of the earlier episode outputs."""

import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "highway3d"))
from common import S, export

TMP = HERE / ".tmp"
OUT = HERE / "out"
for directory in (TMP, OUT):
    directory.mkdir(exist_ok=True)


def save(name, extras, samples=0, repeats=None):
    temp = TMP / (name + ".glb")
    export(temp, samples)
    data = temp.read_bytes()
    temp.unlink()
    end = 20 + int.from_bytes(data[12:16], "little")
    doc = json.loads(data[20:end])
    doc["asset"]["generator"] = "DM-007 | exit3d / highway3d / town3d"
    for key in ("textures", "images"):
        if not doc[key]:
            del doc[key]
    nodes = doc["nodes"]
    world = nodes[0]
    world["extras"] = extras
    # Standard glTF mesh references keep long runs of roadway cheap to store.
    for key, offsets in (repeats or {}).items():
        part = next(o for o in nodes if o["name"] == key)
        assert "mesh" in part and "children" not in part
        for dx, dz in offsets:
            x, y, z = part.get("translation", [0, 0, 0])
            world["children"].append(len(nodes))
            nodes.append(
                dict(part, name=f"{key}_{len(nodes)}", translation=[x + dx, y, z + dz])
            )
    raw = json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode()
    raw += b" " * (-len(raw) % 4)
    head = struct.pack(
        "<4sIIII", b"glTF", 2, 20 + len(raw) + len(data) - end, len(raw), 0x4E4F534A
    )
    (OUT / (name + ".glb")).write_bytes(head + raw + data[end:])
    S.reset()
