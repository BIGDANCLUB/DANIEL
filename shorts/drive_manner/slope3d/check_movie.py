"""Verify the actual delivery video after encoding, including cuts and decoded frame order."""

import json
import subprocess
from pathlib import Path

import numpy as np

out = Path(__file__).resolve().parent / "out"
movie = out / "motion.mp4"
info = json.loads(
    subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=codec_name,width,height,nb_frames,avg_frame_rate,duration",
            "-of",
            "json",
            movie,
        ]
    )
)
(stream,) = info["streams"]
assert (stream["width"], stream["height"]) == (720, 1280)
assert stream["codec_name"] == "h264" and stream["avg_frame_rate"] == "24/1"
gray = subprocess.check_output(
    [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-threads",
        "2",
        "-i",
        movie,
        "-vf",
        "scale=180:320",
        "-pix_fmt",
        "gray",
        "-f",
        "rawvideo",
        "-",
    ]
)
frames = np.frombuffer(gray, dtype=np.uint8).reshape(-1, 320, 180)
assert len(frames) == int(stream["nb_frames"]) == 235
assert frames.std((1, 2)).min() > 12, "Empty frame"
step = np.abs(np.diff(frames.astype("f"), axis=0)).mean((1, 2))
# Only the three edits in views.mjs should be abrupt. Frame numbers start at zero.
cuts = [56, 125, 200]
found = sorted((np.argsort(step)[-3:] + 1).tolist())
assert found == cuts, (found, cuts)
other = np.delete(step, np.array(cuts) - 1)
report = {
    "stream": stream,
    "decoded": len(frames),
    "cuts": cuts,
    "maxOtherChange": float(other.max()),
    "minCutChange": float(step[np.array(cuts) - 1].min()),
}
(out / "movie.json").write_text(json.dumps(report, indent=2) + "\n")
print(report)
