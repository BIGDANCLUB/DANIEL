"""Check the encoded picture order, overlay timing, audio alignment and volume."""

import json
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

mode = sys.argv[1]
assert mode in ("final", "preview")
fps = 30 if mode == "final" else 15
film = Path("/home/user/out/drive_manner") / (
    "draft2.mp4" if fps == 30 else "draft2_preview.mp4"
)


def run(*args):
    return subprocess.check_output(args)


info = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-of", "json", film))
v, a = info["streams"]
assert (v["width"], v["height"], v["r_frame_rate"]) == (36 * fps, 64 * fps, f"{fps}/1")
assert (
    int(v["nb_frames"]) == 50 * fps
    and float(v["duration"]) == float(a["duration"]) == 50
)


def audio(file):
    d = run(
        "ffmpeg",
        "-v",
        "error",
        "-i",
        file,
        "-vn",
        "-ac",
        "1",
        "-ar",
        "24000",
        "-f",
        "f32le",
        "-",
    )
    return np.frombuffer(d, np.float32)[: 50 * 24000]


wav, mux = audio(".work/mix.wav"), audio(film)
corr = np.corrcoef(wav, mux)[0, 1]
assert corr > 0.99, corr
volume = subprocess.run(
    [
        "ffmpeg",
        "-hide_banner",
        "-i",
        film,
        "-vn",
        "-af",
        "ebur128=peak=true",
        "-f",
        "null",
        "-",
    ],
    capture_output=True,
    text=True,
    check=True,
).stderr.split("Summary:")[-1]
lufs = float(re.search(r"I:\s+([-0-9.]+) LUFS", volume)[1])
peak = float(re.search(r"Peak:\s+([-0-9.]+) dBFS", volume)[1])
assert abs(lufs + 14) < 0.16 and peak < 0, volume


# Compare luma inside opaque letters and outlines, clear of the feathered edges.
def overlay(name, x, y):
    rgba = cv2.imread("../overlays/" + name + ".png", cv2.IMREAD_UNCHANGED)
    h, w = rgba.shape[:2]
    patch = np.zeros((1920, 1080, 4), np.uint8)
    patch[y : y + h, x : x + w] = rgba
    thumb = cv2.resize(patch, (270, 480), interpolation=cv2.INTER_AREA)
    mask = thumb[:, :, 3] > 253
    if name == "score0":
        mask[398:] = False
    luma = thumb[:, :, :3] @ np.array([0.0722, 0.7152, 0.2126])  # BT.709
    return np.where(mask), luma[mask].astype(float)


title = overlay("title", 0, 0)
talk = [overlay(f"talk{i:02}", 0, 450) for i in range(19)]
score = [overlay("score0", 66, 1383), overlay("score1", 168, 1604)]
timing = json.loads(Path("../audio/timing.json").read_text())
worst = 0
onset = [None, None]
frames = 0
min_scene_std = 255
with subprocess.Popen(
    [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        film,
        "-an",
        "-vf",
        "scale=270:480:flags=area,format=gray",
        "-f",
        "rawvideo",
        "-",
    ],
    stdout=subprocess.PIPE,
) as p:
    for i in range(50 * fps):
        y = np.frombuffer(p.stdout.read(270 * 480), dtype=np.uint8).reshape(480, 270)

        def difference(template, y=y):
            indices, ref = template
            return np.abs(y[indices] - ref).mean()

        t = i / fps
        expected = [title] + [
            talk[k] for k, line in enumerate(timing) if line["start"] <= t < line["end"]
        ]
        for k, mark in enumerate([47.28, 48.54]):
            if onset[k] is None and difference(score[k]) < 12:
                onset[k] = i
            if t >= mark:
                expected.append(score[k])
        worst = max(worst, max(difference(x) for x in expected))
        min_scene_std = min(min_scene_std, y[185:345].std())
        frames += 1
    assert p.stdout.read() == b"" and p.wait() == 0
assert worst < 14 and min_scene_std > 7, (worst, min_scene_std)
assert onset == [int(np.ceil(x * fps)) for x in [47.28, 48.54]], onset
result = {
    "film": film.name,
    "size": [v["width"], v["height"]],
    "fps": fps,
    "decodedFrames": frames,
    "videoSeconds": float(v["duration"]),
    "audioSeconds": float(a["duration"]),
    "scoreFramesFromZero": onset,
    "scoreTimes": [round(i / fps, 4) for i in onset],
    "maxMeanOverlayLumaError255": round(float(worst), 2),
    "lufs": lufs,
    "truePeakDb": peak,
    "audioCorrelation": round(float(corr), 6),
}
print(json.dumps(result, indent=2))
Path(mode + "_checks.json").write_text(json.dumps(result, indent=2) + "\n")
