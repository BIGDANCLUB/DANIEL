"""DH-001 v4 delivery checks and additional contact sheets from the decoded 1080p stream."""

import argparse
import hashlib
import json
import subprocess
from math import ceil
import wave

import numpy as np
from PIL import Image, ImageDraw
from captions import check
from compose import decorate, WORDS
from edit import TIMING, START, cue
from film import kennel, WORK, OUT, HERE, DURATION
from mix import FINAL
from script import LINES, words

FPS = 30
COUNT = round(DURATION * FPS)
CONTACT = FINAL / "contact30.json"


def integrity():
    old = FINAL / "v3"
    for line in (old / "video.sha256").read_text().splitlines():
        sha, name = line.split()
        p = OUT / name.split("/")[-1].replace("DH-001", "DH-001_v3")
        assert hashlib.sha256(p.read_bytes()).hexdigest() == sha
    oldtime = json.loads((old / "timing.json").read_text())
    assert TIMING["lines"][7:69] == oldtime["lines"][7:69]
    assert [r["text"] for r in TIMING["lines"]] == [l["text"] for l in LINES]
    assert [w["word"] for w in WORDS] == words(" ".join(l["text"] for l in LINES))
    assert 165 <= DURATION <= 177
    for f, meta in [(old / "Orus.wav", oldtime), (WORK / "voice/Orus.wav", TIMING)]:
        assert hashlib.sha256(f.read_bytes()).hexdigest() == meta["sha256"]
    with wave.open(str(old / "Orus.wav")) as a, wave.open(
        str(WORK / "voice/Orus.wav")
    ) as b:
        for f in a, b:
            f.setpos(447360)
        assert a.readframes(4020240 - 447360) == b.readframes(4020240 - 447360)
    desc = (HERE / "DESCRIPTION.md").read_text().splitlines()
    previous = (old / "DESCRIPTION.md").read_text().splitlines()
    assert [
        i for i, (a, b) in enumerate(zip(desc, previous, strict=True)) if a != b
    ] == [13]
    for i in range(COUNT):
        sec = i / FPS
        c, _ = kennel(cue(sec))
        if sec < START["flap"]:
            assert c.flap is None
        if sec < START["offset"]:
            assert c.entry == c.divider == 0
        if START["reach"] <= sec < START["ready"]:
            assert c.lining and c.vent
        if sec < START["box"] or sec >= START["loop"]:
            assert c.saw == 0
    print(
        "v3 checksums, narration, script, description and assembly order OK", flush=True
    )


def text_test(rows, contact):
    """Peak caption bounds vs. the projected mesh, including both ears."""
    problems = []
    for (i, labels), r in zip(rows, contact, strict=True):
        assert abs(r["time"] - i / 30) < 1e-6
        occupied = []
        if "head_box" in r:
            occupied.append(("head", r["head_box"]))
        for label in labels:
            issues = check(label["peak"], occupied)
            if issues:
                problems.append(
                    (i, label["text"], issues, label["peak"], occupied.copy())
                )
            occupied.append((label["text"], label["peak"]))
    return problems


def layout():
    # Preflight independent of paint and encoding. Bounds are always in delivery pixels.
    im = Image.new("RGB", (135, 240))
    result = [[i, decorate(im, i / FPS, FPS)] for i in range(COUNT)]
    (FINAL / "preflight.json").write_text(json.dumps(result))
    return result


def geometry(rows, partial=False):
    if partial:
        cache = max(
            (FINAL / "contact").glob("*/30_*.json"), key=lambda f: f.stat().st_mtime
        ).parent
        contacts = [
            r
            for file in sorted(cache.glob("30_*.json"))
            for r in json.loads(file.read_text())
        ]
        rows = [rows[round(r["time"] * 30)] for r in contacts]
    else:
        contacts = json.loads(CONTACT.read_text())
        assert len(contacts) == len(rows) == COUNT
    issues = text_test(rows, contacts)
    print(
        len(rows),
        "frames",
        len(issues),
        "collisions",
        [(i, txt, errors) for i, txt, errors, _, _ in issues[:4]],
    )
    (FINAL / ("overlaps_partial.json" if partial else "overlaps.json")).write_text(
        json.dumps(issues)
    )
    if not partial:
        assert not issues


def decoded(path, ids):
    # Read the delivered frames in presentation order and keep only the requested samples.
    filt = "select=" + "+".join(f"eq(n\\,{i})" for i in sorted(ids))
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-threads",
        "2",
        "-i",
        str(path),
        "-vf",
        filt,
        "-fps_mode",
        "passthrough",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-",
    ]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for i in sorted(ids):
            frame = Image.frombytes(
                "RGB", (1080, 1920), proc.stdout.read(1080 * 1920 * 3)
            )
            yield i, frame
        assert not proc.stdout.read(1)
        assert proc.wait() == 0


def sheets():
    contacts = json.loads(CONTACT.read_text())
    first = [round(i * FPS / 4) for i in range(33)]
    loop = [COUNT + round(i * FPS / 4) for i in range(-16, 0)] + first[:9]
    profile = [
        3.26,
        3.54,
        3.83,
        6.9,
        13.58,
        42.76,
        48.76,
        52.73,
        55.8,
        57.59,
        61.15,
        70.61,
        77.41,
        82.64,
        108.8,
        124.76,
        139.96,
        141.27,
        142.39,
        144.7,
        147.31,
        150.90,
        154.94,
        167.02,
    ]
    side = [round(t * FPS) for t in profile]
    panels = [
        ("opening", first, 6, 234, 416),
        ("loop", loop, 5, 234, 416),
        ("side", side, 4, 368, 342),
    ]
    images = {}
    for name, ids, n, w, h in panels:
        images[name] = Image.new(
            "RGB", (n * (w + 2), ceil(len(ids) / n) * (h + 29)), "#182237"
        )
    for i, frame in decoded(OUT / "DH-001.mp4", set(first + loop + side)):
        for name, ids, n, w, h in panels:
            if i not in ids:
                continue
            pic = frame
            if name == "side":
                l, t, r, b = contacts[i]["head_box"]
                span = min(1080, max(260, round(max(r - l, (b - t) * w / h) * 1.48)))
                x = max(0, min(1080 - span, round((l + r - span) / 2)))
                height = round(span * h / w)
                y = max(0, min(1920 - height, round((t + b - height) / 2)))
                pic = frame.crop((x, y, x + span, y + height))
            j = ids.index(i)
            x, y = j % n * (w + 2), j // n * (h + 29)
            im = images[name]
            im.paste(pic.resize((w, h), Image.Resampling.LANCZOS), (x, y))
            scene = next(
                r["scene"]
                for r in reversed(TIMING["lines"])
                if r["start"] <= i / FPS or r["scene"] == "box"
            )
            ImageDraw.Draw(im).text(
                (x + 7, y + h + 4),
                f"{i/FPS:06.2f} s    {scene}",
                font_size=16,
                fill="white",
            )
    for key, im in images.items():
        im.save(OUT / f"dh_{key}_sheet.jpg", quality=95, subsampling=0)


def timestamps():
    for name in ("DH-001", "DH-001_720p"):
        path = OUT / (name + ".mp4")
        values = subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_packets",
                "-show_entries",
                "packet=pts_time",
                "-of",
                "csv=p=0",
                str(path),
            ]
        )
        pts = sorted(float(s) for s in values.splitlines())
        assert (
            len(pts) == COUNT
            and np.max(abs(np.array(pts) - np.arange(COUNT) / FPS)) < 1e-6
        )
        print(name, len(pts), "timestamps OK", path.stat().st_size)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--layout", action="store_true")
    ap.add_argument("--partial", action="store_true")
    args = ap.parse_args()
    if args.layout:
        layout()
    if args.partial:
        geometry(json.loads((FINAL / "preflight.json").read_text()), True)
    else:
        integrity()
        geometry(json.loads((FINAL / "labels.json").read_text()))
        timestamps()
        sheets()
