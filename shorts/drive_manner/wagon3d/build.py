"""Pearl high-roof compact. Metres, +Z towards the bonnet, −X on the driver's side."""

import io
import json
import os
import subprocess
import sys
from copy import copy
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
CARS = HERE.parent / "cars3d"
sys.path.insert(0, str(CARS))
from body import exterior
from cabin import interior
from cars import Car, palette, textures
from finish import clear_wells, final_form
from furniture import nursery
from mesh import ease, grid, init, lin, mat, part, srgb, unit
from trim import nose, sides, tail
from wheels import running


class Compact(Car):
    def __init__(self):
        super().__init__("galmom_wagon")
        self.W, self.H, self.F = 0.82, 1.87, 1.90
        self.R, self.track, self.fw, self.rw = 0.302, 0.712, 1.23, -1.36
        self.sill, self.cut = 0.158, 0.221
        self.a0, self.a1, self.b, self.c = 1.14, 0.714, -0.218, -0.994
        self.d0, self.d1, self.hinge = -1.73, -1.693, 0.785
        self.nose, self.tail = 1.571, self.d0
        self.seatX, self.hipY, self.hipZ = 0.361, 0.726, 0.115
        self.wheel = np.array([-0.361, 1.02495, 0.522475])
        self.floor = 0.280
        self.second_row = (0.349, 0.738, -0.857, 0.508)

    def belt(self, z):
        return 1.045 + 0.041 * ease((1.2 - z) / 2.7) - 0.083 * ease((z - 1.08) / 0.584)

    def top(self, z):
        return self.H - 0.084 - 0.009 * ((z + 0.66) / 1.52) ** 2

    def spec(self):
        s = super().spec()
        s.update(
            steering_node="SteeringWheel",
            driver_window={
                "node": "Pane_-1_2",
                "open_delta": [0.008, -0.654, 0],
            },
            sticker={"node": "BabyInCar", "text": "BABY IN CAR"},
            child_seat="ChildSeat",
            rear_adult="right",
            front_passenger_door="Door_L",
        )
        s["wheels"].update(steering_range_deg=[-25, 25], forward_roll_axis=[1, 0, 0])
        s["seats"].sort(key=lambda a: a["row"])
        for seat in s["seats"]:
            for k in ["hip", "cushion_top"]:
                seat[k] = [round(d, 6) for d in seat[k]]
        return s


def finish_paint(c, scene):
    textures(scene)
    palette(c)
    mat("Body", "f4f3f0", 0.29, 0.207, 1, 0.057)
    mat("Roof", "f7f5f3", 0.27, 0.205, 1, 0.062)
    mat("Plate", "edece6", 0.09, 0.44)
    mat("Windshield", "2b4a5a", 0.10, 0.057, 0.86, 0.035, 0.24)
    mat("Privacy", "152332", 0.17, 0.079, 0.97, 0.046, 0.62)
    mat("Glass", "335162", 0.11, 0.074, 0.95, 0.045, 0.26)
    mat("Rose", "f7c59d", 0.91, 0.185, 0.58, 0.085)
    mat("Blade", "fbfbff", 1, 0.072, 0.43, 0.068)
    mat("Housing", "141824", 0.56, 0.23, 0.86, 0.054)
    mat("Blue glass", "496180", 0.54, 0.093, 1, 0.041)
    mat("Beam", "c4d9e8", 0.31, 0.18, 1, 0.08)
    mat("Daylight", "e5f5ff", 0.19, 0.135, 0.69, 0.046)
    mat("Brake", "a9000a", 0.17, 0.215, 0.82, 0.061)
    mat("CentreStop", "981224", 0.21, 0.21, 0.71, 0.08)
    for side in ("R", "L"):
        mat("Turn_" + side, "ec790e", 0.3, 0.193, 0.78, 0.082)
    for m, col in {
        "Hide": "514451",
        "Fabric": "a99897",
        "Liner": "cbbeb6",
        "Thread": "f6d5bd",
        "Trim": "363039",
        "Fascia": "b29287",
    }.items():
        scene.mats[m]["pbrMetallicRoughness"]["baseColorFactor"] = srgb(col) + [1]


def sticker(c, scene):
    # Map hand-drawn paths onto a grid that lies just outside the curved privacy glass.
    png = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(HERE / "baby.svg"), "-f", "image2pipe", "-vcodec", "png", "-"]
    )
    pixels = Image.open(io.BytesIO(png)).convert("RGBA")
    scene.texture("Sleeping child", pixels)
    mat("BabyInCar", "ffffff", 0, 0.88)
    tex = {"index": scene.tex["Sleeping child"]}
    decal = scene.mats["BabyInCar"]
    decal["pbrMetallicRoughness"].update(baseColorTexture=tex, baseColorFactor=[0.67, 0.67, 0.67, 1])
    decal.update(
        alphaMode="MASK",
        alphaCutoff=0.48,
        doubleSided=False,
        emissiveTexture=tex,
        emissiveFactor=[0.31, 0.31, 0.31],
    )
    part("BabyInCar", parent="Car")

    # Top-down glTF UVs. Screen right is -X for a rear view facing +Z.
    def at(u, v):
        t = 0.458 - 0.317 * v
        x = 0.509 - 0.506 * u
        return c.glass(1, x / c.upper(1, c.d0 + (c.d1 - c.d0) * t, t)[0], t, True, 0.0052)

    uv = np.array([[(u, v) for u in lin(0, 1, 32)] for v in lin(1, 0, 14)])
    grid("BabyInCar", [[at(u, v) for u, v in row] for row in uv])
    # The shared mesh helper keeps automatic UVs for grain maps only.
    return uv.reshape(-1, 2).astype("f")


def fit(c, scene, groups, decal_uv):
    key = ("BabyInCar", "BabyInCar")
    groups[key] = (*groups[key][:3], decal_uv)
    # The sticker needs the exact same final tooling pass as the glass.
    temp = ("Backlight1", "BabyInCar")
    groups[temp] = groups.pop(key)
    final_form(c, groups)
    groups[key] = groups.pop(temp)
    clear_wells(c, groups)
    # Machine the paired-spoke wheel at compact tyre dimensions. All four use one mesh.
    scale = np.array([c.tire / 0.242, c.R / 0.369, c.R / 0.369])
    o = scene.origins["Wheel_FL"]
    for k, (p, n, f, uv) in groups.items():
        if k[0] == "Wheel_FL":
            groups[k] = ((p - o) * scale + o, unit(n / scale).astype("f"), f, uv)


def build(draft=False):
    OUT.mkdir(exist_ok=True)
    # shade.py locates its C++ source and local OpenMP cache under cars3d.
    os.chdir(CARS)
    c = Compact()
    scene = init()
    finish_paint(c, scene)
    part("Car")
    exterior(c, sliding=True)
    sides(c)
    nose(c)
    tail(c)
    uv = sticker(c, scene)
    wheel = copy(c)
    wheel.v, wheel.tire = True, 0.242
    # Preserve the compact axle centres and calipers. Resize the wheel about its hub.
    wheel.R = 0.369
    running(wheel, scene)
    for name in scene.parts:
        if name.startswith(("Steer_", "Axle_", "Roll_", "Wheel_")):
            scene.origins[name][1] = c.R
            for pieces in scene.parts[name].values():
                for p, _, _, _ in pieces:
                    p[:, 1] += c.R - wheel.R
            if name.startswith("Roll_"):
                scene.extras[name] = {"radius": c.R}
    interior(c, second_row=c.second_row)
    nursery(c)
    spec = c.spec()
    scene.extras["Car"] = spec
    shapes = scene.pack()
    fit(c, scene, shapes, uv)
    spec["mesh"] = scene.glb(OUT / (c.name + ".glb"), not draft, shapes)
    spec["mesh"]["unique_triangles"] = sum(len(f) for _, _, f, _ in shapes.values())
    doc = {"units": "m", "up": "+Y", "forward": "+Z", "right": "-X", "cars": {c.name: spec}}
    (OUT / "seats.json").write_text(json.dumps(doc, indent=2) + "\n")


if __name__ == "__main__":
    build("--draft" in sys.argv)
