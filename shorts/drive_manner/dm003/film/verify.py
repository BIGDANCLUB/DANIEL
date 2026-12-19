"""Decode the delivered file, check text timing, audio and stream properties."""

import itertools
import json
import re
import shutil
import subprocess
import sys
import wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

cv2.setNumThreads(2)
stage = sys.argv[1]
assert stage in ("preview", "final")
fps = 15 if stage == "preview" else 30
mode = f".work/{stage}_v4cast2"
filename = "dm003_" + ("preview_v4cast2" if fps == 15 else "v4cast2") + ".mp4"
film = Path(".work") / filename
shots = json.loads(Path("shots.json").read_text())
cuts = [s["start"] for s in shots] + [shots[-1]["end"]]
cards = json.loads(Path("captions.json").read_text())
timing = json.loads(Path("timing.json").read_text())
duration = cuts[-1]
count = round(duration * fps)
directory = Path(".work") / stage
for i in range(count):
    assert (directory / f"{i:04}.jpg").stat().st_size > 2000


sound = json.loads(Path(".work/sound.json").read_text())
subprocess.run(
    [
        "ffmpeg",
        "-nostdin",
        "-loglevel",
        "error",
        "-y",
        "-framerate",
        str(fps),
        "-i",
        str(directory / "%04d.jpg"),
        "-i",
        ".work/mix.wav",
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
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
        "-af",
        f"volume={sound['gainDb']}dB",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        "-metadata",
        "title=あおり運転で 車を降りた男",
        ".work/mux.mp4",
    ],
    check=True,
)
Path(".work/mux.mp4").replace(film)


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
source = Path("../audio")
lines = json.loads((source / "lines.json").read_text())
corr = []
voice_intervals = []
for line, take in zip(timing, lines, strict=True):
    assert line["n"] == take["n"].lstrip("0") and line["who"] == take["who"]
    start = round(24000 * line["start"])
    # Read the source again, independently of the intermediate mix and cache.
    lo, hi = line["trim"]
    with wave.open(str(source / take["file"])) as wav:
        wav.setpos(lo * 240)
        original = np.frombuffer(wav.readframes((hi - lo) * 240), "<i2")
    end = start + len(original)
    assert 0 <= round(24000 * line["end"]) - end < 240
    voice_intervals.append((line["start"], line["end"]))
    corr.append(float(np.corrcoef(pcm[start:end], original)[0, 1]))
assert min(corr) > 0.7, corr
first_voice, last_voice = voice_intervals[0][0], voice_intervals[-1][1]
assert 45 <= duration <= 55 and first_voice == 0.2
tail = float(v["duration"]) - last_voice
assert 0 <= tail <= 1.5
by_name = {s["name"]: s for s in shots}
by_line = {l["n"]: l for l in timing}
for key, n in [
    ("rear", "1"),
    ("signal", "6b"),
    ("lock", "8b"),
    ("impact", "13b"),
    ("question", "17b"),
    ("startle", "17c"),
    ("sink", "18"),
]:
    shot = by_name[key]
    assert shot["start"] <= by_line[n]["start"] < shot["end"]
assert by_line["6b"]["end"] <= by_name["signal"]["end"]
assert by_line["8b"]["end"] <= by_name["dial"]["end"]
assert by_name["tears"]["start"] < timing[-1]["end"] <= by_name["tears"]["end"]
action_seconds = {
    shot["name"]: round(shot["end"] - shot["start"], 2)
    for shot in shots
    if not any(
        row["start"] < shot["end"] and row["end"] > shot["start"] for row in timing
    )
}
assert all(
    0 < seconds <= (1.93 if name == "arrive" else 1.6)
    for name, seconds in action_seconds.items()
), action_seconds
mouth = json.loads(Path(".work/mouth.json").read_text())
assert {int(k): v[0] for k, v in mouth.items()} == {
    i: row["who"]
    for row in timing
    for i in range(round(row["start"] * 100), round(row["end"] * 100))
}


def is_dialogue(left, right):
    # The cry now carries into the phone cutaway. Only exempt gaps which
    # contain a cut to or from an intervening action.
    return not any(
        s["name"]
        in {
            "mirror",
            "grade",
            "neutral",
            "foot",
            "impact",
            "crease",
            "report",
            "arrive",
        }
        and (
            left["end"] <= s["start"] < right["start"]
            or left["end"] < s["end"] <= right["start"]
        )
        for s in shots
    )


for left, right in itertools.pairwise(timing):
    dt = round(right["start"] - left["end"], 3)
    if is_dialogue(left, right):
        assert 0.1 <= dt <= 0.3, (left, right, dt)


def overlay(name, x, y):
    rgba = cv2.imread(".work/art/" + name + ".png", cv2.IMREAD_UNCHANGED)
    h, w = rgba.shape[:2]
    if x is None:
        x = (1080 - w) // 2
    if name.startswith("score"):
        x, y = round((1080 - w) / 2), round(y - h / 2)
    patch = np.zeros((1920, 1080, 4), np.uint8)
    patch[y : y + h, x : x + w] = rgba
    thumb = cv2.resize(patch, (270, 480), interpolation=cv2.INTER_AREA)
    # Include the dark 239/255 note background to distinguish it from bright sky.
    mask = thumb[:, :, 3] >= (239 if name in {"neutral", "note", "hit"} else 254)
    luma = thumb[:, :, :3] @ np.array([0.0722, 0.7152, 0.2126])
    return np.where(mask), luma[mask].astype(float)


title = overlay("title", 0, 0)
# Compare all dialogue and note templates, even when no caption is scheduled.
# The headline, result cards, recorder and phone never count toward coverage.
templates = {
    c["art"]: overlay(
        c["art"],
        None,
        450 if c["art"].startswith("talk") else 1110 if c["art"] == "hit" else 612,
    )
    for c in cards
}
scores = {key: overlay(f"score{j}", 0, 225) for j, key in enumerate(["sink", "tears"])}
visible = []
card_frames = {key: 0 for key in templates}
signs = {
    "rear": ("rec", 46, 1637),
    "loop": ("rec", 46, 1637),
    "cutin": ("rec", 46, 1637),
    "rearreplay": ("rec", 46, 1637),
    "frontreplay": ("rec", 46, 1637),
    "report": ("tel", 53, 1489),
    "safe": ("tel", 53, 1489),
}
checks = {}
for s in shots:
    if s["name"] in signs:
        checks[round((s["start"] + s["end"]) * fps / 2)] = [overlay(*signs[s["name"]])]
positions = json.loads((directory / "stage.json").read_text())
assert positions["count"] == count and positions["fps"] == fps
assert positions["minase"]["restFrames"] > 0
assert 0 < positions["minase"]["wideFrames"] <= fps / 2
for n in ("12", "16", "17c", "18"):
    left, right = [c for c in cards if c["n"] == n]
    assert left["end"] == right["start"]
    assert left["start"] == by_line[n]["start"] and right["end"] >= by_line[n]["end"]
    if n == "18":
        assert [left["start"], right["start"]] == [by_name[k]["start"] for k in scores]
assert positions["firstContactSec"] == by_line["13b"]["start"]
contact = round(positions["firstContactSec"] * fps)
assert positions["firstContactSec"] == contact / fps
assert [c["start"] for c in cards if c["art"] == "talk13b"] == [contact / fps]
run = positions["chase"]
assert run["stoppedAt"] < positions["firstContactSec"] < by_name["impact"]["end"]
assert contact - round(run["stoppedAt"] * fps) == round(0.60 * fps)
assert 3.8 <= run["frames"] / fps <= 4.5
fx = sound["events"]
assert by_line["13b"]["end"] <= by_name["report"]["start"]
assert (
    next(c["end"] for c in cards if c["art"] == "talk13b") <= by_name["report"]["start"]
)
assert [t for t, name in fx if name == "impact"] == [by_line["13b"]["start"]]
assert [c["start"] for c in cards if c["art"] == "hit"] == [
    t for t, name in fx if name == "impact"
]
steps = [t for t, name in fx if name == "step" and t >= by_name["chase"]["start"]]
assert len(steps) == run["landings"] and abs(steps[-1] - run["stoppedAt"]) < 1 / fps
assert [t for t, name in fx if name == "siren"] == [by_name["arrive"]["start"]]
assert [c["start"] for c in cards if c["n"] == "17b"] == [
    by_name[k]["start"] for k in ("question", "officer")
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
        "brake": 8,
        "chase": 25,
        "impact": 15,
        "crease": 4,
        "loss": 5,
        "arrive": 7,
        "question": 4,
        "officer": 6,
        "startle": 6,
        "tears": 5,
    }.get(shot["name"], 3)
    for z in np.linspace(0, 1, samples):
        pick[round(first + z * (last - first))] = shot["name"]
# Include the exact first frame of every card, in addition to shot boundaries.
for c in cards:
    pick[int(np.ceil(c["start"] * fps - 1e-8))] = c["art"]
for i in (contact - 1, contact, contact + 1):
    pick[i] = "impact"
cap = cv2.VideoCapture(str(film))
# Same picture window as the reference scan. Exclude phone UI and titles.
measurements = []
prev = None
detected = []

# Compare the replay to the decoded camera frame, excluding the new dialogue.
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
footprints = []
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
    matches = [
        key for key, (ix, ref) in templates.items() if np.abs(y[ix] - ref).mean() < 16
    ]
    scheduled = [c["art"] for c in cards if c["start"] <= i / fps < c["end"]]
    assert matches == scheduled, (
        i,
        current,
        matches,
        scheduled,
        {
            k: round(np.abs(y[ix] - ref).mean(), 2)
            for k, (ix, ref) in templates.items()
            if k in scheduled
        },
    )
    visible.append(bool(matches))
    for key in matches:
        card_frames[key] += 1
    expected = [scores.get(current, title)] + [templates[key] for key in matches]
    expected.extend(checks.get(i, []))
    for ix, ref in expected:
        worst = max(worst, np.abs(y[ix] - ref).mean())
    min_std = min(min_std, y[171:370].std())
    if current in ("chase", "impact"):
        # All frames in order, including the frames between the wide samples.
        scale = rgb.shape[1] / 1080
        x = round((424 if current == "chase" else 315) * scale)
        feet = rgb[round(1248 * scale) :, x : x + round(648 * scale)]
        feet = cv2.resize(feet, (162, 168), interpolation=cv2.INTER_AREA)
        footprints.append((Image.fromarray(feet[:, :, ::-1]), i))
    if i in pick:
        image = Image.fromarray(small[:, :, ::-1]).resize(
            (216, 384), Image.Resampling.LANCZOS
        )
        thumbs.append((image, i))
assert not cap.read()[0]
cap.release()


def blank_spans(present, times):
    # Half-open intervals, with the last sample capped at the end of the file.
    starts, ends = (
        np.flatnonzero(np.diff(np.r_[True, present, True].astype(int)) == edge)
        for edge in (-1, 1)
    )
    return [
        [round(float(times[a]), 4), round(float(times[b]), 4)]
        for a, b in zip(starts, ends, strict=True)
    ]


step = np.arange(0, duration, 0.1)
sampled = np.array(visible)[np.floor(step * fps + 1e-8).astype(int)]
gaps_100ms = blank_spans(sampled, np.r_[step, duration])
gaps_frames = blank_spans(visible, np.arange(count + 1) / fps)
first_caption = np.argmax(visible) / fps
loop_gap = (np.argmax(visible[::-1]) + np.argmax(visible)) / fps


def longest(gaps):
    return round(max(b - a for a, b in gaps), 4)


max_talk = max(n for key, n in card_frames.items() if key.startswith("talk")) / fps
assert first_caption == first_voice and 0 < min(card_frames.values())
assert max(card_frames.values()) / fps <= 2.5
assert max(longest(gaps_100ms), longest(gaps_frames), loop_gap) <= 1.2
expected_cuts = [int(np.ceil(at * fps - 1e-8)) for at in cuts[1:-1]]
print(
    "unexpected",
    set(detected) - set(expected_cuts),
    "missing",
    set(expected_cuts) - set(detected),
)

if stage == "final":
    assert detected == expected_cuts, (detected, expected_cuts)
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
assert len(footprints) == run["frames"]
sheet = Image.new("RGB", (9 * 162, 189 * ((len(footprints) + 8) // 9)), "#101821")
pen = ImageDraw.Draw(sheet)
for j, (image, i) in enumerate(footprints):
    x, y = j % 9 * 162, j // 9 * 189
    sheet.paste(image, (x, y + 21))
    pen.text((x + 7, y + 1), f"{i:04}   {i / fps:05.2f} s", font=font, fill="#94d7e5")
sheet.save(f"{mode}_contact_feet.jpg", quality=94)
gaps = np.array([b["start"] - a["end"] for a, b in itertools.pairwise(timing)])
dialogue = gaps[[is_dialogue(a, b) for a, b in itertools.pairwise(timing)]]

values = np.array(measurements)
motion = values[:, 0][values[:, 0] < 14]
image_stats = dict(
    zip(
        ["luma", "contrast", "saturation", "above249", "below6", "laplacianStd"],
        values[:, 1:].mean(axis=0).round(5).tolist(),
        strict=True,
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
    "dialogueCards": sum(c["art"].startswith("talk") for c in cards),
    "noteCards": sum(not c["art"].startswith("talk") for c in cards),
    "captionCheck": {
        "firstSec": float(first_caption),
        "gapAcrossLoopSec": round(float(loop_gap), 4),
        "sampleCount100ms": len(step),
        "maxGapSec100ms": longest(gaps_100ms),
        "gaps100ms": gaps_100ms,
        "maxGapSecAllFrames": longest(gaps_frames),
        "gapsAllFrames": gaps_frames,
        "maxDialogueCardSec": round(max_talk, 4),
        "framesPerCard": card_frames,
    },
    "firstVoiceStartSec": first_voice,
    "lastVoiceEndSec": last_voice,
    "tailSec": round(tail, 4),
    "meanShotSeconds": round(duration / len(shots), 4),
    "dialogueGaps": len(dialogue),
    "minDialogueGapSeconds": round(float(dialogue.min()), 3),
    "maxDialogueGapSeconds": round(float(dialogue.max()), 3),
    "shotsWithoutSpeechSeconds": action_seconds,
    "meanDialogueGapSeconds": round(float(dialogue.mean()), 4),
    "allGapsIncludingFoleySeconds": round(float(gaps.mean()), 4),
    "kanamoriVoiceClips": sum(l["who"] == "kanamori" for l in timing),
    "integratedLUFS": lufs,
    "truePeakDbTP": peak,
    "silenceCount45dB250ms": silence,
    "speechSeconds": round(sum(c["end"] - c["start"] for c in timing), 3),
    "stage": positions,
    "contactFrames": len(thumbs),
    "footContactFrames": len(footprints),
    "scoreIntervals": [[by_name[key]["start"], by_name[key]["end"]] for key in scores],
    "indicatorChecks": sorted(checks),
    "checkedVoiceClips": len(corr),
    "minVoiceCorrelation": round(min(corr), 4),
    "sourceWavCorrelation": {
        l["n"]: round(c, 4) for l, c in zip(timing, corr, strict=True)
    },
    "maxMeanTextLumaError": round(float(worst), 3),
}
print(json.dumps(result, indent=2))
checks_file = Path(
    "final_v4cast2_checks.json" if stage == "final" else mode + "_checks.json"
)
checks_file.write_text(json.dumps(result, indent=2) + "\n")

shutil.copy2(film, Path("/home/user/out/drive_manner") / film.name)
