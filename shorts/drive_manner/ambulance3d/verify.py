"""Check rendered files, measurements and a GLB's self-contained resource table."""

import json
import struct
import subprocess
from pathlib import Path

from PIL import Image, ImageStat

OUT = Path(__file__).resolve().parent / "out"
STILLS = [
    "front",
    "side",
    "left",
    "rear",
    "angle",
    "back",
    "top",
    "grille",
    "beacon",
    "speaker",
    "hatch",
    "driver",
    "arch",
    "roof",
    "closeSide",
    "lineup",
    "far",
    "lights",
    "brake",
    "doors",
    "bay",
    "street",
    "portrait",
    "passing",
]


def main():
    stats = json.loads((OUT / "stats.json").read_text())
    checks = json.loads((OUT / "checks.json").read_text())
    for name, model in stats.items():
        path = OUT / (name + ".glb")
        with path.open("rb") as f:
            magic, version, length, json_size, kind = struct.unpack("<4sIII4s", f.read(20))
            assert magic == b"glTF" and version == 2 and kind == b"JSON"
            gltf = json.loads(f.read(json_size))
        assert length == path.stat().st_size == checks[name]["bytes"] == model["bytes"] <= 40_000_000
        assert (
            checks[name]["triangles"]
            == model["triangles"]
            <= (20_000 if name.endswith("_far") else 400_000)
        )
        assert model["degenerateTriangles"] == model["opposedNormals"] == 0
        assert model["validation"] == {"numErrors": 0, "numWarnings": 0}
        assert all("uri" not in x for section in ("images", "buffers") for x in gltf[section])
        assert len(gltf["images"]) == 1
        print(name, model["triangles"], "triangles,", length, "bytes")
    for name in STILLS:
        with Image.open(OUT / "views" / (name + ".jpg")) as img:
            assert img.size == ((1080, 1920) if name in ("portrait", "passing") else (1200, 1200)), name
            assert max(ImageStat.Stat(img).stddev) > 8, name
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "stream=codec_type,width,height,nb_frames,r_frame_rate",
        "-of",
        "json",
        str(OUT / "motion.mp4"),
    ]
    streams = json.loads(subprocess.check_output(cmd))["streams"]
    assert len(streams) == 1
    v = streams[0]
    assert (v["codec_type"], v["width"], v["height"], int(v["nb_frames"]), v["r_frame_rate"]) == (
        "video",
        1080,
        1920,
        108,
        "24/1",
    )
    print(len(STILLS), "images and 108 video frames checked")


if __name__ == "__main__":
    main()
