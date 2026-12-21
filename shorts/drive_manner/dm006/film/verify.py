"""Decode the delivered file, check text timing, audio and stream properties."""

import filecmp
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
filename = "dm006_" + ("preview" if fps == 15 else "draft1") + ".mp4"
film = Path(".work") / stage / filename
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
if "--check-only" not in sys.argv:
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
            "title=あおって止めて 逆ギレする女",
            directory / "mux.mp4",
        ],
        check=True,
    )
    (directory / "mux.mp4").replace(film)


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
# loudnorm measures the PCM before limiting and AAC. Correct any small
# remaining offset on the encoded track, always encoding from the master.
gain = sound["gainDb"]
# The meter rounds to tenths. If a correction overshoots, halve the
# adjustment when changing direction instead of bouncing between readings.
step = 1.0
last_error = 0
for _ in range(4):
    error = -14 - lufs
    if "--check-only" in sys.argv or not 0 < abs(error) <= 0.5:
        break
    if error * last_error < 0:
        step *= 0.5
    last_error = error
    gain = round(gain + step * error, 2)
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-loglevel",
            "error",
            "-y",
            "-i",
            film,
            "-i",
            ".work/mix.wav",
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-af",
            f"volume={gain:.2f}dB",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            directory / "mux.mp4",
        ],
        check=True,
    )
    (directory / "mux.mp4").replace(film)
    v, a, silence, lufs, peak = measure()
assert lufs == -14 and peak <= -1 and silence == 0, (lufs, peak, silence)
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
assert len(lines) == 25
by_id = {row["n"]: row for row in timing}
assert by_id["6"]["trim"] == [0, 167] and by_id["6"]["text"] == "きゃーっ！！"
assert by_id["20b"]["who"] == "husband" and by_id["20c"]["who"] == "kirara"
assert max(row["end"] - row["start"] for row in timing) <= 2.5
corr = []
voice_intervals = []
for line, take in zip(timing, lines, strict=True):
    assert str(line["n"]) == take["n"].lstrip("0") and line["who"] == take["who"]
    start = round(24000 * line["start"])
    # Read the source again, independently of the intermediate mix and cache.
    lo, hi = line["trim"]
    assert line["file"] == take["file"] and line["text"] == take["text"]
    with wave.open(str(source / take["file"])) as wav:
        wav.setpos(lo * 240)
        original = np.frombuffer(wav.readframes((hi - lo) * 240), "<i2")
    end = start + len(original)
    assert 0 <= round(24000 * line["end"]) - end < 240
    voice_intervals.append((line["start"], line["end"]))
    corr.append(float(np.corrcoef(pcm[start:end], original)[0, 1]))
assert min(corr) > 0.7, corr
first_voice, last_voice = voice_intervals[0][0], voice_intervals[-1][1]


def overlay(name, x, y):
    rgba = cv2.imread(".work/art/" + name + ".png", cv2.IMREAD_UNCHANGED)
    h, w = rgba.shape[:2]
    if x is None:
        x = (1080 - w) // 2
    if name == "result":
        x, y = round((1080 - w) / 2), round(y - h / 2)
    patch = np.zeros((1920, 1080, 4), np.uint8)
    patch[y : y + h, x : x + w] = rgba
    thumb = cv2.resize(patch, (270, 480), interpolation=cv2.INTER_AREA)
    # Include the dark 239/255 note background to distinguish it from bright sky.
    mask = thumb[:, :, 3] >= (239 if name.startswith("note") else 254)
    luma = thumb[:, :, :3] @ np.array([0.0722, 0.7152, 0.2126])
    return np.where(mask), luma[mask].astype(float)


assert 50 <= duration <= 59 and first_voice == 0.2
tail = float(v["duration"]) - last_voice
assert 0 <= tail <= 1.5
result_start = cards[-1]["start"]
assert timing[-1]["start"] == result_start < last_voice <= cards[-1]["end"] <= cuts[-2]
assert [c["caption"] for c in cards if c["art"].startswith("note")] == [
    "車間を詰めてくる",
    "前に入って急停止",
    "ドラレコ 前後で録画中",
    "警察官が到着",
    "後ろの記録",
    "前の記録",
]
for line in timing:
    assert (
        "".join(c["caption"].replace("／", "") for c in cards if c["n"] == line["n"])
        == line["text"]
    )
gaps = [
    round(b["start"] - a["end"], 3)
    for a, b in itertools.pairwise(timing)
    if b["n"] not in ["4", "6", "14a", "18a"]
]
assert len(gaps) == 20 and 0.1 <= min(gaps) <= max(gaps) <= 0.15
assert all(a["end"] == b["start"] for a, b in itertools.pairwise(shots))
boundaries = np.ceil(np.array(cuts) * fps - 1e-7).astype(int)
lengths = np.diff(boundaries)
assert min(lengths) > 0 and max(lengths) < fps * 2
assert 0.75 <= duration / len(shots) <= 0.85


def yloc(c):
    return (
        1448
        if c["art"].startswith("talk")
        else (1650 if c["n"] in ["3", "5"] else 1480)
    )


templates = {c["art"]: overlay(c["art"], None, yloc(c)) for c in cards}
reaction = overlay("talk22b", None, 1006)
title = overlay("title", 0, 0)
result = overlay("result", 0, 225)
pick = set(range(0, count, round(fps * 0.36)))
fractions = {
    "brake": 0.94,
    "signal": 0.42,
    "flash": 0.31,
    "dazzle": 0.22,
    "flinch": 0.62,
    "bow": 0.55,
    "lower": 0.62,
    "plead": 0.56,
    "snap": 0.79,
    "shut": 0.76,
    "rearRecord": 0.67,
    "frontRecord": 0.88,
    "fold": 0.92,
    "interrupt": 0.4,
    "blame": 0.73,
    "look": 0.78,
    "exit": 0.69,
    "mirror": 0.84,
    "gap": 0.92,
    "pass": 0.92,
    "merge": 0.57,
    "nod": 0.47,
    "lock": 0.82,
    "me": 0.67,
    "impatient": 0.77,
}
overview = set()
for s in shots:
    frame = round(
        (s["start"] + fractions.get(s["name"], 0.49) * (s["end"] - s["start"])) * fps
    )
    overview.add(frame)
    pick.add(frame)
for s in shots:
    a, b = [int(np.ceil(s[key] * fps - 1e-7)) for key in ("start", "end")]
    pick.update([a, b - 1])
    if s["name"] in [
        "signal",
        "yieldLeft",
        "flash",
        "dazzle",
        "crowd",
        "dive",
        "flinch",
        "bow",
        "lower",
        "plead",
        "snap",
        "shut",
        "rearClose",
        "frontClose",
        "merge",
        "pass",
        "glare",
        "exit",
        "brake",
        "gap",
        "round",
        "lock",
        "call",
        "frontRecord",
        "rearRecord",
        "look",
        "wide",
        "point",
        "freeze",
        "finger",
        "accuse",
        "pane",
        "fold",
        "snub",
        "park",
    ]:
        pick.update(range(a, b, round(fps * 0.15)))
for s in shots:
    if s["name"] in ["flinch", "dazzle", "shut"]:
        pick.update(range(int(s["start"] * fps), int(s["end"] * fps) + 1))
pick.update([count - 1, round(fps * 0.2), round(fps * cards[-1]["start"]) + 1])
# The encoded stream must contain one and only one presentation
# timestamp per frame, even after the source render was resumed.
packets = json.loads(
    subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "packet=pts_time",
            "-of",
            "json",
            film,
        ]
    )
)["packets"]
pts = sorted(float(x["pts_time"]) for x in packets)
assert len(pts) == count and all(abs(t - i / fps) < 1e-6 for i, t in enumerate(pts))
prev = None
duplicates = []
cap = cv2.VideoCapture(str(film))
visible = []
# Check the action area independently of caption and title changes.
crossings = set(boundaries[1:-1])
cut_deltas = []
last_action = None
result_frames = 0
shown = {k: 0 for k in templates}
thumbs = []

regular = templates["talk22b"]
worst = 0.0
for i in range(count):
    ok, bgr = cap.read()
    assert ok, i
    if prev is not None and np.array_equal(bgr, prev):
        duplicates.append(i)
    prev = bgr
    t = i / fps
    small = cv2.resize(bgr, (270, 480), interpolation=cv2.INTER_AREA)
    y = small @ np.array([0.0722, 0.7152, 0.2126])
    assert y[196:400].std() > 8, i
    action = y[120:355]
    if i in crossings:
        cut_deltas.append(float(abs(action - last_action).mean()))
    last_action = action
    active = shots[np.searchsorted(cuts, t, side="right") - 1]
    templates["talk22b"] = reaction if active["name"] == "look" else regular
    errors = {k: float(abs(y[ix] - ref).mean()) for k, (ix, ref) in templates.items()}
    matched = [k for k, e in errors.items() if e < 18]
    scheduled = [c["art"] for c in cards if c["start"] <= t < c["end"]]
    assert matched == scheduled, (
        i,
        matched,
        scheduled,
        sorted(errors.items(), key=lambda p: p[1])[:3],
    )
    visible.append(bool(matched))
    for k in matched:
        shown[k] += 1
    layers = [templates[k] for k in matched]
    show = result_start <= t < cuts[-2]
    result_frames += int(show)
    layers.append(result if show else title)
    for ix, ref in layers:
        err = float(abs(y[ix] - ref).mean())
        assert err < 18, (i, err)
        worst = max(worst, err)
    if i in pick:
        thumbs.append((i, active["n"], Image.fromarray(small[:, :, ::-1])))
assert len(cut_deltas) == len(shots) - 1 and min(cut_deltas) > 3, cut_deltas
assert not cap.read()[0]
cap.release()
blank = [
    sum(1 for _ in seq) for present, seq in itertools.groupby(visible) if not present
]
wrap = visible.index(True) + visible[::-1].index(True)
assert visible.index(True) / fps == first_voice
assert max(max(blank), wrap) / fps <= 1.2
assert min(shown.values()) > 0 and max(shown.values()) / fps <= 2.5
font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", 15)
prefix = Path("final" if stage == "final" else ".work/preview")


def contact_sheet(page, path, columns=5):
    sheet = Image.new(
        "RGB", (columns * 274, ((len(page) + columns - 1) // columns) * 509), "#18212c"
    )
    draw = ImageDraw.Draw(sheet)
    for j, (f, n, im) in enumerate(page):
        x = 2 + 274 * (j % columns)
        y = 509 * (j // columns)
        draw.text(
            (x + 4, y),
            f"#{str(n).zfill(2)}     {f / fps:05.2f} s      F {f:04}",
            fill="#f3d154",
            font=font,
        )
        sheet.paste(im, (x, y + 26))
    sheet.save(path, quality=89, optimize=True)


for i in range(0, len(thumbs), 20):
    contact_sheet(thumbs[i : i + 20], f"{prefix}_contact{i // 20 + 1:02}.jpg")
cuts_only = [cell for cell in thumbs if cell[0] in overview]
assert len(cuts_only) == len(shots)
contact_sheet(cuts_only, f"{prefix}_contact_all.jpg")
audit = json.loads((directory / "stage.json").read_text())
assert (audit["fps"], audit["count"]) == (fps, count)
assert audit["minimumGapM"] > 0.65 and audit["stopGapM"] > 0.9
assert audit["passCount"] == 1 and audit["flash"] and min(audit["talk"]) > 0
assert result_frames / fps <= 2.5
assert not duplicates, duplicates
summary = {
    "duration": duration,
    "frames": count,
    "fps": fps,
    "width": v["width"],
    "height": v["height"],
    "cuts": len(shots),
    "meanCutSec": round(duration / len(shots), 4),
    "longestCutSec": round(float(max(lengths)) / fps, 4),
    "shortestCutSec": round(float(min(lengths)) / fps, 4),
    "cutChanges": len(cut_deltas),
    "minCutLumaChange": round(min(cut_deltas), 2),
    "firstVoice": first_voice,
    "firstSubtitle": visible.index(True) / fps,
    "maxBlankSec": max(blank) / fps,
    "wrapGapSec": wrap / fps,
    "longestCardSec": max(shown.values()) / fps,
    "longestTalkSec": max(v for k, v in shown.items() if k.startswith("talk")) / fps,
    "voiceEnd": last_voice,
    "tailSec": round(tail, 3),
    "loopShotSec": np.ceil(cuts[-2] * fps) / fps,
    "dialogueGapsSec": gaps,
    "LUFS": lufs,
    "truePeakDbTP": peak,
    "silenceCount45dB250ms": silence,
    "cardFrames": shown,
    "captionMaxMeanError": round(worst, 2),
    "waveCorrelations": [round(v, 4) for v in corr],
    "resultFrames": result_frames,
    "resultStart": result_start,
    "resultFirstFrameSec": round(float(np.ceil(result_start * fps)) / fps, 4),
    "loopFromVoiceEnd": round(np.ceil(cuts[-2] * fps) / fps - last_voice, 3),
    "stage": audit,
    "contactFrames": len(thumbs),
    "checkedVideoTimestamps": len(pts),
    "consecutiveDuplicateFrames": duplicates,
}
Path(f"{prefix}_checks.json").write_text(
    json.dumps(summary, ensure_ascii=False, indent=2) + "\n"
)
out = Path("/home/user/out/drive_manner") / filename
# A repeat check of the same master should not need another full-size copy.
if not out.is_file() or not filecmp.cmp(film, out, shallow=False):
    shutil.copyfile(film, out.with_suffix(".mp4.part"))
    out.with_suffix(".mp4.part").replace(out)
print(out, {k: v for k, v in summary.items() if k not in ["stage", "cardFrames"]})
