"""Small-scale detail in metres. All textures follow the local part through motion."""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def sidewall():
    # Moulded lettering, no manufacturer or model. In wheel-local space +X
    # faces the reader and -Z runs to the right on both sides.
    n = 2048
    mask = Image.new("L", (n, n))
    font = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64
    )
    for center, line in [
        (0, "245 / 40  R 22"),
        (np.pi, "RADIAL   TUBELESS"),
        (np.pi / 2, "M + S"),
        (-np.pi / 2, "103 V"),
    ]:
        for i, ch in enumerate(line):
            a = center + (i - (len(line) - 1) / 2) * 0.064
            tile = Image.new("L", (96, 96))
            ImageDraw.Draw(tile).text((48, 46), ch, 255, font, anchor="mm")
            tile = tile.rotate(-np.rad2deg(a), resample=Image.Resampling.BICUBIC)
            mask.paste(
                tile, (round(976 + 867 * np.sin(a)), round(976 - 867 * np.cos(a))), tile
            )
    field = np.asarray(mask.filter(ImageFilter.GaussianBlur(2)), dtype="f") / 255
    rim = np.roll(field, 4, axis=0) - np.roll(field, -4, axis=0)
    return Image.fromarray(
        np.clip(144 + 57 * field - 96 * rim, 65, 255).astype("uint8")
    ).convert("RGB")


def finish_details(car):
    stamp = car.texture("Sidewall relief", sidewall())
    seed = np.random.default_rng(88)
    # B and G modulate the existing metal and roughness respectively.
    grain = seed.normal(0, 1, (256, 256))
    grain = np.stack(
        [np.full_like(grain, 255), 210 - 39 * grain, 225 + 29 * grain], axis=2
    )
    spark = car.texture("Flake", Image.fromarray(grain.clip(0, 255).astype("uint8")))
    for node, name, prim in car.parts():
        attr = prim["attributes"]
        pos = car.array(attr["POSITION"]).copy()
        x, y, z = pos.T
        r = np.hypot(y, z)
        mat = car.materials[name]
        pbr = mat["pbrMetallicRoughness"]
        if name in ("Body", "Roof"):
            # Continuous oblique projection across the front door cuts.
            a, b, c = (pos + node.get("translation", [0, 0, 0])).T
            uv = np.c_[a + 0.77 * c, b + 0.48 * a - 0.51 * c] / 0.33
            pbr["metallicRoughnessTexture"] = {
                "index": spark,
                "texCoord": car.uv(prim, uv),
            }
            pbr.update(metallicFactor=0.67, roughnessFactor=0.268)
            mat["extensions"]["KHR_materials_clearcoat"]["clearcoatRoughnessFactor"] = (
                0.076
            )
        elif name == "Sidewall":
            pbr["baseColorTexture"] = {
                "index": stamp,
                "texCoord": car.uv(prim, np.c_[0.5 - z / 0.746, 0.5 - y / 0.746]),
            }
            pbr["baseColorFactor"] = [0.099, 0.105, 0.116, 1]
        elif name == "Rubber" and node["name"] == "Wheel_FL":
            # Recess the short diagonal ribs under the lettering band.
            x[(x > 0.1219) & (r > 0.312) & (r < 0.328)] -= 0.0028
            car.array(attr["POSITION"])[:] = pos
        elif node["name"] == "Nose":
            if name in ("Chrome", "Piano", "Shadow chrome"):
                # Thin spoiler trims in v1 occupy the same plane as the bumper.
                # Identify the two strips by the endpoints of each 34-point row.
                starts = np.where(np.isclose(abs(x), 0.437, atol=0.0001) & (y < 0.24))[
                    0
                ]
                rows = 0
                for j in starts:
                    if j + 33 < len(x) and abs(x[j + 33]) > 0.85 and y[j + 33] < 0.3:
                        z[j : j + 34] += 0.0022 if name == "Piano" else 0.0014
                        rows += 1
                assert rows == (8 if name == "Chrome" else 6), (name, rows)
                car.array(attr["POSITION"])[:] = pos
            elif name == "Projector":
                mat["emissiveFactor"] = [0.58, 0.78, 1]
            elif name == "Black nickel":
                ao = car.array(attr["TEXCOORD_0"])
                ao[:, 0] *= np.clip(0.72 + 3.2 * (z - 2.45) + 0.65 * x * x, 0.54, 1)
        elif name == "Lens":
            # A larger air gap between clear cover and the reflector bowls.
            z += 0.008
            car.array(attr["POSITION"])[:] = pos


def optics(car):
    """Add six projector cups behind the outer shell and a tapered light guide.
    Use the same pre-form coordinates and tooling correction as detail.projector.
    """
    import cars
    from finish import final_form
    from mesh import grid, lin, pipe

    c = cars.Car("van")
    scene = cars.init()
    cars.textures(scene)
    cars.palette(c)
    cars.part("Nose")
    for s in (-1, 1):

        def pt(u, t, d, s=s):
            return (
                s * (0.465 + 0.441 * u + (0.062 - 0.06 * u) * t),
                0.837 + 0.079 * u**1.6 + 0.141 * t - 0.02 * t * u,
                c.F - 0.048 - 0.055 * u - 0.163 * u**3 + 0.01 * t + d,
            )

        for i in range(3):

            def bowl(mat, profile, i=i):
                grid(
                    mat,
                    [
                        [
                            pt(
                                0.193 + 0.271 * i + 0.064 * r * np.cos(a),
                                0.524 + 0.152 * r * np.sin(a),
                                d,
                            )
                            for a in lin(0, 2 * np.pi, 32)
                        ]
                        for r, d in profile
                    ],
                )

            bowl("Black nickel", [(1.08, 0.016), (1.04, 0.026), (0.98, 0.027)])
            bowl("Chrome", [(0.99, 0.027), (0.91, 0.028), (0.73, 0.0225)])
            bowl(
                "Optical glass",
                [(0.74, 0.023), (0.68, 0.026), (0.5, 0.029), (0.31, 0.030)],
            )
            bowl("Projector", [(0.4, 0.0298), (0.28, 0.031), (0.001, 0.0316)])
        pipe(
            "LED",
            [pt(u, 0.842, 0.026) for u in lin(0.028, 0.88, 42)]
            + [pt(0.919, 0.815, 0.026), pt(0.94, 0.744, 0.026), pt(0.94, 0.597, 0.026)],
            0.0048,
            8,
        )
    groups = scene.pack()
    final_form(c, groups)
    for node, m, prim in car.parts():
        if (node["name"], m) not in groups:
            continue
        pos, norm, f, _ = groups[node["name"], m]
        attr = prim["attributes"]
        old = len(car.array(attr["POSITION"]))
        for index, addition in [
            (attr["POSITION"], pos),
            (attr["NORMAL"], norm),
            (attr["TEXCOORD_0"], np.tile([0.85, 0.5], (len(pos), 1))),
            (prim["indices"], (f + old).reshape(-1, 1)),
        ]:
            a = car.doc["accessors"][index]
            prev = car.array(index)
            full = np.vstack((prev, addition)).astype(prev.dtype)
            del prev
            a["count"] = len(full)
            view = car.doc["bufferViews"][a["bufferView"]]
            car.data.extend(bytes(-len(car.data) % 4))
            view.update(byteOffset=len(car.data), byteLength=full.nbytes)
            car.data.extend(full.tobytes())
