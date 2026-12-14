"""Decode the delivered file, check text timing, audio and stream properties."""

import itertools
import json
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

mode = sys.argv[1]
assert mode in ("preview", "final", "final_b")
revision = mode == "final_b"
edit = "_b" if revision else ""
fps = 15 if mode == "preview" else 30
film = Path("/home/user/out/drive_manner") / (
    {"preview": "draft3_preview.mp4", "final": "draft3.mp4", "final_b": "draft3b.mp4"}[
        mode
    ]
)
shots = json.loads(Path("shots" + edit + ".json").read_text())
cuts = json.loads(Path("cuts" + edit + ".json").read_text())
timing = json.loads(Path("timing.json").read_text())
duration = cuts[-1]
count = round(duration * fps)
v, a = json.loads(
    subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", film]
    )
)["streams"]
assert (v["width"], v["height"], v["r_frame_rate"]) == (36 * fps, 64 * fps, f"{fps}/1")
assert int(v["nb_frames"]) == count and all(
    abs(float(s["duration"]) - duration) < 0.002 for s in [v, a]
)
log = subprocess.run(
    [
        "ffmpeg",
        "-hide_banner",
        "-i",
        film,
        "-vn",
        "-af",
        "silencedetect=noise=-45dB:d=0.25,ebur128=peak=true",
        "-f",
        "null",
        "-",
    ],
    capture_output=True,
    text=True,
    check=True,
).stderr
silence = log.count("silence_start:")
volume = log.split("Summary:")[-1]
lufs = float(re.search(r"I:\s+([-0-9.]+) LUFS", volume)[1])
peak = float(re.search(r"Peak:\s+([-0-9.]+) dBFS", volume)[1])
assert abs(lufs + 14) <= 0.5 and peak <= -1 and silence == 0, (volume, silence)

# Compare each original trimmed waveform to the decoded soundtrack at the
# scripted sample offset. No stretching, delay search or time warping.
data = subprocess.check_output(
    [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-i",
        film,
        "-vn",
        "-ac",
        "1",
        "-ar",
        "24000",
        "-f",
        "f32le",
        "-",
    ]
)
pcm = np.frombuffer(data, dtype="<f4")
inputs = np.load(".work/voices.npz")
corr = []
for i, line in enumerate(timing):
    start = round(24000 * line["start"])
    original = inputs[f"arr_{i}"]
    corr.append(float(np.corrcoef(pcm[start : start + len(original)], original)[0, 1]))
assert min(corr) > 0.7, corr


def overlay(name, x, y):
    rgba = cv2.imread(".work/art/" + name + ".png", cv2.IMREAD_UNCHANGED)
    if name.startswith("timer"):
        rgba = cv2.resize(rgba, (450, 219), interpolation=cv2.INTER_AREA)
    h, w = rgba.shape[:2]
    if name.startswith("score"):
        x, y = round((1080 - w) / 2), round(y - h / 2)
    patch = np.zeros((1920, 1080, 4), np.uint8)
    patch[y : y + h, x : x + w] = rgba
    thumb = cv2.resize(patch, (270, 480), interpolation=cv2.INTER_AREA)
    mask = thumb[:, :, 3] > 253
    luma = thumb[:, :, :3] @ np.array([0.0722, 0.7152, 0.2126])
    return np.where(mask), luma[mask].astype(float)


title = overlay("title", 0, 0)
talk = [overlay(f"talk{i:02}", 0, 450) for i in range(len(timing))]
# The counter and the result cards are checked after their entrances settle.
inserts = {
    round(at * fps): [overlay(f"timer_{clock}", 598, 1650)]
    for at, clock in [
        (next(line["start"] for line in timing if line["n"] == 14) + 0.08, 238),
        (shots["frozen"] - 0.06, 280),
        (shots["dread"], 300),
    ]
}
for at, cy in [(shots["line"] - 0.24, 1340), (duration - 0.23, 780)]:
    inserts[round(at * fps)] = [overlay(f"score{j}", 0, cy + 196 * j) for j in range(3)]
# Contact sheets from decoded frames, including both endpoints of short motions.
pick = {}
for j, name in enumerate(shots):
    first = int(np.ceil(cuts[j] * fps))
    last = int(np.ceil(cuts[j + 1] * fps)) - 1
    at = [0.5]
    if name in (
        "arrival",
        "driver",
        "overhead",
        "wave",
        "enter",
        "window",
        "no",
        "outDoor",
        "frozen",
        "lock3",
        "lock4",
        "release",
        "meter",
        "rush",
        "bow",
        "smile",
    ):
        at = [0.09, 0.91]
    if name in (
        "mintExit",
        "vanExit",
        "pointing",
        "board",
        "slump",
        "tears",
        "turn",
        "watch",
    ):
        at = [0.05, 0.52, 0.96]
    if name in ("park", "serve"):
        at = [0.04, 0.38, 0.64, 0.94]
    if revision:
        samples = {
            "driver": 4,
            "driverSide": 4,
            "overhead": 2,
            "leave": 1,
            "outDoor": 2,
            "returnVan": 11,
            "turn": 5,
            "tap": 6,
            "watch": 6,
            "frozen": 6,
            "dread": 3,
            "lock3": 2,
            "lock4": 2,
            "shock": 4,
            "meter": 2,
            "payExit": 9,
            "slump": 8,
            "release": 2,
            "park": 2,
            "tears": 7,
            "line": 1,
        }
        if name not in samples:
            continue
        at = np.linspace(0, 1, samples[name]) if samples[name] > 1 else [0.5]
    for p in at:
        pick[round(first + p * (last - first))] = name
cap = cv2.VideoCapture(str(film))
worst = 0
min_std = 255
thumbs = []
font = ImageFont.truetype("DejaVuSans.ttf", 15)
for i in range(count):
    ok, rgb = cap.read()
    assert ok, i
    small = cv2.resize(rgb, (270, 480), interpolation=cv2.INTER_AREA)
    y = small @ np.array([0.0722, 0.7152, 0.2126])
    expected = [title] + [
        talk[k] for k, row in enumerate(timing) if row["start"] <= i / fps < row["end"]
    ]
    expected.extend(inserts.get(i, []))
    for ix, ref in expected:
        worst = max(worst, np.abs(y[ix] - ref).mean())
    min_std = min(min_std, y[171:370].std())
    if i in pick:
        image = Image.fromarray(small[:, :, ::-1]).resize(
            (216, 384), Image.Resampling.LANCZOS
        )
        thumbs.append((image, i))
assert not cap.read()[0]
cap.release()
assert worst < 16 and min_std > 6, (worst, min_std)
for idx in range(0, len(thumbs), 30):
    batch = thumbs[idx : idx + 30]
    sheet = Image.new("RGB", (6 * 216, 405 * ((len(batch) + 5) // 6)), "#101821")
    pen = ImageDraw.Draw(sheet)
    for j, (image, i) in enumerate(batch):
        x = j % 6 * 216
        y = j // 6 * 405
        sheet.paste(image, (x, y + 21))
        pen.text(
            (x + 7, y + 1), f"{i:04}     {i / fps:05.2f} s", font=font, fill="#94d7e5"
        )
    sheet.save(f"{mode}_contact{idx // 30 + 1}.jpg", quality=94)
gaps = np.array([b["start"] - a["end"] for a, b in itertools.pairwise(timing)])
dialogue = gaps[gaps < 0.31]
assert len(dialogue) == 15 and np.min(dialogue) > 0.05 and np.max(dialogue) < 0.15
result = {
    "film": film.name,
    "size": [v["width"], v["height"]],
    "fps": fps,
    "frames": count,
    "videoSeconds": float(v["duration"]),
    "audioSeconds": float(a["duration"]),
    "cuts": len(shots),
    "meanShotSeconds": round(duration / len(shots), 4),
    "dialogueGaps": len(dialogue),
    "meanDialogueGapSeconds": round(float(dialogue.mean()), 4),
    "allGapsIncludingFoleySeconds": round(float(gaps.mean()), 4),
    "integratedLUFS": lufs,
    "truePeakDbTP": peak,
    "silenceCount45dB250ms": silence,
    "contactFrames": len(thumbs),
    "counterAndScoreCheckFrames": sorted(inserts),
    "checkedVoiceClips": len(corr),
    "minVoiceCorrelation": round(min(corr), 4),
    "maxMeanTextLumaError": round(float(worst), 3),
}
if revision and film.with_name("draft3.mp4").exists():

    def audio_hash(path):
        return subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                path,
                "-map",
                "0:a:0",
                "-c",
                "copy",
                "-f",
                "hash",
                "-",
            ]
        )

    result["sameAudioPacketsAsDraft3"] = audio_hash(film) == audio_hash(
        film.with_name("draft3.mp4")
    )
    assert result["sameAudioPacketsAsDraft3"]
print(json.dumps(result, indent=2))
Path(mode + "_checks.json").write_text(json.dumps(result, indent=2) + "\n")
