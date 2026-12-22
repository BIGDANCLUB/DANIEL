"""Read the glTF UVs and embedded RGB samples on the two neck boundaries."""
import json
import struct
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image


class Skin:
    def __init__(self, path):
        buf = Path(path).read_bytes()
        n = struct.unpack_from("<I", buf, 12)[0]
        meta = json.loads(buf[20:20 + n])

        def view(index):
            block = meta["bufferViews"][index]
            begin = 28 + n + block.get("byteOffset", 0)
            return buf[begin:begin + block["byteLength"]]

        def fields(attr, fmt):
            a = meta["accessors"][attr]
            assert "sparse" not in a
            start = a.get("byteOffset", 0)
            length = struct.calcsize(fmt) * a["count"]
            return list(struct.iter_unpack(fmt, view(a["bufferView"])[start:start + length]))

        name = "Minase | complexion"
        data = next(x for x in meta["images"] if x["name"] == name)
        self.image = Image.open(BytesIO(view(data["bufferView"])))
        assert self.image.mode == "RGB"
        self.uv, self.coords, self.color = {}, {}, {}
        for mesh in meta["meshes"]:
            for part in mesh["primitives"]:
                if meta["materials"][part["material"]]["name"] != name:
                    continue
                a = part["attributes"]
                tag = mesh["name"][:2]
                self.uv[tag] = fields(a["TEXCOORD_0"], "<ff")
                self.coords[tag] = fields(a["POSITION"], "<fff")
                # Without COLOR_0, the texture is sampled directly.
                if "COLOR_0" in a:
                    color = meta["accessors"][a["COLOR_0"]]
                    assert color["componentType"] == 5123 and color["normalized"]
                    self.color[tag] = fields(a["COLOR_0"], "<HHHH")

    def sample(self, tag, index):
        u, v = self.uv[tag][index]
        return self.image.getpixel((int(u * self.image.width), int(v * self.image.height)))


def check(source, tested, assembled):
    a, face, body = [Skin(p) for p in (source, tested, assembled)]
    assert a.image.size == face.image.size == (1024, 1024)
    assert body.image.width == face.image.width
    highest = max(v * 1024 for points in a.uv.values() for _, v in points)
    assert highest < 958
    length = 976 * 1024 * 3
    assert a.image.tobytes()[:length] == face.image.tobytes()[:length]
    assert body.image.tobytes()[:1024 * 1024 * 3] == face.image.tobytes()
    error = 0
    for tag in ("01", "02", "22", "23"):
        assert face.coords[tag] == body.coords[tag]
        for (u0, v0), (u, v) in zip(face.uv[tag], body.uv[tag], strict=True):
            error = max(error, abs(u0 - u) * 1024, abs(1024 * v0 - body.image.height * v))
    assert error < .001
    expected = (244, 217, 203)
    lookup = {p: i for i, p in enumerate(body.coords["08"])}
    for i in range(-64, 0):
        j = lookup[body.coords["02"][i]]
        assert body.color["02"][i] == (65535,) * 4
        if "08" in body.color:
            assert body.color["08"][j] == (65535,) * 4
        assert face.sample("02", i) == body.sample("02", i) == body.sample("08", j) == expected
    return dict(matchedPairs=64, bodyUsesVertexColors="08" in body.color, sRGB="#F4D9CB", sourceRowsIdentical=976,
                highestUsedRowA=highest, faceAtlasCopied=True, maxTexelDrift=error)


if __name__ == "__main__":
    print(json.dumps(check("../../out/minase_v5_A_approved.vrm", *sys.argv[1:])))
