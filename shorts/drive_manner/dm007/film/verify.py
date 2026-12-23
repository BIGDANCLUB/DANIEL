"""Decode the delivered file, check text timing, audio and stream properties."""

import filecmp
import itertools
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

cv2.setNumThreads(2)
stage = sys.argv[1]
assert stage in ("preview", "final")
fps = 15 if stage == "preview" else 30
filename = "dm007_" + ("preview" if fps == 15 else "draft1") + ".mp4"
film = Path(".work") / stage / filename
shots = json.loads(Path("shots.json").read_text())
cuts = [s["start"] for s in shots] + [shots[-1]["end"]]
cards = json.loads(Path("captions.json").read_text())
timing = json.loads(Path("timing.json").read_text())
duration = cuts[-1]
count = round(duration * fps)
directory = Path(".work") / stage
directory.mkdir(exist_ok=True)
out = Path("/home/user/out/drive_manner") / filename
out.parent.mkdir(parents=True, exist_ok=True)
check_only = "--check-only" in sys.argv
if check_only:
    film = out
else:
    for i in range(count):
        assert (directory / f"{i:04}.jpg").stat().st_size > 2000


sound = json.loads(Path(".work/sound.json").read_text())
if not check_only:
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
            "title=出口の列に 並ばない男",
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
assert len(lines) == len(timing) == 26
by_id = {row["n"].lstrip("0"): row for row in lines}
assert max(row["end"] - row["start"] for row in timing) <= 2.5
corr = []
for line in timing:
    take = by_id[line["n"]]
    assert all(take[k] == line[k] for k in ("file", "text", "who"))
    data = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(source / take["file"]),
            "-ac",
            "1",
            "-ar",
            "24000",
            "-f",
            "s16le",
            "-",
        ]
    )
    lo, hi = line["trim10ms"]
    original = np.frombuffer(data, "<i2")[240 * lo : 240 * hi]
    start = round(line["start"] * 24000)
    r = float(np.corrcoef(pcm[start : start + len(original)], original)[0, 1])
    corr.append(r)
    # Three overlapping takes share the mix at #12.
    assert r > (0.27 if line["group"] == "12" else 0.70), (line["n"], r)
first_voice, last_voice = timing[0]["start"], timing[-1]["end"]


def overlay(name, x, y):
    rgba = cv2.imread(".work/art/" + name + ".png", cv2.IMREAD_UNCHANGED)
    h, w = rgba.shape[:2]
    if x is None:
        x = (1080 - w + 1) // 2
    if name == "result":
        x, y = (1080 - w + 1) // 2, (450 - h + 1) // 2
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
    "本線で停車",
    "出口を通過",
    "次の出口まで12km",
]
assert cards[-1]["caption"] == "並ばず出口を通過 → 次の出口まで12km"
groups = {}
for line in timing:
    n = line["group"]
    assert [
        c["caption"].replace("／", "")
        for c in cards
        if c["n"] == n and c["art"].startswith("talk")
    ] == [line["text"]]
    groups[n] = (
        groups.get(n, (line["start"], 0))[0],
        max(groups.get(n, (0, 0))[1], line["end"]),
    )
gaps = [
    round(groups[b][0] - groups[a][1], 3)
    for a, b in itertools.pairwise(groups)
    if b not in ("14", "20")
]
assert len(gaps) == 21 and min(gaps) >= 0.10 and max(gaps) <= 0.15
assert all(a["end"] == b["start"] for a, b in itertools.pairwise(shots))
boundaries = np.ceil(np.array(cuts) * fps - 1e-7).astype(int)
lengths = np.diff(boundaries)
assert min(lengths) > 0 and max(lengths) < fps * 2
assert 0.75 <= duration / len(shots) <= 0.85


def yloc(c):
    if c["art"].startswith("note"):
        return 549 if c["n"] == "21" else 1634
    return 1448


templates = {c["art"]: overlay(c["art"], None, yloc(c)) for c in cards}
title = overlay("title", 0, 0)
pick = set()
overview = set()
for k, c in enumerate(shots):
    a, b = map(int, boundaries[k : k + 2])
    pick.update([a, b - 1])
    pick.update(range(a, b, max(1, round(fps * 0.21))))
    # Inspect each cut at mid-action, each solo reaction on the last closed frame too.
    f = {
        "flashA": 0.92,
        "mirror": 0.23,
        "squint": 0.28,
        "relief": 0.83,
        "rage": 0.25,
        "temper": 0.75,
        "warning": 0.68,
        "frantic": 0.27,
        "minase": 0.65,
        "despair": 0.73,
    }.get(c["name"], 0.50)
    overview.add(int(a + (b - a) * f))
    if c["n"] in ["8", "9", "10", "12", "14", "17"]:
        pick.update(range(a, b, max(1, fps // 12)))
pick.update(overview)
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

order = ["kanamori", "minase", "mob1", "mob2", "mob3"]
mouth_counts = dict.fromkeys(order, 0)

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

    errors = {k: float(abs(y[ix] - ref).mean()) for k, (ix, ref) in templates.items()}
    matched = [k for k, e in errors.items() if e < 18]
    scheduled = [c["art"] for c in cards if c["start"] <= t < c["end"]]
    # Identical "はぁ？" bitmaps at cuts 8, 9, 10 and 12 have one appearance.
    same = {"talk8", "talk9", "talk10", "talk12"}
    if same.intersection(matched):
        assert same.issubset(matched) and len(same.intersection(scheduled)) == 1, (
            i,
            matched,
            scheduled,
        )
        matched = [k for k in matched if k not in same or k in scheduled]
    if not check_only:
        meta = json.loads((directory / f"{i:04}.jpg.json").read_text())
        assert meta["cut"] == active["name"] and meta["i"] == i
        assert [x[0] for x in meta["active"]] == scheduled
        for speaker, weight in zip(order, meta["weights"], strict=True):
            if weight > 0:
                assert any(
                    v["who"] == speaker and v["start"] <= t < v["end"] for v in timing
                ), (speaker, t, weight)
                mouth_counts[speaker] += 1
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
    show = "result" in matched
    result_frames += int(show)
    if not show:
        layers.append(title)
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
prefix = Path(stage)
sheet_path = Path("final" if stage == "final" else ".work/preview")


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
    contact_sheet(thumbs[i : i + 20], f"{sheet_path}_contact{i // 20 + 1:02}.jpg")
cuts_only = [cell for cell in thumbs if cell[0] in overview]
assert len(cuts_only) == len(shots)
contact_sheet(cuts_only, f"{sheet_path}_contact_all.jpg")
audit = json.loads(Path("stage_checks.json").read_text())
assert audit["collisions"] == 0 and min(audit["minimumClearances"].values()) > 0
assert all(
    s["belt"] and s["source"].endswith(".vrm") for s in audit["seating"].values()
)
assert audit["pulses"] == dict.fromkeys("ABCDEFG", 1)
if check_only:
    mouth_counts = json.loads(Path(f"{prefix}_checks.json").read_text())[
        "speakingFrames"
    ]
else:
    assert min(mouth_counts.values()) > 0
assert result_frames / fps <= 2.5
assert not duplicates, duplicates
summary = {
    "duration": float(v["duration"]),
    "speakingFrames": mouth_counts,
    "placeholder21Matches18": (source / by_id["21"]["file"]).read_bytes()
    == (source / by_id["18"]["file"]).read_bytes(),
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

# A repeat check of the same master should not need another full-size copy.
if not out.is_file() or not filecmp.cmp(film, out, shallow=False):
    shutil.copyfile(film, out.with_suffix(".mp4.part"))
    out.with_suffix(".mp4.part").replace(out)
print(out, {k: v for k, v in summary.items() if k not in ["stage", "cardFrames"]})
