"""Decode the delivered file, check text timing, audio and stream properties."""

import itertools
import json
import re
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

mode = "../compare/round_3"
fps = 30
film = Path("/home/user/out/drive_manner/draft4_r3.mp4")
edit = "_b"
cards = json.loads(Path("captions.json").read_text())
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
assert 45 <= duration <= 59
assert [row["n"] for row in timing] == list(dict.fromkeys(c["n"] for c in cards))
for line in timing:
    joined = "".join(c["caption"] for c in cards if c["n"] == line["n"])
    assert joined.replace("／", "") == line["caption"].replace("／", "")
assert all(a["end"] <= b["start"] for a, b in itertools.pairwise(cards))
assert all(c["start"] < c.get("reveal", c["end"]) <= c["end"] for c in cards)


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
talk = [
    overlay(f"talk{i:02}", 0, 450)
    for i in range(len(cards) + sum("prefix" in c for c in cards))
]
# The counter and the result cards are checked after their entrances settle.
inserts = {
    round(at * fps): [overlay(f"timer_{clock}", 598, 1650)]
    for at, clock in [
        (next(line["start"] for line in timing if line["n"] == 14) + 0.08, 238),
        (shots["frozen"] - 0.06, 280),
        (shots["frozen"] + 0.85, 300),
    ]
}
for i, delay in enumerate([1.46, 1.88, 2.30]):
    at = shots["tears"] + delay + 0.16
    inserts[round(at * fps)] = [overlay(f"score{i}", 0, 1340 + 196 * i)]
for at, cy in [(shots["line"] - 0.31, 1340), (shots["line"] - 0.06, 1340)]:
    inserts[round(at * fps)] = [overlay(f"score{j}", 0, cy + 196 * j) for j in range(3)]
# Contact sheets from decoded frames, including both endpoints of short motions.
pick = {}
for j, name in enumerate(shots):
    first = int(np.ceil(cuts[j] * fps))
    last = int(np.ceil(cuts[j + 1] * fps)) - 1
    samples = {
        "arrival": 3,
        "driver": 3,
        "mintExit": 5,
        "vanExit": 6,
        "reaction": 4,
        "returnVan": 7,
        "payExit": 6,
        "turn": 6,
        "leave": 5,
        "bow": 3,
        "smile": 3,
        "rant": 3,
        "enter": 3,
        "smug": 4,
        "watch": 5,
        "frozen": 4,
        "meter": 2,
        "slump": 4,
        "park": 4,
        "serve": 5,
        "tears": 8,
        "line": 2,
        "firstSign": 1,
        "rules": 1,
        "oneBay": 1,
        "sold": 1,
        "outside": 1,
    }.get(name, 2)
    at = np.linspace(0.04, 0.96, samples) if samples > 1 else [0.55]
    for p in at:
        pick[round(first + p * (last - first))] = name
cap = cv2.VideoCapture(str(film))
# Same picture window as the reference scan. Exclude phone UI and titles.
measurements = []
prev = None
detected = []

worst = 0
min_std = 255
thumbs = []
font = ImageFont.truetype("DejaVuSans.ttf", 15)
for i in range(count):
    ok, rgb = cap.read()
    assert ok, i
    reduced = cv2.resize(rgb, (216, 384), interpolation=cv2.INTER_AREA)
    if prev is None:
        first_view = reduced[92:].copy()
        prev = reduced
    crop = reduced[164:318, 5:183]
    diff = cv2.absdiff(crop, prev[164:318, 5:183])
    if diff.mean() > 24 and np.mean(diff > 28) > 0.41:
        detected.append(i)
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    measurements.append(
        [
            diff.mean(),
            gray.mean(),
            gray.std(),
            cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)[:, :, 1].mean(),
            (gray > 249).mean(),
            (gray < 6).mean(),
            cv2.Laplacian(gray, cv2.CV_32F).std(),
        ]
    )
    prev = reduced
    small = cv2.resize(rgb, (270, 480), interpolation=cv2.INTER_AREA)
    y = small @ np.array([0.0722, 0.7152, 0.2126])
    # Check the fully opaque display interval, not the changing border opacity.
    expected = [title] + [
        talk[row["prefix"] if i / fps < row.get("reveal", 0) - 1 / 30 else k]
        for k, row in enumerate(cards)
        if row["start"] + 1 / 30 <= i / fps <= row["end"] - 0.10
        and abs(i / fps - row.get("reveal", -1)) > 1 / 30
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
expected_cuts = [int(np.ceil(at * fps)) for at in cuts[1:-1]]
print(
    "unexpected",
    set(detected) - set(expected_cuts),
    "missing",
    set(expected_cuts) - set(detected),
)
assert detected == expected_cuts, (detected, expected_cuts)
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
values = np.array(measurements)
motion = values[:, 0][values[:, 0] < 14]
image_stats = dict(
    zip(
        ["luma", "contrast", "saturation", "above249", "below6", "laplacianStd"],
        values[:, 1:].mean(axis=0).round(5).tolist(),
    )
)
image_stats.update(
    medianChange=round(float(np.median(motion)), 3),
    p90Change=round(float(np.percentile(motion, 90)), 3),
    changeBelowPoint45=round(float((motion < 0.45).mean()), 5),
    changeBelowPoint10=round(float((motion < 0.10).mean()), 5),
    loopChange=round(float(cv2.absdiff(prev[92:], first_view).mean()), 3),
    detectedCuts=detected,
)
result = {
    "picture": image_stats,
    "film": film.name,
    "size": [v["width"], v["height"]],
    "fps": fps,
    "frames": count,
    "videoSeconds": float(v["duration"]),
    "audioSeconds": float(a["duration"]),
    "cuts": len(shots),
    "captions": len(cards),
    "meanShotSeconds": round(duration / len(shots), 4),
    "dialogueGaps": len(dialogue),
    "meanDialogueGapSeconds": round(float(dialogue.mean()), 4),
    "allGapsIncludingFoleySeconds": round(float(gaps.mean()), 4),
    "integratedLUFS": lufs,
    "truePeakDbTP": peak,
    "silenceCount45dB250ms": silence,
    "captionSeconds": round(sum(c["end"] - c["start"] for c in cards), 3),
    "contactFrames": len(thumbs),
    "counterAndScoreCheckFrames": sorted(inserts),
    "checkedVoiceClips": len(corr),
    "minVoiceCorrelation": round(min(corr), 4),
    "maxMeanTextLumaError": round(float(worst), 3),
}
print(json.dumps(result, indent=2))
Path(mode + "_checks.json").write_text(json.dumps(result, indent=2) + "\n")
