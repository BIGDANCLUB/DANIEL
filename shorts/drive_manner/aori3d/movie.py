"""Encode the silent review. Preserve clean camera frames for reuse before adding review labels."""

import json
import os
import subprocess
import sys
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
out = Path("out")
labels = {
    "rear": ("後方カメラ", "0xff5151"),
    "front": ("前方カメラ", "0xff5151"),
    "rearRecord": ("後方の記録", "0x64dece"),
    "frontRecord": ("前方の記録", "0x64dece"),
    "patrol": ("しばらく後", "0xf8d166"),
}
font = Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc")


def review_labels(edit):
    filters = []
    for cut in edit["edit"]:
        if cut["name"] not in labels:
            continue
        text, color = labels[cut["name"]]
        first = cut["frame"]
        when = f"enable='between(n,{first},{first + cut['frames'] - 1})'"
        filters.extend(
            [
                f"drawbox=x=32:y=31:w=194:h=54:color=0x101b24@0.82:t=fill:{when}",
                f"drawbox=x=32:y=31:w=5:h=54:color={color}:t=fill:{when}",
                f"drawtext=fontfile={font}:text={text}:fontcolor=white:fontsize=27:x=60:y=44:{when}",
            ]
        )
    return filters


def encode(filename, folder, fps, count, labels=()):
    filters = list(labels)
    filters.extend(["scale=in_range=pc:out_range=tv:out_color_matrix=bt709", "format=yuv420p"])
    dest = out / filename
    local = Path(".tmp") / filename
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-framerate",
            str(fps),
            "-i",
            str(Path(".tmp") / folder / "%04d.jpg"),
            "-frames:v",
            str(count),
            "-vf",
            ",".join(filters),
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "4",
            "-crf",
            "16",
            "-preset",
            "medium",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-movflags",
            "+faststart",
            str(local),
        ],
        check=True,
    )
    probe = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-count_frames",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=codec_name,width,height,pix_fmt,r_frame_rate,duration,nb_read_frames",
            "-of",
            "json",
            str(local),
        ]
    )
    stream = json.loads(probe)["streams"][0]
    assert int(stream["nb_read_frames"]) == count
    assert abs(float(stream["duration"]) - count / fps) < 0.001
    assert (stream["width"], stream["height"]) == (1280, 720)
    assert stream["r_frame_rate"] == f"{fps}/1"
    local.replace(dest)
    print(stream)
    return stream


if __name__ == "__main__":
    if "--feeds" in sys.argv:
        data = json.loads((out / "feeds.json").read_text())
        for feed in data["feeds"]:
            side = feed["side"]
            feed["stream"] = encode(f"dashcam_{side}.mp4", side, data["fps"], feed["frames"])
        (out / "feeds.json").write_text(json.dumps(data, indent=2) + "\n")
    else:
        edit = json.loads((out / "edit.json").read_text())
        stream = encode("motion.mp4", "frames", edit["fps"], edit["count"], review_labels(edit))
        (out / "movie.json").write_text(json.dumps(stream, indent=2) + "\n")
