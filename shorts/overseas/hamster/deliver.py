"""Encode from the checked, captioned renders and audit decoded output."""

from finish_hm import *
import re
from math import ceil
from collections import Counter

FF = ["ffmpeg", "-nostdin", "-y", "-loglevel", "error"]
MAIN = OUT / "HM-002.mp4"
SMALLER = OUT / "HM-002_720p.mp4"


def text_audit():
    transcript = (
        (WORK / "voice/master_asr.txt")
        .read_text()
        .lower()
        .replace("play time", "playtime")
    )
    words = [w["word"] for w in compose.WORDS]
    assert (
        words
        == book.words(transcript)
        == book.words(" ".join(l["text"] for l in book.LINES))
    )
    risks = []
    seen = []
    dimensions = set()
    for i in range(COUNT):
        index, faces, labels = json.loads((FRAMES / f"{i:05d}.json").read_text())
        assert index == bisect.bisect_right(schedule(FPS), i) - 1
        assert labels[-1]["text"] == words[index]
        seen.append(index)
        for label in labels:
            if label["risks"]:
                risks.append((i, cue(i / FPS)[0], label))
            if re.search("[0-9]", label["text"]):
                dimensions.add(label["text"])
    assert dimensions == {
        "6 in+",
        "15 cm+",
        "12 in",
        "30 cm",
        "100 x 50 cm",
        "40 x 20 in",
    }
    lengths = Counter(seen)
    assert list(lengths) == list(range(len(words))) and min(lengths.values()) >= 3
    info = {
        "frames": len(seen),
        "words": len(words),
        "min_frames": min(lengths.values()),
        "durations": dict(Counter(lengths.values())),
        "dimensions": sorted(dimensions),
        "risks": risks,
    }
    (FINAL / "text.json").write_text(json.dumps(info, indent=2))
    print("text", len(words), len(risks), risks[:3], flush=True)
    assert not risks


def geometry_audit():
    rows = json.loads((FINAL / "contacts1.json").read_text())
    assert [r[0] for r in rows] == list(range(COUNT))
    info = {}
    for name in [
        "floor",
        "bars",
        "rung",
        "tread",
        "house",
        "sand",
        "dish",
        "hand",
        "latch_px",
    ]:
        data = [(r[2][name], r[0]) for r in rows if name in r[2]]
        info[name] = {
            "frames": len(data),
            "minimum": min(data),
            "failures": [v for v in data if v[0] < -0.0002],
        }
    (FINAL / "minimum.json").write_text(json.dumps(info, indent=2))
    print("contacts", info, flush=True)
    assert all(not v["failures"] for v in info.values())
    assert all(not r[3] for r in rows)


def archive_v2():
    for src, dest, digest in [
        (
            MAIN,
            "HM-002_v2.mp4",
            "8bf87673fff77b009e1fbdf639e0652e07589adb3339adfb9e29811c5ac50629",
        ),
        (
            SMALLER,
            "HM-002_v2_720p.mp4",
            "3a8f43f0ed425906f927888076a5a4b686a288fcb962870ed5fda74632a85f69",
        ),
    ]:
        old = OUT / dest
        assert (
            hashlib.sha256((old if old.exists() else src).read_bytes()).hexdigest()
            == digest
        )
        if not old.exists():
            src.rename(old)
    archive = OUT / "hm_v2_sheets"
    archive.mkdir(exist_ok=True)
    for sheet in ("hm_opening_sheet.jpg", "hm_loop_sheet.jpg"):
        if not (archive / sheet).exists():
            (OUT / sheet).rename(archive / sheet)
    for j in range(1, 10):
        src = OUT / f"hm_final_sheet_{j:02d}.jpg"
        if not (archive / src.name).exists():
            src.rename(archive / src.name)


def opening_sheets():
    # Choose the later frame at a half-frame tie and label both request and frame.
    opening = [(j / 4, (15 * j + 1) // 2) for j in range(33)]
    loop = (
        [(D - j / 4, COUNT - (15 * j) // 2) for j in range(8, 0, -1)]
        + [((COUNT - 1) / FPS, COUNT - 1)]
        + opening[:5]
    )
    # Extra two thumbnails complete the first grid, with the exact bite and cut.
    opening += [(BITE_HIT, round(BITE_HIT * FPS)), (BITE_OUT, round(BITE_OUT * FPS))]
    wheel_frames = [
        (i / FPS, i)
        for i in range(ceil(st("emerge") * FPS), ceil(st("spin") * FPS), 15)
    ]
    wanted = sorted(set(i for t, i in opening + loop + wheel_frames))
    select = "+".join(f"eq(n\\,{i})" for i in wanted)
    w, h = 270, 480
    raw = subprocess.check_output(
        FF
        + [
            "-i",
            str(MAIN),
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
    n = w * h * 3
    assert len(raw) == n * len(wanted)
    images = {
        i: Image.frombytes("RGB", (w, h), raw[j * n : j * n + n])
        for j, i in enumerate(wanted)
    }

    def panel(entries, title):
        pitch = h + 36
        canvas = Image.new(
            "RGB", (7 * w, 56 + pitch * ceil(len(entries) / 7)), "#172339"
        )
        ink = ImageDraw.Draw(canvas)
        ink.text((12, 9), title, fill="#ffcc55", font_size=27)
        for j, (sec, i) in enumerate(entries):
            x, y = j % 7 * w, 56 + j // 7 * pitch
            canvas.paste(images[i], (x, y))
            color = (
                "#a3fff1"
                if (entries is opening and j >= 33) or (entries is loop and j in (8, 9))
                else "white"
            )
            ink.text(
                (x + 9, y + h + 6),
                f"{sec:06.2f} s    /    f {i:04d}",
                fill=color,
                font_size=19,
            )
        return canvas

    panel(
        wheel_frames,
        "NIGHT RUN     /     add an exercise wheel     /     0.5 s intervals",
    ).save(OUT / "hm_wheel_sheet.jpg", quality=95, subsampling=0)
    top = panel(
        opening,
        "OPENING     /     0.00 - 8.00 s     /     0.25 s intervals, nearest frame       +       bite & cut",
    )
    bottom = panel(
        loop,
        "LOOP     /     final 2 seconds    >    first second       /       includes the last and first frames",
    )
    both = Image.new("RGB", (top.width, top.height + bottom.height))
    both.paste(top)
    both.paste(bottom, (0, top.height))
    for sheet, name in [(both, "hm_opening_sheet"), (bottom, "hm_loop_sheet")]:
        sheet.save(OUT / (name + ".jpg"), quality=95, subsampling=0)


def encode():
    cmd = FF + [
        "-framerate",
        "30",
        "-i",
        str(FRAMES / "%05d.png"),
        "-i",
        str(FINAL / "master.m4a"),
        "-filter_threads",
        "1",
    ]
    for out, w, h, crf, preset in [
        (MAIN, 1080, 1920, 19, "medium"),
        (SMALLER, 720, 1280, 26, "medium"),
    ]:
        cmd += [
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-vf",
            f"scale={w}:{h}:flags=lanczos:out_color_matrix=bt709",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            str(crf),
            "-preset",
            preset,
            "-threads:v",
            "3",
            "-color_primaries",
            "bt709",
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
        ]
        if w == 1080:
            cmd += ["-maxrate", "4180k", "-bufsize", "3600k"]
        cmd += [
            "-c:a",
            "copy",
            "-movflags",
            "+faststart",
            str(out.with_suffix(".part.mp4")),
        ]
    subprocess.run(cmd, check=True)
    for out, w, h in [(MAIN, 1080, 1920), (SMALLER, 720, 1280)]:
        verify(out.with_suffix(".part.mp4"), w, h)
    archive_v2()
    for out in (MAIN, SMALLER):
        tmp = out.with_suffix(".part.mp4")
        assert tmp.stat().st_size <= 95_000_000
        tmp.replace(out)


def sheets():
    w, h = 270, 480
    args = FF + [
        "-i",
        str(MAIN),
        "-an",
        "-vf",
        r"select=not(mod(n\,30)),scale=270:480:flags=lanczos",
        "-vsync",
        "0",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ]
    with subprocess.Popen(args, stdout=subprocess.PIPE) as proc:
        for t in range(ceil(D)):
            if t % 20 == 0:
                rows = ceil(min(20, ceil(D) - t) / 5)
                sheet = Image.new("RGB", (5 * w, rows * (h + 32)), "#152034")
                d = ImageDraw.Draw(sheet)
            data = proc.stdout.read(w * h * 3)
            im = Image.frombytes("RGB", (w, h), data)
            x, y = t % 5 * w, t % 20 // 5 * (h + 32)
            sheet.paste(im, (x, y))
            key = cue(t)[0]
            if key in ("scratch", "arch") and t - st(key) < 0.425:
                key += " / bars"
            if key == "free":
                key += " / " + (
                    "run"
                    if t < stamp(key, 3)
                    else (
                        "dig"
                        if t < stamp(key, 4)
                        else "carry" if t < stamp(key, 7) else "home"
                    )
                )
            d.text(
                (x + 7, y + h + 4),
                f"{t//60:02}:{t%60:02}    {key}",
                font_size=18,
                fill="white",
            )
            if t % 20 == 19 or t == ceil(D) - 1:
                sheet.save(
                    OUT / f"hm_final_sheet_{t//20+1:02d}.jpg", quality=95, subsampling=0
                )
        assert proc.stdout.read() == b"" and proc.wait() == 0


def verify(out, w, h):
    probe = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_format",
                "-of",
                "json",
                str(out),
            ]
        )
    )
    v, a = probe["streams"]
    assert (
        v["width"],
        v["height"],
        v["codec_name"],
        v["r_frame_rate"],
        v["pix_fmt"],
    ) == (w, h, "h264", "30/1", "yuv420p")
    assert (a["codec_name"], a["channels"], a["sample_rate"]) == ("aac", 2, "48000")
    assert (
        abs(float(v["duration"]) - D) < 0.001 and abs(float(a["duration"]) - D) < 0.002
    )
    assert out.stat().st_size <= 95_000_000
    blob = out.read_bytes()
    assert 0 < blob.find(b"moov") < blob.find(b"mdat")
    data = subprocess.check_output(
        [
            "ffprobe",
            "-loglevel",
            "error",
            "-select_streams",
            "v",
            "-show_entries",
            "frame=pts_time",
            "-of",
            "csv=p=0",
            str(out),
        ]
    ).decode()
    stamps = np.array([float(x.split(",")[0]) for x in data.splitlines() if x.strip()])
    assert len(stamps) == COUNT and abs(stamps - np.arange(COUNT) / FPS).max() < 1e-5
    stats = (
        subprocess.run(
            [
                "ffmpeg",
                "-hide_banner",
                "-i",
                str(out),
                "-vn",
                "-af",
                "ebur128=peak=true",
                "-f",
                "null",
                "-",
            ],
            stderr=subprocess.PIPE,
            check=True,
        )
        .stderr.decode()
        .split("Summary:")[-1]
    )
    (FINAL / f"levels_{w}.txt").write_text(stats)
    (FINAL / f"probe_{w}.json").write_text(json.dumps(probe, indent=2))
    print(w, len(stamps), a["bit_rate"], probe["format"]["size"], stats, flush=True)
    assert abs(float(re.search(r"I:\s+(-?[\d.]+)", stats)[1]) + 14) <= 0.5
    assert float(re.search(r"Peak:\s+(-?[\d.]+)", stats)[1]) <= -1


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--check-only", action="store_true")
    args = p.parse_args()
    text_audit()
    geometry_audit()
    if not args.check_only:
        encode()
        sheets()
        opening_sheets()
    verify(MAIN, 1080, 1920)
    verify(SMALLER, 720, 1280)
    assert len(list(OUT.glob("hm_final_sheet_*.jpg"))) == ceil(D / 20)
