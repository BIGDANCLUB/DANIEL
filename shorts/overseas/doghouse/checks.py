"""Inspection views of the hidden parts and repeatable checks on the final files."""

import json
import subprocess
import sys
from math import pi

import numpy as np
from captions import Captions, bounce, check, font
from house import House, build
from look import WORK, Camera, Scene
from PIL import Image, ImageDraw
from render import KEYS
from sheets import INK, TEAL, title


def parts():
    a = Image.new("RGB", (1080, 1920), "#fef6e4")
    d = ImageDraw.Draw(a)
    title(d, 55, 70, 26, "KENNEL   /   CONSTRUCTION STUDIES", TEAL, "lm")
    title(d, 55, 149, 70, "From shell to shelter", INK, "lm")

    def panel(c, eye, span, focus, x, y, w, h, label):
        sc = Scene("study")
        sc.box(
            (0, 0, -0.008),
            (12, 12, 0.016),
            sc.mat("fef6e4", "ead9be", width=0, group=50),
        )
        build(sc, c)
        cam = Camera(focus, eye, span)
        a.paste(sc.render(cam, w, h, 2, line=2.7), (x, y))
        title(d, x + w // 2, y + h + 17, 26, label, TEAL)
        return cam

    panel(
        House(
            width=1.8,
            depth=1.6,
            height=1.01,
            lift=0,
            pitch=0,
            eave=0,
            side_eave=0,
            entry=0,
            sill=0,
            divider=0,
            flap=None,
            lining=0,
            vent=False,
            straw=0,
        ),
        (0.61, -1, 0.45),
        2.78,
        (0, 0.79, 0.52),
        24,
        230,
        508,
        441,
        "Flat roof",
    )
    panel(
        House(flap=(0.94, 0.18)),
        (0.34, -1, 0.32),
        2.25,
        (0, 0.51, 0.496),
        546,
        230,
        508,
        441,
        "Split flap",
    )
    panel(
        House(roof=pi * 0.321, flap=None),
        (-0.78, -1, 0.78),
        2.67,
        (0, 0.58, 0.986),
        20,
        763,
        613,
        667,
        "Hinged roof and stay",
    )
    panel(
        House(),
        (0.55, 1, 0.26),
        1.18,
        (-0.28, 1.24, 0.67),
        652,
        763,
        406,
        667,
        "Hooded vent",
    )
    c = House(lift=0.0508)
    cam = panel(
        c,
        (0.21, -1, 0.087),
        0.623,
        (0.49, 0.062, 0.065),
        25,
        1518,
        1030,
        313,
        "Ground to underside of floor",
    )
    low = cam.project((0.412, 0, 0), 1030, 313) + [25, 1518]
    high = cam.project((0.412, 0, c.lift), 1030, 313) + [25, 1518]
    labels = Captions(a)
    labels.dimension(low, high, "2 in+", "5 cm+", low - [188, 72])
    assert not any(l["risks"] for l in labels.report)
    a.save(WORK / "house_parts.png")
    a.resize((540, 960), Image.Resampling.LANCZOS).save(WORK / "parts_preview.png")


def check_type():
    assert [bounce("word", i) for i in range(5)] == [1.08, 1.05, 1.02, 1.0, 1.0]
    assert bounce("heading", 5) == 1.1 and bounce("heading", 9) == 1
    assert bounce("name", 4) == 1.08 and bounce("name", 10) == 1
    assert check((11, 850, 450, 1350), [("nose", (405, 1222, 540, 1338))]) == [
        "edge",
        "nose",
    ]
    assert check((100, 850, 1000, 1350), [("nose", (1010, 1222, 1065, 1338))]) == []
    for age in range(12):
        im = Image.new("RGB", (1080, 1920))
        cap = Captions(im)
        cap.label("STAND · TURN · LIE", "action", age=age)
        cap.label("NIGHT 1", "heading", age=age)
        cap.label("grass", "word", age=age)
        cap.dimension((360, 822), (360, 962), "2 in+", "5 cm+", (194, 871), age)
        assert not any(part["risks"] for part in cap.report)
    for size, glyph in [
        (95, "x"),
        (95, "I"),
        (85, "I"),
        (74, "I"),
        (84, "2"),
        (42, "5"),
    ]:
        _a, b, _c, d = font(size).getbbox(glyph)
        print(size, glyph, "px", (d - b) / 4)
    result = json.loads((WORK / "timings.json").read_text())
    assert not any(text["risks"] for frame in result.values() for text in frame["text"])
    # Screen rectangles in the six locked compositions, measured on the PNGs.
    objects = [
        [("deck opening", (343, 636, 958, 820))],
        [("mud at paws", (408, 1110, 616, 1254))],
        [("flap", (524, 758, 732, 1070)), ("bowl", (552, 1071, 705, 1182))],
        [("sill", (288, 1135, 718, 1244))],
        [("airflow", (712, 650, 856, 1360))],
        [("bowl", (746, 1063, 907, 1220))],
    ]
    for key, items in zip(KEYS, objects):
        for text in result[key]["text"]:
            assert not check(text["peak"], items), (key, text["text"])
    avg = np.mean([q["seconds"] for q in result.values()])
    print(
        "seconds per frame, 30 fps hours, 60 s at half frame rate",
        avg,
        avg * 4950 / 3600,
        avg * 4050 / 3600,
    )


def check_delivery():
    for k in KEYS + [
        "dog_turn",
        "dog_face",
        "dog_poses",
        "compare",
        "house_parts",
        "review",
    ]:
        with Image.open(WORK / (k + ".png")) as im:
            assert im.size == (1080, 1920) and im.format == "PNG"
            im.verify()
    data = json.loads((WORK / "clearance.json").read_text())
    assert (
        min(data["minima"]) >= -1e-6
        and data["max_drift"] < 1e-6
        and data["locked_samples"] > 0
    )
    for angle in ("door", "top"):
        path = WORK / f"motion_{angle}.mp4"
        cmd = [
            "ffprobe",
            "-v",
            "error",
            "-count_frames",
            "-show_streams",
            "-of",
            "json",
            str(path),
        ]
        stream = json.loads(subprocess.check_output(cmd))["streams"][0]
        assert (stream["width"], stream["height"]) == (1080, 1920)
        assert (
            stream["r_frame_rate"] == "30/1"
            and int(stream["nb_read_frames"]) == data["frames"] == 144
        )
        print(angle, stream["duration"], stream["nb_read_frames"])
    print(
        "Minimum clearance (m)", data["minima"], "locked pairs", data["locked_samples"]
    )


if __name__ == "__main__":
    if "--parts" in sys.argv:
        parts()
    check_type()
    if "--all" in sys.argv:
        check_delivery()
