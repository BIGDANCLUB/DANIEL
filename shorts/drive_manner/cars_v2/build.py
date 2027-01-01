"""Non-destructive upgrade of the production van, retaining its indexed rig and AO."""

import io
import json
import random
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
SOURCE = HERE.parent / "cars3d/out/van.glb"


def read(path):
    with path.open("rb") as f:
        f.seek(12)
        size, kind = struct.unpack("<II", f.read(8))
        assert kind == 0x4E4F534A
        doc = json.loads(f.read(size))
        f.read(8)
        return doc, bytearray(f.read())


class Car:
    def __init__(self):
        self.doc, self.data = read(SOURCE)
        self.materials = {m["name"]: m for m in self.doc["materials"]}

    def view(self, data, **kw):
        # Keep binary payloads four-byte aligned.
        views = self.doc["bufferViews"]
        self.data.extend(bytes(-len(self.data) % 4))
        views.append(
            dict(buffer=0, byteOffset=len(self.data), byteLength=len(data), **kw)
        )
        self.data.extend(data)
        return len(views) - 1

    def texture(self, name, im):
        buf = io.BytesIO()
        im.save(buf, format="PNG")
        images, textures = self.doc["images"], self.doc["textures"]
        images.append(
            {
                "name": name,
                "bufferView": self.view(buf.getvalue()),
                "mimeType": "image/png",
            }
        )
        textures.append({"source": len(images) - 1})
        return len(textures) - 1

    def uv(self, prim, coords):
        attrs = prim["attributes"]
        channel = sum(a.startswith("TEXCOORD") for a in attrs)
        attrs[f"TEXCOORD_{channel}"] = len(self.doc["accessors"])
        view = self.view(np.asarray(coords, "<f4").tobytes(), target=34962)
        self.doc["accessors"].append(
            {
                "bufferView": view,
                "componentType": 5126,
                "count": len(coords),
                "type": "VEC2",
            }
        )
        return channel

    def array(self, index):
        a = self.doc["accessors"][index]
        b = self.doc["bufferViews"][a["bufferView"]]
        t = {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]]
        size = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        return np.ndarray(
            (a["count"], size), t, self.data, b["byteOffset"] + a.get("byteOffset", 0)
        )

    def parts(self):
        seen = set()
        for node in self.doc["nodes"]:
            if "mesh" not in node or node["mesh"] in seen:
                continue
            seen.add(node["mesh"])
            for prim in self.doc["meshes"][node["mesh"]]["primitives"]:
                yield node, self.doc["materials"][prim["material"]]["name"], prim

    def save(self):
        self.doc["buffers"][0]["byteLength"] = len(self.data)
        j = json.dumps(self.doc, separators=(",", ":")).encode()
        j += b" " * (-len(j) % 4)
        self.data.extend(bytes(-len(self.data) % 4))
        size = 28 + len(j) + len(self.data)
        assert size <= 35000000
        with (OUT / "van_v2.glb").open("wb") as f:
            f.write(struct.pack("<4sIII4s", b"glTF", 2, size, len(j), b"JSON"))
            f.write(j)
            f.write(struct.pack("<I4s", len(self.data), b"BIN\0"))
            f.write(self.data)
        print("van_v2.glb", size)


def plate():
    im = Image.new("RGB", (1024, 512), "#fffffb")
    d = ImageDraw.Draw(im)
    ink = "#063e30"
    d.rounded_rectangle((22, 22, 1002, 490), 38, outline="#a3ada8", width=5)
    for text, x, y, size in [("あ", 512, 105, 134), ("12-34", 512, 304, 288)]:
        font = ImageFont.truetype(
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", size
        )
        a, b, c, e = font.getbbox(text)
        d.text((x - (a + c) / 2, y - (b + e) / 2), text, ink, font=font)
    return im


def avenue():
    # 360 degree environment in equirectangular projection. Leave open streets
    # between blocks, with white parapets, glazed floors and irregular crowns.
    w, h = 2048, 1024
    rng = random.Random(114)
    y, x = np.mgrid[:h, :w].astype("f")
    sky = np.array([54, 88, 133]) + np.clip(y[:, :, None] / 500, 0, 1) ** 2 * [
        101,
        96,
        77,
    ]
    # Long, graduated cloud tops with a clear strip of cooler sky below them.
    waves = np.cos(x * np.pi / 256)
    sky += np.exp(-(((y - 325 - 23 * waves) / 23) ** 2))[:, :, None] * [63, 55, 46]
    road = np.array([35, 36, 40]) + np.exp(-(((y[:, :, None] - 530) / 93) ** 2)) * [
        43,
        45,
        49,
    ]
    road += 64 * np.exp(
        -(((y[:, :, None] - 593 - 23 * np.cos(x[:, :, None] * np.pi / 256)) / 6) ** 2)
    )
    im = Image.fromarray(np.where((y < 520)[:, :, None], sky, road).astype("uint8"))
    d = ImageDraw.Draw(im)
    for i in range(8):
        x0 = i * 256 + 12
        for j in range(rng.randrange(2, 5)):
            width = rng.randrange(26, 58)
            roof = rng.randrange(348, 463)
            d.rectangle(
                (x0, roof, x0 + width, 521),
                rng.choice(["#cccdc6", "#808895", "#b6b9bf", "#434d5e"]),
            )
            d.rectangle((x0, roof, x0 + width, roof + 4), "#ffffff")
            for yy in range(roof + 9, 506, 24):
                d.rectangle((x0 + 3, yy, x0 + width - 3, yy + 14), "#4a5a6b")
                for xx in range(x0 + 7, x0 + width - 3, 13):
                    d.line((xx, yy, xx, yy + 14), "#a4b4c2", 2)
            x0 += width + 1
    d.rectangle((0, 509, w, 530), "#242632")
    for i in range(47):
        cx = rng.randrange(27, w - 27)
        cy = rng.randrange(447, 494)
        d.rectangle((cx - 2, cy, cx + 2, 524), "#393b33")
        for _ in range(40):
            a, b = cx + rng.randrange(-17, 17), cy + rng.randrange(-20, 19)
            d.ellipse(
                (a - 10, b - 12, a + 10, b + 12),
                rng.choice(["#1b3027", "#314234", "#55673f", "#24312d"]),
            )
    d.rectangle((0, 525, w, 530), "#989995")
    for x0 in range(0, w, 88):
        d.rectangle((x0, 552, x0 + 52, 555), "#75767a")
    im.filter(ImageFilter.GaussianBlur(1.25)).save(OUT / "avenue.jpg", quality=92)


def build():
    OUT.mkdir(exist_ok=True)
    avenue()
    car = Car()
    number = car.texture("Kana 12-34", plate())
    for name, color, metal, rough, alpha in [
        ("Body", "0d1119", 0.61, 0.205, 1),
        ("Roof", "0d1119", 0.61, 0.205, 1),
        ("Glass", "163139", 0.26, 0.092, 0.54),
        ("Privacy", "10222b", 0.33, 0.11, 0.92),
        ("Windshield", "10232f", 0.19, 0.08, 0.61),
        ("Lens", "aecfe7", 0.17, 0.085, 0.16),
        ("Plate", "fcfcf9", 0.05, 0.43, 1),
        ("Black nickel", "515e6b", 0.91, 0.185, 1),
        ("Rotor", "ada69b", 0.68, 0.34, 1),
        ("Machine", "d5dbe0", 0.88, 0.21, 1),
    ]:
        pbr = car.materials[name]["pbrMetallicRoughness"]
        rgb = [
            (v / 255 / 12.92 if v < 11 else ((v / 255 + 0.055) / 1.055) ** 2.4)
            for v in bytes.fromhex(color)
        ]
        pbr.update(
            baseColorFactor=rgb + [alpha], metallicFactor=metal, roughnessFactor=rough
        )
    for node, name, prim in car.parts():
        if name == "Plate":
            x, y, z = car.array(prim["attributes"]["POSITION"]).copy().T
            uv = np.c_[
                0.5 + np.sign(z) * x / 0.332,
                0.5 - ((y - (y.min() + y.max()) / 2) / 0.166),
            ]
            channel = car.uv(prim, uv)
            car.materials[name]["pbrMetallicRoughness"]["baseColorTexture"] = {
                "index": number,
                "texCoord": channel,
            }
    from form import refinish

    refinish(car)
    from details import finish_details, optics

    finish_details(car)
    optics(car)
    for _, _, prim in car.parts():
        idx = prim["attributes"]["POSITION"]
        xyz = car.array(idx)
        car.doc["accessors"][idx].update(
            min=xyz.min(0).tolist(), max=xyz.max(0).tolist()
        )
    car.save()


if __name__ == "__main__":
    build()
