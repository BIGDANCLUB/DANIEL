"""Compose frames, encode, then review the decoded movie at one-second intervals."""

import os

if hasattr(os, "sched_setaffinity"):
    os.sched_setaffinity(0, sorted(os.sched_getaffinity(0))[:2])
from overlay import *

FPS = 8
movie = W / "animatic2.mp4"


def picture(k):
    if "--hold" in sys.argv and k / FPS >= ROWS[-1][-1][2]:
        # Use the clean frame of this same held pose when available for this cut.
        with Image.open(W / "look2_hug.jpg") as still:
            frame = np.asarray(still.resize((360, 640), Image.Resampling.LANCZOS))
        return captions(frame, k / FPS, "hug", 1)
    p = W / "raw2" / f"{k:04}.jpg"
    with Image.open(p) as im:
        assert im.size == (360, 640), p
        return process(np.asarray(im), k / FPS)


def assemble():
    tmp = W / "review.mp4"
    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-filter_threads",
        "1",
        "-f",
        "rawvideo",
        "-s",
        "360x640",
        "-pixel_format",
        "rgb24",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-i",
        str(W / "mix2.wav"),
        "-c:v",
        "libx264",
        "-threads",
        "2",
        "-preset",
        "fast",
        "-crf",
        "15",
        "-pix_fmt",
        "yuv420p",
        "-af",
        "volume=0.75dB,alimiter=limit=0.66:level=false:latency=true",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-movflags",
        "+faststart",
        str(tmp),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
        for k in range(math.ceil(END * FPS)):
            pipe.stdin.write(picture(k).tobytes())
        pipe.stdin.close()
        if pipe.wait():
            raise RuntimeError("encoder failed")
    tmp.replace(movie)


def sheets():
    v = cv2.VideoCapture(str(movie), cv2.CAP_FFMPEG, [cv2.CAP_PROP_N_THREADS, 1])
    assert v.get(cv2.CAP_PROP_FPS) == FPS
    frames = []
    last = []
    for k in range(math.ceil(END * FPS)):
        ok, b = v.read()
        assert ok and b.shape == (640, 360, 3), k
        if k % FPS == 0:
            frames.append(Image.fromarray(b[:, :, ::-1]))
        if k / FPS > END - 1.55:
            last.append(cv2.resize(b, (90, 160)).astype("f"))
    v.release()
    print("end hold mean absolute deviation", np.abs(np.array(last) - last[-1]).mean())
    for i in range(0, len(frames), 20):
        sheet = Image.new("RGB", (5 * 234, 4 * 442), "#131821")
        d = ImageDraw.Draw(sheet)
        for j, img in enumerate(frames[i : i + 20]):
            x, y = j % 5 * 234, j // 5 * 442
            sheet.paste(img.resize((234, 416), Image.Resampling.LANCZOS), (x, y))
            d.text((x + 7, y + 419), f"{i + j:02}s    {shot(i + j)}", font=font(17), fill="white")
        sheet.save(W / f"animatic2_sheet_{1 + i // 20:02}.jpg", quality=94, subsampling=0)
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-threads",
        "2",
        "-i",
        str(movie),
        "-vn",
        "-af",
        "loudnorm=I=-14:TP=-1:LRA=9:print_format=json",
        "-f",
        "null",
        "-",
    ]
    log = subprocess.run(cmd, check=True, capture_output=True).stderr.decode()
    levels = json.loads(log[log.rindex("{") :])
    (W / "audio2_measurement.json").write_text(json.dumps(levels, indent=2))
    print(levels)


def looks():
    # Clean stills with the same optical effects as the edit, before typography.
    from film import LOOK

    out = Image.new("RGB", (5 * 262, 7 * 501), "#0e1721")
    d = ImageDraw.Draw(out)
    for j, (n, f) in enumerate(LOOK.items()):
        start, end = SHOTS[n]
        t = min(start + f * (end - start), ROWS[-1][-1][-1])
        p = W / f"look2_{n}.jpg"
        src = W / "stills2" / p.name
        if not src.is_file():
            continue
        a = process(np.asarray(Image.open(src)), t, False, False)
        c = captions(a, t, n, f)
        Image.fromarray(c if n in ("turn", "plunge", "section") else a).save(
            p, quality=96, subsampling=0
        )
        x, y = (j % 5) * 262, (j // 5) * 501
        out.paste(Image.fromarray(c).resize((261, 464), Image.Resampling.LANCZOS), (x, y))
        d.text((x + 9, y + 468), f"{j + 1:02d}    {n}    {t:05.2f}s", font=font(18), fill="#e1eaf2")
    out.save(W / "contact2.jpg", quality=95, subsampling=0)


def samples():
    for j in range(0, math.ceil(END), 20):
        out = Image.new("RGB", (5 * 180, 4 * 320))
        for i in range(20):
            k = (i + j) * 8
            if (W / "raw2" / f"{k:04}.jpg").exists():
                out.paste(Image.fromarray(picture(k)).resize((180, 320)), (i % 5 * 180, i // 5 * 320))
        out.save(W / f"proof{j}.jpg", quality=93)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--hold", action="store_true", help="Use the matching look2_hug.jpg for the end hold"
    )
    parser.add_argument("steps", nargs="*")
    for fn in parser.parse_args().steps or ["assemble", "sheets"]:
        {"assemble": assemble, "sheets": sheets, "looks": looks, "samples": samples}[fn]()
