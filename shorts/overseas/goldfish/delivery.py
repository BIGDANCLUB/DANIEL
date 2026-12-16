"""Build parallel renditions in restartable six-second segments."""

import argparse
import bisect
import json
import re
import subprocess
import time
import wave

import numpy as np

from film import COUNT, DURATION, FRAMES, SCENES, SLOTS, WORDS, W, beat
from script import LINES, words
from studio import OUT, W as SOURCE

FF = ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y"]
FINAL = W
FPS = 30
MIX = SOURCE / "mix.wav"
CACHE = W / "delivery"
CACHE.mkdir(exist_ok=True)
CHUNK = 180
RENDITIONS = [(1080, 1920, 18, "GF-008"), (720, 1280, 22, "GF-008_720p")]


def encode(a, b, paths):
    cmd = FF + [
        "-threads",
        "1",
        "-framerate",
        "30",
        "-start_number",
        str(a),
        "-i",
        str(FRAMES / "%06d.webp"),
        "-filter_threads",
        "1",
    ]
    for path, (w, h, crf, name) in zip(paths, RENDITIONS):
        cmd += [
            "-map",
            "0:v",
            "-frames:v",
            str(b - a),
            "-vf",
            f"scale={w}:{h}:flags=lanczos:out_color_matrix=bt709",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            str(crf),
            "-maxrate",
            "4240k" if w == 1080 else "2700k",
            "-bufsize",
            "3300k" if w == 1080 else "1700k",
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
    subprocess.run(cmd, check=True)
    for path in paths:
        path.with_suffix(".part.mp4").replace(path)


# Same container, EBU and decoded audio checks as DH-001.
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
        # Pearson correlation has no denominator in a silent tail.
        if not np.any(ref[a:b]):
            assert np.max(np.abs(got[a:b].astype(int))) <= 3
            print("silent tail at", a / 48000, "seconds", flush=True)
            continue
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
    # Preserve the approved mix packet for packet, including the AAC edit list.
    original = OUT / path.name.replace("GF-008", "GF-008_v1")
    manifest = CACHE / "concat.txt"
    manifest.write_text("".join("file '" + f.name + "'\n" for f in files))
    tmp = CACHE / path.with_suffix(".part.mp4").name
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
            str(original),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-c:a",
            "copy",
            "-t",
            str(count / FPS),
            "-movflags",
            "+faststart",
            str(tmp),
        ],
        check=True,
    )
    tmp.replace(path)


def audit():
    expected = words(" ".join(l["text"] for l in LINES))
    assert [x["word"] for x in WORDS] == expected
    lengths = np.diff(SLOTS + [COUNT])
    assert SLOTS[0] == 0 and min(lengths) >= 3
    import csv

    surfaces = []
    problems = []
    peak = []
    for i in range(COUNT):
        data = json.loads((FRAMES / f"{i:06}.json").read_text())
        raw, n, fill = data["audit"]
        surfaces.append(
            (i, data["scene"], raw, n, raw / n if n else 0, fill, fill / n if n else 0)
        )
        labels = data["labels"]
        assert data["scene"] == SCENES[beat(i)[0]]
        assert labels[-1]["text"] == expected[bisect.bisect_right(SLOTS, i) - 1]
        for label in labels:
            box = label["peak"]
            peak.append(box)
            if label["risks"] or box[2] > 950.4 or box[3] > 1497.6:
                problems.append([i, data["scene"], label["text"], label["risks"]])
    result = {
        "frames": COUNT,
        "words": len(lengths),
        "minimum": int(lengths.min()),
        "three_frames": int((lengths == 3).sum()),
        "bounds": [np.min(peak, 0).tolist(), np.max(peak, 0).tolist()],
        "problems": problems,
    }
    (W / "text.json").write_text(json.dumps(result, indent=2))
    print("caption problems", len(problems), problems[:10], flush=True)
    with (W / "surfaces.csv").open("w") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "frame",
                "scene",
                "raw_dark",
                "surface",
                "raw_ratio",
                "dark_fill",
                "fill_ratio",
            ]
        )
        writer.writerows(surfaces)
    flagged = [x for x in surfaces if x[5]]
    print("black surfaces", len(flagged), flagged[:5])
    assert not problems and not flagged


def pts(path):
    rows = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v",
            "-show_entries",
            "packet=pts_time",
            "-of",
            "csv=p=0",
            str(path),
        ]
    ).splitlines()
    pts = sorted(float(row) for row in rows)
    assert (
        len(pts) == COUNT
        and np.max(np.abs(np.array(pts) - np.arange(COUNT) / 30)) < 0.00001
    )
    (W / (path.stem + "_pts.txt")).write_text(
        f"{len(pts)} unique timestamps at 30 fps\n"
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--resume", action="store_true")
    p.add_argument("--wait", action="store_true")
    p.add_argument("--cache-only", action="store_true")
    args = p.parse_args()
    outputs = [[], []]
    for a in range(0, COUNT, CHUNK):
        b = min(a + CHUNK, COUNT)
        pics = [FRAMES / f"{i:06}.webp" for i in range(a, b)]
        while not all(f.exists() for f in pics):
            if not args.wait:
                raise FileNotFoundError(a)
            time.sleep(3)
        stamp = max(f.stat().st_mtime for f in pics)
        paths = [CACHE / f"{a:05}_{r[0]}.mp4" for r in RENDITIONS]
        if not args.resume or not all(
            x.exists() and x.stat().st_mtime >= stamp for x in paths
        ):
            encode(a, b, paths)
        for f, part in zip(outputs, paths):
            f.append(part)
        print("ready", b, flush=True)
    if args.cache_only:
        return
    audit()
    for files, (w, h, _, name) in zip(outputs, RENDITIONS):
        path = OUT / (name + ".mp4")
        mux(files, path, COUNT)
        media_check(path, w, h)
        pts(path)


if __name__ == "__main__":
    main()
