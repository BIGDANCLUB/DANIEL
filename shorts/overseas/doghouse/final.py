"""Resumable final assembly. Encode both renditions from each decorated RGB frame."""

import argparse
import bisect
import json
import re
import subprocess
import time
import wave
import numpy as np
from PIL import Image
from compose import WORDS, decorate, sheets, dog_slots as slots
from film import (
    DURATION,
    HERE,
    LINES,
    OUT,
    camera,
    cue,
    directory,
    kennel,
    blocking,
    rz,
)
from mix import FINAL, synth
from script import words

FPS = 30
COUNT = round(FPS * DURATION)
CHUNK = 180
FRAMES = directory(1080, FPS)
CACHE = FINAL / "delivery"
CACHE.mkdir(exist_ok=True, parents=True)
MIX = FINAL / "mix.wav"
RENDITIONS = [(1080, 1920, 20, "DH-001"), (720, 1280, 26, "DH-001_720p")]
FF = ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y"]


def encode(start, stop, pics, paths, labels):
    cmd = FF + [
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-video_size",
        "1080x1920",
        "-framerate",
        "30",
        "-i",
        "-",
        "-filter_threads",
        "1",
    ]
    for path, (w, h, crf, _) in zip(paths, RENDITIONS):
        # Rain and snow have many independent moving edges.
        preset = (
            [
                "slow",
                "-maxrate",
                "4100k",
                "-bufsize",
                "2600k",
                "-x264-params",
                "vbv-init=0.45",
            ]
            if w == 1080
            else ["veryfast"]
        )
        cmd += [
            "-map",
            "0:v",
            "-vf",
            f"scale={w}:{h}:flags=lanczos:out_color_matrix=bt709",
            "-c:v",
            "libx264",
            "-preset",
            *preset,
            "-crf",
            str(crf),
            "-threads",
            "2",
            "-pix_fmt",
            "yuv420p",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-video_track_timescale",
            "90000",
            str(path.with_suffix(".part.mp4")),
        ]
    rows = []
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
        for i, path in zip(range(start, stop), pics, strict=True):
            with Image.open(path) as frame:
                assert frame.size == (1080, 1920) and frame.mode == "RGB"
                rows.append([i, decorate(frame, i / FPS, FPS)])
                enc.stdin.write(frame.tobytes())
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError(f"encode {start}")
    for path in paths:
        path.with_suffix(".part.mp4").replace(path)
    labels.write_text(json.dumps(rows))


def check_labels(rows):
    assert len(rows) == COUNT
    assert words(" ".join(l["text"] for l in LINES)) == [w["word"] for w in WORDS]
    indices = slots(FPS)
    lengths = np.diff(indices + [COUNT])
    lead = np.array([w["start"] for w in WORDS]) * FPS - indices
    assert indices[0] == 0 and min(lengths) >= 3
    problems = []
    bounds = []
    for i, (n, labels) in enumerate(rows):
        assert (
            i == n
            and labels[-1]["text"] == WORDS[bisect.bisect_right(indices, i) - 1]["word"]
        )
        t = cue(i / FPS)
        c, p = kennel(t)
        cam = camera(t)
        rig = blocking(t, c, p)
        for label in labels:
            l, a, u, b = label["peak"]
            bounds.append(label["peak"])
            if label["risks"] or u > 1080 * 0.88 or b > 1920 * 0.78:
                problems.append([i, "edge", label["text"]])
            if rig:
                r, pos, yaw, _ = rig
                x, y = cam.project(pos + rz(yaw) @ r.head)
                if (
                    np.hypot(max(l - x, x - u, 0), max(a - y, y - b, 0))
                    < 0.146 * 1080 / cam.span
                ):
                    problems.append([i, "face", label["text"]])
    result = dict(
        frames=len(rows),
        words=len(indices),
        minimum=int(lengths.min()),
        three_frames=int(sum(lengths == 3)),
        lead_frames=[float(min(lead)), float(max(lead))],
        bounds=[np.min(bounds, 0).tolist(), np.max(bounds, 0).tolist()],
        problems=problems,
    )
    print(result, flush=True)
    (FINAL / "text.json").write_text(json.dumps(result, indent=2))
    assert not problems, problems[:5]


def media_check(path, w, h):
    probe = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_format",
                "-show_streams",
                "-of",
                "json",
                str(path),
            ]
        )
    )
    (FINAL / (path.stem + "_probe.json")).write_text(json.dumps(probe, indent=2))
    video, audio = probe["streams"]
    if w == 1080:
        assert path.stat().st_size <= 95_000_000, path.stat().st_size
    assert (
        video["codec_name"],
        video["pix_fmt"],
        video["width"],
        video["height"],
        video["avg_frame_rate"],
        int(video["nb_frames"]),
    ) == ("h264", "yuv420p", w, h, "30/1", COUNT)
    assert audio["codec_name"] == "aac" and audio["sample_rate"] == "48000"
    assert all(
        abs(float(s["duration"]) - DURATION) < 0.001
        for s in [video, audio, probe["format"]]
    )
    with path.open("rb") as f:
        data = f.read(1024 * 1024)
        assert 0 < data.index(b"moov") < data.index(b"mdat")
    log = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            "-i",
            str(path),
            "-vn",
            "-af",
            "ebur128=peak=true:framelog=verbose",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        check=True,
        text=True,
    ).stderr
    (FINAL / (path.stem + "_levels.txt")).write_text(log)
    loud = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
    peak = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)[-1])
    print(path, video["duration"], audio["duration"], loud, peak, flush=True)
    assert abs(loud + 14) <= 0.5 and peak <= -1
    raw = subprocess.check_output(FF + ["-i", str(path), "-vn", "-f", "s16le", "-"])
    got = np.frombuffer(raw, dtype="<i2").reshape(-1, 2)
    with wave.open(str(MIX)) as src:
        ref = np.frombuffer(src.readframes(src.getnframes()), dtype="<i2").reshape(
            -1, 2
        )
    assert len(got) >= len(ref)
    correlations = []
    for a in range(0, len(ref), 48000):
        b = min(a + 48000, len(ref))
        correlations.append(
            [a // 48000]
            + [float(np.corrcoef(got[a:b, k], ref[a:b, k])[0, 1]) for k in (0, 1)]
        )
    np.savetxt(
        FINAL / (path.stem + "_audio.txt"),
        correlations,
        fmt=["%d", "%.7f", "%.7f"],
        header="second left right",
    )
    print("minimum AAC correlation", np.min(np.array(correlations)[:, 1:]), flush=True)


def mux(files, path, count):
    manifest = CACHE / "concat.txt"
    manifest.write_text("".join("file '" + f.name + "'\n" for f in files))
    tmp = path.with_suffix(".part.mp4")
    subprocess.run(
        FF
        + [
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(manifest),
            "-i",
            str(MIX),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-t",
            str(count / FPS),
            "-movflags",
            "+faststart",
            str(tmp),
        ],
        check=True,
    )
    tmp.replace(path)


def assemble(args):
    if not MIX.exists():
        synth()
    outputs = [[], []]
    log = []
    code_stamp = max(
        (HERE / name).stat().st_mtime
        for name in [
            "compose.py",
            "captions.py",
            "script.py",
            "timing.json",
            "final.py",
        ]
    )
    for a in range(0, COUNT, CHUNK):
        b = min(a + CHUNK, COUNT)
        pics = [FRAMES / f"{i:06}.png" for i in range(a, b)]
        paths = [CACHE / f"{a:05}_{r[0]}.mp4" for r in RENDITIONS]
        labels = CACHE / f"{a:05}.json"
        while not all(p.exists() for p in pics):
            if args.partial:
                break
            if not args.wait:
                raise FileNotFoundError(next(p for p in pics if not p.exists()))
            time.sleep(10)
        else:
            stamp = max(code_stamp, max(f.stat().st_mtime for f in pics))
            if not args.resume or not all(
                f.exists() and f.stat().st_mtime >= stamp for f in paths + [labels]
            ):
                encode(a, b, pics, paths, labels)
            log.extend(json.loads(labels.read_text()))
            for output, path in zip(outputs, paths):
                output.append(path)
            print("ready", b, flush=True)
            continue
        break
    if args.cache_only:
        return
    if not log:
        raise RuntimeError("No complete segments yet")
    if len(log) == COUNT:
        (FINAL / "labels.json").write_text(json.dumps(log))
        check_labels(log)
    for files, (w, h, _, name) in zip(outputs, RENDITIONS):
        path = OUT / (name + (".mp4" if len(log) == COUNT else "_partial.mp4"))
        mux(files, path, len(log))
        if len(log) == COUNT:
            media_check(path, w, h)
    if len(log) == COUNT:
        sheets(OUT / "DH-001.mp4", FPS, COUNT, step=1, prefix="dh_final")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--wait", action="store_true")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--partial", action="store_true")
    parser.add_argument("--cache-only", action="store_true")
    assemble(parser.parse_args())
