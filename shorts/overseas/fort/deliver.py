"""Encode resumable six-second chunks, audit the master and print decoded sheets."""

import subprocess, argparse, re, time, wave
from collections import Counter
from PIL import Image
from PIL import ImageDraw
import numpy as np
import sys
from kid import FRAMES, OUT, W, font
import bisect
import json
from timeline import D, LINES, N, captions, onsets, shot, tokens, words
from film import digest, paths
from captions import check

ff = ["ffmpeg", "-hide_banner", "-nostdin", "-y", "-loglevel", "error"]
cache = W / "encoded"
cache.mkdir(exist_ok=True)
targets = [("BF-003", 1080, 18), ("BF-003_720p", 720, 21)]


def run(cmd):
    subprocess.run(list(map(str, cmd)), check=True)


def block(a, b):
    part = [cache / f"{key}-{a}.mp4" for key, _, _ in targets]
    cmd = ff + [
        "-threads",
        "1",
        "-framerate",
        "30",
        "-start_number",
        a,
        "-i",
        FRAMES / "%05d.png",
        "-filter_threads",
        "1",
    ]
    for file, (_, w, crf) in zip(part, targets):
        cmd += [
            "-map",
            "0:v",
            "-frames:v",
            b - a,
            "-vf",
            f"scale={w}:{w*16//9}:flags=lanczos:out_color_matrix=bt709",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            crf,
            "-maxrate",
            "8500k",
            "-bufsize",
            "5400k",
            "-threads",
            "2",
            "-pix_fmt",
            "yuv420p",
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_primaries",
            "bt709",
            "-video_track_timescale",
            "90000",
            file.with_suffix(".part.mp4"),
        ]
    run(cmd)
    for file in part:
        file.with_suffix(".part.mp4").replace(file)


def blocks(resume, wait):
    for a in range(0, N, 180):
        b = min(N, a + 180)
        src = [p for i in range(a, b) for p in paths(i)]
        while not all(p.exists() for p in src):
            if not wait:
                return False
            time.sleep(4)
        stamp = max(p.stat().st_mtime_ns for p in src)
        if resume and all(
            (p := cache / f"{key}-{a}.mp4").exists() and p.stat().st_mtime_ns >= stamp
            for key, _, _ in targets
        ):
            continue
        block(a, b)
        print("encoded", a, b, flush=True)
    return True


def text_audit():
    transcript = (
        (W / "voice/master_asr.txt")
        .read_text()
        .lower()
        .replace("night light", "nightlight")
        .replace("goodnight", "good night")
        .replace("pyjama", "pajama")
    )
    assert words(transcript) == [w["word"] for w in tokens]
    risk = []
    lengths = Counter()
    rects = []
    gold = set()
    for i in range(N):
        row = json.loads(paths(i)[1].read_text())
        assert row["frame"] == i and row["scene"] == shot(i)[0]
        n = bisect.bisect_right(onsets, i) - 1
        assert row["token"] == n and row["labels"][-1]["text"] == tokens[n]["word"]
        # Independently rebuild all heading, name and word rectangles.
        expected = captions(Image.new("RGB", (54, 96)), None, None, i)["labels"]
        assert json.loads(json.dumps(expected)) == row["labels"], i
        lengths[n] += 1
        keep = row["faces"]
        assert len([l for l in row["labels"] if l["kind"] == "word"]) == 1
        for l in row["labels"]:
            box = l["peak"]
            rects.append(box)
            err = check(box, keep)
            if box[2] > 1080 * 0.88 or box[3] > 1920 * 0.78:
                err.append("margin")
            if l["kind"] == "name":
                gold.add(l["text"])
                a, _, b, _ = font(85).getbbox(l["text"], anchor="ls", stroke_width=28)
                assert abs((b - a) * 0.27 - (box[2] - box[0])) < 0.01
            if err or l["risks"]:
                risk.append([i, l["text"], err, l["risks"]])
            keep.append([l["text"], box])
    assert list(lengths) == list(range(len(tokens))) and min(lengths.values()) >= 3
    assert gold == {l["label"] for l in LINES if l["label"]}
    summary = dict(
        frames=N,
        words=len(tokens),
        durations=dict(Counter(lengths.values())),
        minimum=min(lengths.values()),
        three_frames=sum(x == 3 for x in lengths.values()),
        gold=sorted(gold),
        name_px=85,
        extent=[np.min(rects, axis=0).tolist(), np.max(rects, axis=0).tolist()],
        risks=risk,
    )
    (W / "text.json").write_text(json.dumps(summary, indent=2))
    print("text", len(tokens), len(risk), risk[:5], flush=True)
    assert not risk


def join(key):
    listing = cache / (key + ".txt")
    listing.write_text(
        "".join("file '%s-%d.mp4'\n" % (key, a) for a in range(0, N, 180))
    )
    temp = W / (key + ".part.mp4")
    run(
        ff
        + [
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            listing,
            "-i",
            W / "mix.wav",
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
            "-ar",
            "48000",
            "-movflags",
            "+faststart",
            temp,
        ]
    )
    temp.replace(OUT / (key + ".mp4"))


def probe(key, w):
    path = OUT / (key + ".mp4")
    status = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path]
    )
    (W / (key + "_probe.json")).write_bytes(status)
    info = json.loads(status)
    video, audio = info["streams"]
    assert path.stat().st_size <= 95000000 and 55 <= D <= 65
    assert (
        video["codec_name"],
        video["width"],
        video["height"],
        video["avg_frame_rate"],
        video["pix_fmt"],
        int(video["nb_frames"]),
    ) == ("h264", w, w * 16 // 9, "30/1", "yuv420p", N)
    assert (audio["codec_name"], audio["channels"], audio["sample_rate"]) == (
        "aac",
        2,
        "48000",
    )
    assert all(
        abs(float(r["duration"]) - D) < 0.001 for r in [video, audio, info["format"]]
    )
    with path.open("rb") as src:
        front = src.read(1024 * 1024)
        assert 0 < front.index(b"moov") < front.index(b"mdat")
    pts = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "packet=pts_time",
            "-of",
            "csv=p=0",
            path,
        ]
    )
    assert (
        np.max(abs(np.sort(np.fromstring(pts, sep="\n")) - np.arange(N) / 30))
        < 0.000001
    )
    log = subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            "-i",
            path,
            "-vn",
            "-af",
            "ebur128=peak=true:framelog=verbose",
            "-f",
            "null",
            "-",
        ],
        check=True,
        capture_output=True,
        text=True,
    ).stderr
    (W / (key + "_levels.txt")).write_text(log)
    loud = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
    peak = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)[-1])
    with wave.open(str(W / "mix.wav")) as f:
        ref = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, 2)
    got = np.frombuffer(
        subprocess.check_output(ff + ["-i", path, "-vn", "-f", "s16le", "-"]), "<i2"
    ).reshape(-1, 2)
    cc = [
        [
            np.corrcoef(ref[i : i + 48000, c], got[i : i + 48000, c])[0, 1]
            for c in (0, 1)
        ]
        for i in range(0, len(ref), 48000)
    ]
    np.savetxt(W / (key + "_audio.txt"), cc, fmt="%.7f")
    print(key, D, N, path.stat().st_size, loud, peak, np.min(cc), flush=True)
    assert abs(loud + 14) <= 0.5 and peak <= -1 and np.min(cc) > 0.97


def sheets():
    opening = [(j / 4, (15 * j + 1) // 2) for j in range(25)]
    loop = (
        [(D - j / 4, N - (j * 15) // 2) for j in range(16, 0, -1)]
        + [((N - 1) / 30, N - 1)]
        + opening[:9]
    )
    whole = [(f / 30, f) for f in range(0, N, 15)]
    needed = sorted(set(i for t, i in opening + loop + whole))
    w, h = 270, 480
    select = "+".join("eq(n\\,%d)" % i for i in needed)
    raw = subprocess.check_output(
        ff
        + [
            "-i",
            OUT / "BF-003.mp4",
            "-an",
            "-vf",
            f"select={select},scale={w}:{h}:flags=lanczos",
            "-vsync",
            "0",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    size = w * h * 3
    assert len(raw) == size * len(needed)
    frames = {
        i: Image.frombytes("RGB", (w, h), raw[n * size : n * size + size])
        for n, i in enumerate(needed)
    }

    def page(entries, name, cols=5):
        im = Image.new(
            "RGB", (w * cols, (h + 35) * ((len(entries) + cols - 1) // cols)), "#171831"
        )
        d = ImageDraw.Draw(im)
        for n, (ts, f) in enumerate(entries):
            x, y = n % cols * w, n // cols * (h + 35)
            im.paste(frames[f], (x, y))
            d.text(
                (x + 12, y + h + 3),
                f"{ts:05.2f} s     /     {f:04d}",
                fill="#ffcf71" if f == 0 or f == N - 1 else "#f5eee4",
                font=font(5),
            )
        im.save(OUT / (name + ".jpg"), quality=95, subsampling=0)

    page(opening, "bf_opening_sheet")
    page(loop, "bf_loop_sheet", 7)
    for a in range(0, len(whole), 20):
        page(whole[a : a + 20], f"bf_final_sheet_{a//20+1:02}")
    print("sheet samples", len(whole), len(opening), len(loop))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for flag in ("resume", "wait", "check-only", "cache-only"):
        p.add_argument("--" + flag, action="store_true")
    a = p.parse_args()
    assert (FRAMES / "version").read_text() == digest()
    if not a.check_only:
        ready = blocks(a.resume, a.wait)
        if a.cache_only:
            sys.exit()
        if not ready:
            sys.exit("Missing frames. Run film.py --resume")
    text_audit()
    for key, w, _ in targets:
        if not a.check_only:
            join(key)
        probe(key, w)
    sheets()
