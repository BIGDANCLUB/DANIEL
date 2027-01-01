import json
import struct
from pathlib import Path

import numpy as np

names = [
    "police",
    "mob1",
    "mob2",
    "staff",
    "priest",
    "mob3",
    "husband",
    "kowamote",
    "tokuda",
]


def path(name, new=False):
    folder = (
        "mobs" if name.startswith("mob") else "shrine" if name == "priest" else name
    )
    version = (2 if name in ("police", "staff") else 1) + new
    return (
        (Path(".") if new else Path("..") / folder) / "out" / f"{name}_v{version}.vrm"
    )


class Model:
    def __init__(self, name, new=False):
        self.name = name
        self.updates = {}
        data = path(name, new).read_bytes()
        end = 20 + struct.unpack_from("<I", data, 12)[0]
        self.g = json.loads(data[20:end])
        self.bin = bytearray(data[end + 8 :])

    def array(self, i):
        a = self.g["accessors"][i]
        v = self.g["bufferViews"][a["bufferView"]]
        dt = {5126: "f", 5121: "B", 5123: "H", 5125: "I"}[a["componentType"]]
        cols = {"VEC2": 2, "VEC3": 3, "VEC4": 4, "SCALAR": 1, "MAT4": 16}[a["type"]]
        return np.ndarray(
            (a["count"], cols),
            dt,
            self.bin,
            v.get("byteOffset", 0) + a.get("byteOffset", 0),
            strides=(
                v.get("byteStride", cols * struct.calcsize(dt)),
                struct.calcsize(dt),
            ),
        )

    def parts(self):
        for m in self.g["meshes"]:
            for p in m["primitives"]:
                yield m["name"], p["material"], p

    def view(self, idx, raw):
        if idx is None:
            idx = len(self.g["bufferViews"])
            self.g["bufferViews"].append({"buffer": 0})
        self.updates[idx] = raw
        return idx

    def put(self, idx, a):
        if idx is None:
            idx = len(self.g["accessors"])
            self.g["accessors"].append({"componentType": 5126, "type": "VEC2"})
        ad = self.g["accessors"][idx]
        ad["count"] = len(a)
        if "min" in ad:
            ad.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        ad["bufferView"] = self.view(ad.get("bufferView"), a.tobytes())
        return idx

    def texture(self, i, pixels):
        from io import BytesIO

        from PIL import Image

        b = BytesIO()
        Image.fromarray(np.clip(pixels + 0.5, 0, 255).astype("uint8")).save(
            b, "PNG", compress_level=3
        )
        t = self.g["materials"][i]["pbrMetallicRoughness"]
        if "baseColorTexture" not in t:
            t["baseColorTexture"] = {"index": len(self.g["textures"])}
            self.g["textures"].append({"sampler": 0, "source": len(self.g["images"])})
            self.g["images"].append(
                {
                    "name": self.g["materials"][i]["name"] + " weave",
                    "mimeType": "image/png",
                }
            )
        img = self.g["images"][
            self.g["textures"][t["baseColorTexture"]["index"]]["source"]
        ]
        img["bufferView"] = self.view(img.get("bufferView"), b.getvalue())

    def write(self):
        buf = bytearray()
        for i, v in enumerate(self.g["bufferViews"]):
            start = v.get("byteOffset", 0)
            raw = (
                self.updates[i]
                if i in self.updates
                else self.bin[start : start + v["byteLength"]]
            )
            v.update(byteOffset=len(buf), byteLength=len(raw))
            buf.extend(raw)
            buf.extend(bytes(-len(buf) % 4))
        self.g["buffers"][0]["byteLength"] = len(buf)
        meta = json.dumps(self.g, separators=(",", ":")).encode()
        meta += b" " * (-len(meta) % 4)
        total = 28 + len(meta) + len(buf)
        assert total <= 25_000_000
        f = path(self.name, True)
        with f.with_suffix(".tmp").open("wb") as out:
            out.write(struct.pack("<4sIII4s", b"glTF", 2, total, len(meta), b"JSON"))
            out.write(meta)
            out.write(struct.pack("<I4s", len(buf), b"BIN\0"))
            out.write(buf)
        f.with_suffix(".tmp").replace(f)
        print(f, total)


def rgb(hexcolor):
    return np.array([hexcolor >> 16, (hexcolor >> 8) & 255, hexcolor & 255], np.float32)


def mix(a, b, t):
    return a + (b - a) * np.asarray(t)[..., None]


def G(x, w=1):
    return np.exp(-((x / w) ** 2))


def S(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def chart(w, h):
    return (np.arange(w, dtype="f")[None, :] + 0.5) / w, (
        np.arange(h, dtype="f")[:, None] + 0.5
    ) / h


def unit(a):
    return a / np.maximum(1e-9, np.linalg.norm(a, axis=-1, keepdims=True))


class Part:
    def __init__(self, m, k, i, p):
        self.model = m
        self.actor = m.name
        self.mesh = k
        self.id = int(k[:2]) if k[:2].isdigit() else -1
        self.i = i
        self.mat = m.g["materials"][i]["name"].split(" | ")[-1]
        self.p = p
        self.a = {k: m.array(v) for k, v in p["attributes"].items()}
        self.faces = m.array(p["indices"])
        self.pos = self.a["POSITION"]
        self.norm = self.a["NORMAL"]
        self.c = 255 * (self.a["COLOR_0"][:, :3].astype("f") / 65535) ** (1 / 2.2)
        self.add = []

    def grids(self):
        # In the source grid() appends independent panels, in row order.
        tri = self.faces.reshape(-1, 3).astype(int)
        low = tri.min(1)
        high = np.maximum.accumulate(tri.max(1))
        starts = np.r_[0, np.where(low[1:] > high[:-1])[0] + 1]
        for s, e in zip(starts, np.r_[starts[1:], len(tri)]):
            a, b = low[s], high[e - 1] + 1
            for w in (max(tri[s]) - a, max(tri[s]) - a - 1):
                if (
                    w >= 2
                    and (b - a) % w == 0
                    and (w - 1) * ((b - a) // w - 1) * 2 == e - s
                ):
                    yield np.arange(a, b).reshape(-1, w)
                    break

    def finish(self):
        self.a["COLOR_0"][:, :3] = np.rint(np.clip(self.c / 255, 0, 1) ** 2.2 * 65535)
        attrs = self.p["attributes"]
        if self.add:
            assert "targets" not in self.p
            ix = [self.faces]
            start = len(self.pos)
            for a, t in self.add:
                ix.append((t + start).reshape(-1, 1))
                start += len(a["POSITION"])
            faces = np.concatenate(ix)
            assert faces.max() <= np.iinfo(self.faces.dtype).max
            self.model.put(self.p["indices"], faces.astype(self.faces.dtype))
            for key, orig in self.a.items():
                self.a[key] = np.concatenate(
                    [orig] + [a[key] for a, t in self.add]
                ).astype(orig.dtype)
        for key, a in self.a.items():
            if self.add or key not in attrs:
                attrs[key] = self.model.put(attrs.get(key), a)
