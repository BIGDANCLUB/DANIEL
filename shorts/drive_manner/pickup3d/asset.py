"""Common DM-008 GLB tools. All generators write only to pickup3d/."""
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
TMP = HERE / ".tmp"
for directory in [TMP, OUT]:
    directory.mkdir(exist_ok=True)
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "oneway3d"))
import geometry  # loads the project's metre-based town3d builder and texture cache
from mesh import export, S
import numpy as np


def unpack(path):
    data = path.read_bytes()
    end = 20 + int.from_bytes(data[12:16], "little")
    return json.loads(data[20:end]), bytearray(data[end + 8:])


def pack(name, doc, data):
    doc["asset"]["generator"] = "DM-008 / pickup3d + town3d"
    for key in ("textures", "images"):
        if not doc.get(key):
            doc.pop(key, None)
    doc["buffers"][0]["byteLength"] = len(data)
    j = json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode()
    j += b" " * (-len(j) % 4)
    assert not len(data) % 4
    (OUT / (name + ".glb")).write_bytes(
        struct.pack("<4sIIII", b"glTF", 2, 28 + len(j) + len(data), len(j), 0x4E4F534A)
        + j + struct.pack("<II", len(data), 0x004E4942) + data)


def append(doc, data, points, indices=False, bounds=False):
    a = np.asarray(points, dtype="<u2" if indices else "<f")
    v = dict(buffer=0, byteOffset=len(data), byteLength=a.nbytes)
    data.extend(a.tobytes())
    data.extend(b"\x00" * (-len(data) % 4))
    d = dict(bufferView=len(doc["bufferViews"]), count=len(a), componentType=5123 if indices else 5126,
             type="SCALAR" if a.ndim == 1 else "VEC" + str(a.shape[1]))
    if bounds:
        d.update(min=a.reshape(len(a), -1).min(0).tolist(), max=a.reshape(len(a), -1).max(0).tolist())
    doc["bufferViews"].append(v)
    doc["accessors"].append(d)
    return len(doc["accessors"]) - 1


def save(name, samples, layout, configure=None):
    work = TMP / (name + ".glb")
    export(work, samples)
    doc, data = unpack(work)
    work.unlink()
    doc["nodes"][0]["extras"] = layout
    if configure:
        configure(doc, data)
    pack(name, doc, data)
    S.reset()
