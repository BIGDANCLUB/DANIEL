"""Decode the delivered file, check text timing, audio and stream properties."""

import itertools
import json
import re
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import sys, shutil

cv2.setNumThreads(2)
stage = sys.argv[1]
assert stage in ("preview", "final")
fps = 15 if stage == "preview" else 30
mode = ".work/preview" if fps == 15 else "final"
filename = "dm003_" + ("preview" if fps == 15 else "draft1") + ".mp4"
film = Path(".work") / filename
shots = json.loads(Path("shots.json").read_text())
cuts = [s["start"] for s in shots] + [shots[-1]["end"]]
timing = cards = json.loads(Path("timing.json").read_text())
duration = cuts[-1]
count = round(duration * fps)
directory = Path(".work") / stage
for i in range(count):
    assert (directory / f"{i:04}.jpg").stat().st_size > 2000


# Correct integrated level on the AAC encode if the limiter was active.
def mux(gain=0):
    cmd = ["ffmpeg", "-nostdin", "-loglevel", "error", "-y"]
    if gain == 0:
        cmd += ["-framerate", str(fps), "-i", str(directory / "%04d.jpg")]
    else:
        cmd += ["-i", str(film)]
    cmd += ["-i", ".work/mix.wav", "-map", "0:v:0", "-map", "1:a:0"]
    if gain == 0:
        cmd += [
            "-vf",
            "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p",
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_primaries",
            "bt709",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "15",
        ]
    else:
        cmd += ["-c:v", "copy"]
    cmd += [
        "-af",
        f"volume={gain}dB",
        "-c:a",
        "aac",
        "-ar",
        "48000",
        "-b:a",
        "192k",
        "-t",
        str(duration),
        "-movflags",
        "+faststart",
        "-metadata",
        "title=あおり運転で 車を降りた男",
        ".work/mux.mp4",
    ]
    subprocess.run(cmd, check=True)
    Path(".work/mux.mp4").replace(film)


mux()


def measure():
    v, a = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", film]
        )
    )["streams"]
    assert (v["width"], v["height"], v["r_frame_rate"]) == (
        36 * fps,
        64 * fps,
        f"{fps}/1",
    )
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
    return v, a, silence, lufs, peak


v, a, silence, lufs, peak = measure()
if abs(lufs + 14) > 0.049 and peak - 14 - lufs < -1.25:
    mux(-14 - lufs)
    v, a, silence, lufs, peak = measure()
assert abs(lufs + 14) <= 0.1 and peak <= -1 and silence == 0, (lufs, peak, silence)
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

assert timing[-1]["end"] < shots[-3]["start"]
action_seconds = {
    shot["name"]: round(shot["end"] - shot["start"], 2)
    for shot in shots
    if not any(
        row["start"] < shot["end"] and row["end"] > shot["start"] for row in timing
    )
}
assert all(0.8 <= seconds <= 1.6 for seconds in action_seconds.values()), action_seconds
mouth = json.loads(Path(".work/mouth.json").read_text())
assert {int(k): v[0] for k, v in mouth.items()} == {
    i: row["who"]
    for row in timing
    for i in range(round(row["start"] * 100), round(row["end"] * 100))
}
for left, right in itertools.pairwise(timing):
    dt = round(right["start"] - left["end"], 3)
    if not any(left["end"] <= s["start"] and s["end"] <= right["start"] for s in shots):
        assert 0.1 <= dt <= 0.3, (left, right, dt)


def overlay(name, x, y):
    rgba = cv2.imread(".work/art/" + name + ".png", cv2.IMREAD_UNCHANGED)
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
talk = [overlay(f"talk{i:02}", 0, 450) for i in range(len(cards))]

inserts = {}
for j, result in enumerate(shots[-3:-1]):
    for fraction in [0.25, 0.6, 0.92]:
        at = result["start"] + (result["end"] - result["start"]) * fraction
        inserts[round(at * fps)] = [overlay("score" + str(j), 0, 697)]
signs = {
    "rear": ("rec", 46, 1637),
    "loop": ("rec", 46, 1637),
    "cutin": ("rec", 46, 1637),
    "rearreplay": ("rec", 46, 1637),
    "frontreplay": ("rec", 46, 1637),
    "foot": ("note", 162, 612),
    "report": ("tel", 53, 1489),
    "safe": ("tel", 53, 1489),
}
checks = {}
for s in shots:
    if s["name"] in signs:
        checks[round((s["start"] + s["end"]) * fps / 2)] = [overlay(*signs[s["name"]])]
fx = json.loads(Path(".work/sound.json").read_text())["events"]
assert [t for t, name in fx if name == "impact"] == [
    round(next(s["start"] for s in shots if s["name"] == "impact") + 0.70, 4)
]
pick = {}
for shot in shots:
    first, last = (
        int(np.ceil(shot["start"] * fps - 1e-8)),
        int(np.ceil(shot["end"] * fps - 1e-8)) - 1,
    )
    samples = {
        "rear": 3,
        "mirror": 4,
        "cutin": 8,
        "grade": 4,
        "exit": 6,
        "foot": 6,
        "approach": 5,
        "behind": 5,
        "empty": 6,
        "turn": 6,
        "step": 6,
        "crossing": 5,
        "impact": 8,
        "crease": 4,
        "loss": 5,
        "tears": 5,
    }.get(shot["name"], 3)
    for z in np.linspace(0, 1, samples):
        pick[round(first + z * (last - first))] = shot["name"]
cap = cv2.VideoCapture(str(film))
# Same picture window as the reference scan. Exclude phone UI and titles.
measurements = []
prev = None
detected = []

# Compare the replay to the decoded camera frame, excluding the new dialogue.
by_name = {s["name"]: s for s in shots}
sources = {}
for name, which, fraction in [
    ("rear", "rearreplay", 0.64),
    ("cutin", "frontreplay", 0.47),
]:
    s = by_name[name]
    sources[round(fps * (s["start"] + fraction * (s["end"] - s["start"])))] = which
originals = {}
replay_error = []
rec_ix, rec_ref = overlay("rec", 46, 1637)
rec_count = 0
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
    current = shots[np.searchsorted(cuts, i / fps, side="right") - 1]["name"]
    if i in sources:
        originals[sources[i]] = small[207:400].copy()
    if current.endswith("replay"):
        replay_error.append(
            float(cv2.absdiff(originals[current], small[207:400]).mean())
        )
    marked = np.abs(y[rec_ix] - rec_ref).mean() < 18
    assert marked == (
        current in ["rear", "loop", "cutin", "rearreplay", "frontreplay"]
    ), (i, current, marked)
    rec_count += int(marked)
    # Check the fully opaque display interval, not the changing border opacity.

    expected = [title] + [
        talk[j]
        for j, row in enumerate(timing)
        if (row["reveal"] or row["start"]) + 0.066 <= i / fps < row["end"] - 0.1
    ]
    expected.extend(inserts.get(i, []))
    expected.extend(checks.get(i, []))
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
expected_cuts = [int(np.ceil(at * fps - 1e-8)) for at in cuts[1:-1]]
print(
    "unexpected",
    set(detected) - set(expected_cuts),
    "missing",
    set(expected_cuts) - set(detected),
)

assert max(replay_error) < 6, max(replay_error)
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
dialogue = gaps[
    [
        not any(a["end"] <= s["start"] and s["end"] <= b["start"] for s in shots)
        for a, b in itertools.pairwise(timing)
    ]
]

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
    missedTransitions=sorted(set(expected_cuts) - set(detected)),
    extraTransitions=sorted(set(detected) - set(expected_cuts)),
)
result = {
    "picture": image_stats,
    "dashcamOverlayFrames": rec_count,
    "replayFrames": len(replay_error),
    "maxReplayMeanPixelError": round(max(replay_error), 4),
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
    "minDialogueGapSeconds": round(float(dialogue.min()), 3),
    "maxDialogueGapSeconds": round(float(dialogue.max()), 3),
    "shotsWithoutSpeechSeconds": action_seconds,
    "meanDialogueGapSeconds": round(float(dialogue.mean()), 4),
    "allGapsIncludingFoleySeconds": round(float(gaps.mean()), 4),
    "integratedLUFS": lufs,
    "truePeakDbTP": peak,
    "silenceCount45dB250ms": silence,
    "speechSeconds": round(sum(c["end"] - c["start"] for c in cards), 3),
    "stage": json.loads((directory / "stage.json").read_text()),
    "contactFrames": len(thumbs),
    "scoreCheckFrames": sorted(inserts),
    "indicatorChecks": sorted(checks),
    "checkedVoiceClips": len(corr),
    "minVoiceCorrelation": round(min(corr), 4),
    "maxMeanTextLumaError": round(float(worst), 3),
}
print(json.dumps(result, indent=2))
Path(mode + "_checks.json").write_text(json.dumps(result, indent=2) + "\n")

shutil.copy2(film, Path("/home/user/out/drive_manner") / film.name)
