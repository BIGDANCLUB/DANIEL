"""Build only the five new files, starting with the corresponding unmodified GLB."""

import json
import struct
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from build import HERE, OUT, Car, read
from panels import Wagon, Sedan, Kei, refit
from optics import inserts, shields

MODELS = {
    "wagon": ("wagon3d/out/galmom_wagon", "い", "56-78"),
    "wagon_empty": ("pickup3d/out/wagon_empty", "い", "56-78"),
    "sedan": ("merge3d/out/luxury_sedan", "う", "24-68"),
    "kei_mint": ("cars3d/out/kei_mint", "え", "31-45"),
    "kei_yellow": ("cars3d/out/kei_yellow", "お", "70-12"),
}


class FleetCar(Car):
    def __init__(self, path):
        self.doc, self.data = read(path)
        self.materials = {m["name"]: m for m in self.doc["materials"]}

    def write_array(self, index, values):
        a = self.doc["accessors"][index]
        v = self.doc["bufferViews"][a["bufferView"]]
        data = values.astype(self.array(index).dtype).tobytes()
        self.data.extend(bytes(-len(self.data) % 4))
        v.update(byteOffset=len(self.data), byteLength=len(data))
        self.data.extend(data)
        a["count"] = len(values)

    def attach(self, groups):
        for node, m, pr in self.parts():
            key = node["name"], m
            if key not in groups:
                continue
            p, n, f, _ = groups.pop(key)
            a = pr["attributes"]
            p = p - node.get("translation", [0, 0, 0])
            old = len(self.array(a["POSITION"]))
            assert old + len(p) < 65536 and len(a) == 3, key
            for i, extra in [
                (a["POSITION"], p),
                (a["NORMAL"], n),
                (a["TEXCOORD_0"], np.tile([0.85, 0.5], (len(p), 1))),
                (pr["indices"], (f + old).reshape(-1, 1)),
            ]:
                self.write_array(i, np.vstack((self.array(i), extra)))
        assert not groups, groups.keys()

    def export(self, name):
        for node, m, pr in self.parts():
            i = pr["attributes"]["POSITION"]
            a = self.array(i)
            self.doc["accessors"][i].update(min=a.min(0).tolist(), max=a.max(0).tolist())
        # Compact all modified views. No duplicate old buffers in the output.
        data = bytearray()
        for v in self.doc["bufferViews"]:
            j = v.get("byteOffset", 0)
            v["byteOffset"] = len(data)
            data.extend(self.data[j : j + v["byteLength"]])
            data.extend(bytes(-len(data) % 4))
        self.doc["buffers"][0]["byteLength"] = len(data)
        meta = json.dumps(self.doc, separators=(",", ":")).encode()
        meta += b" " * (-len(meta) % 4)
        total = 28 + len(meta) + len(data)
        path = OUT / (name + "_v2.glb")
        with path.open("wb") as f:
            f.write(struct.pack("<4sIII4s", b"glTF", 2, total, len(meta), b"JSON"))
            f.write(meta)
            f.write(struct.pack("<I4s", len(data), b"BIN\0"))
            f.write(data)
        print(path.name, total, flush=True)


def number(kana, digits, yellow):
    im = Image.new("RGB", (1024, 512), "#ffc51a" if yellow else "#fffffb")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((22, 22, 1002, 490), 38, outline="#b68910" if yellow else "#a3ada8", width=5)
    for line, y, size in [(kana, 106, 134), (digits, 305, 289)]:
        font = ImageFont.truetype(
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", size, index=0
        )
        l, t, r, b = font.getbbox(line)
        d.text(
            (512 - (l + r) / 2, y - (t + b) / 2), line, "#101113" if yellow else "#063e30", font=font
        )
    return im


def sidewall(label):
    mask = Image.new("L", (2048, 2048))
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64)
    for center, line in [
        (0, label),
        (np.pi, "RADIAL   TUBELESS"),
        (np.pi / 2, "M + S"),
        (-np.pi / 2, "OUTSIDE"),
    ]:
        for i, ch in enumerate(line):
            a = center + (i - (len(line) - 1) / 2) * 0.064
            tile = Image.new("L", (96, 96))
            ImageDraw.Draw(tile).text((48, 46), ch, 255, font, anchor="mm")
            tile = tile.rotate(-np.rad2deg(a), resample=Image.Resampling.BICUBIC)
            mask.paste(tile, (round(976 + 867 * np.sin(a)), round(976 - 867 * np.cos(a))), tile)
    relief = np.array(mask.filter(ImageFilter.GaussianBlur(1.8)), dtype="f") / 255
    edge = np.roll(relief, 4, 0) - np.roll(relief, -4, 0)
    return Image.fromarray(np.clip(144 + 60 * relief - 95 * edge, 60, 255).astype("uint8")).convert(
        "RGB"
    )


def materials(car, c, kana, digits):
    small = isinstance(c, Kei)
    scale = c.R / 0.369 if isinstance(c, Wagon) else 1
    bead = 0.186 if small else 0.282
    label = "165 / 50  R 15" if small else "265 / 30  R 22" if c.v else "165 / 45  R 18"
    plate = car.texture("Kana " + digits, number(kana, digits, small))
    stamp = car.texture("Sidewall relief", sidewall(label))
    noise = np.random.default_rng(88).normal(size=(256, 256))
    grain = np.stack([np.full_like(noise, 255), 210 - 39 * noise, 225 + 29 * noise], 2)
    flake = car.texture("Flake", Image.fromarray(grain.clip(0, 255).astype("uint8")))
    # Matching radial machining on the rotor face; UVs follow the spinning hub.
    rr = np.arange(512)
    rings = 211 + 14 * np.sin(rr * 0.53) + 10 * np.sin(rr * 1.9) + 6 * np.cos(rr * 0.17)
    yy, xx = np.mgrid[-512:512, -512:512]
    rotor = car.texture(
        "Turned steel",
        Image.fromarray(rings[np.hypot(xx, yy).astype(int).clip(0, 511)].astype("uint8")).convert(
            "RGB"
        ),
    )
    # Short staggered siping across each land. The four through-grooves
    # remain geometry, with a darker floor directly below each cut.
    v, u = np.mgrid[:192, :2048]
    x = v / 192 * 1.5 - 0.75
    cut = np.min(abs(x[:, :, None] - np.array([-0.54, -0.18, 0.18, 0.54])), 2)
    groove = np.clip((0.0055 - cut * c.tire * 0.5) / 0.002, 0, 1)
    slit = abs((u / 32 + 0.95 * abs(x) + 0.17 * np.sign(x) + 0.5) % 1 - 0.5)
    shade = 240 - 132 * groove - 102 * np.clip((0.106 - slit) * 24, 0, 1)
    tread = car.texture(
        "Grooves", Image.fromarray(shade.clip(20, 255).astype("uint8")).convert("RGB")
    )
    for node, m, pr in car.parts():
        mat = car.materials[m]
        pbr = mat["pbrMetallicRoughness"]
        a = pr["attributes"]
        p = car.array(a["POSITION"]).copy()
        x, y, z = p.T

        def mapping(i, uv):
            return {"index": i, "texCoord": car.uv(pr, uv)}

        if m == "Plate":
            cy = np.empty_like(y)
            for front in [z > 0, z < 0]:
                if front.any():
                    cy[front] = (y[front].min() + y[front].max()) / 2
            pbr.update(
                baseColorFactor=[0.97, 0.97, 0.96, 1],
                metallicFactor=0.05,
                roughnessFactor=0.43,
                baseColorTexture=mapping(
                    plate, np.c_[0.5 + np.sign(z) * x / 0.332, 0.5 - (y - cy) / 0.166]
                ),
            )
        elif m in ("Body", "Roof", "Paint"):
            u, v, w = (p + node.get("translation", [0, 0, 0])).T
            pbr.update(
                metallicRoughnessTexture=mapping(
                    flake, np.c_[u + 0.77 * w, v + 0.48 * u - 0.51 * w] / 0.33
                ),
                metallicFactor=0.67 if c.v else 0.37 if small else 0.43,
                roughnessFactor=0.268,
            )
        elif m == "Lens":
            pbr.update(
                baseColorFactor=[0.424, 0.623, 0.805, 0.16],
                metallicFactor=0.17,
                roughnessFactor=0.085,
            )
            car.array(a["POSITION"])[:, 2] += 0.011 if small else 0.0
        elif m == "Projector":
            mat["emissiveFactor"] = [0.58, 0.78, 1]
        elif node["name"] == "Wheel_FL":
            if c.v and m in ("Machine", "Shadow chrome"):
                # The additional broad spokes on the saloon cross the fork
                # faces. Raise and narrow the central inlay over each return.
                rows = 17 if m == "Machine" else 16
                blade = p[-10 * rows * 9 :].reshape(10, rows, 9, 3)
                center = blade[:, :, 4:5, 1:]
                blade[:, :, :, 1:] = center + 0.78 * (blade[:, :, :, 1:] - center)
                blade[:, :, :, 0] += 0.006
                car.array(a["POSITION"])[:] = p
            if m == "Sidewall":
                diameter = 2 * (bead + 0.038) * scale * 1024 / 867
                pbr.update(
                    baseColorTexture=mapping(stamp, np.c_[0.5 - z / diameter, 0.5 - y / diameter]),
                    baseColorFactor=[0.099, 0.105, 0.116, 1],
                )
            elif m == "Rubber":
                radius = np.hypot(y, z) / scale
                x[(x > c.tire * 0.503) & (radius > bead + 0.031) & (radius < bead + 0.045)] -= 0.0028
                car.array(a["POSITION"])[:] = p
            elif m == "Rotor":
                d = bead * scale * 1.45
                pbr.update(
                    baseColorTexture=mapping(rotor, np.c_[0.5 - z / d, 0.5 - y / d]),
                    baseColorFactor=[0.52, 0.51, 0.48, 1],
                    metallicFactor=0.68,
                    roughnessFactor=0.34,
                )
            elif m == "Tread":
                uv = car.array(a["TEXCOORD_0"]).copy()
                uv[:, 1] = 0.5 + x / (c.tire * 0.75)
                pbr["baseColorTexture"] = mapping(tread, uv)


def build(name):
    src, kana, digits = MODELS[name]
    car = FleetCar(HERE.parent / (src + ".glb"))
    c = Wagon() if name.startswith("wagon") else Sedan() if name == "sedan" else Kei(name)
    refit(car, c)
    shields(car, c)
    car.attach(inserts(c))
    materials(car, c, kana, digits)
    car.export(name)


if __name__ == "__main__":
    for name in sys.argv[1:] or MODELS:
        build(name)
