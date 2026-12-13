"""Cache review frames before encoding. Use --scenes for selective revisions."""

import argparse, time, subprocess, multiprocessing as mp
from acting_hm import *


def render(job):
    i, w, fps, folder = job
    t = i / fps
    c = draw(t, w)
    index = captions(c, i, fps)
    path = folder / f"{i:05d}.png"
    c.image.save(path, compress_level=1)
    issues = [x for x in c.report if x["risks"]]
    path.with_suffix(".json").write_text(json.dumps([index, c.keep, issues]))
    return i


def contact(n):
    return WORK / f"frames_{n}"


def checks(folder, count, fps):
    seen = []
    risks = []
    for i in range(count):
        idx, faces, issues = json.loads((folder / f"{i:05d}.json").read_text())
        if not seen or idx != seen[-1]:
            seen.append(idx)
        if issues:
            risks.append((i, cue(i / fps)[0], issues))
    assert seen == list(range(DATA["word_count"]))
    (WORK / "text.json").write_text(
        json.dumps(dict(words=len(seen), frames=count, risks=risks), indent=1)
    )
    print("text", len(seen), "risks", len(risks), set(r[1] for r in risks))


def encode(folder, count, fps):
    checks(folder, count, fps)
    out = OUT / "HM-002_animatic.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-framerate",
            str(fps),
            "-i",
            str(folder / "%05d.png"),
            "-i",
            str(WORK / "mix.wav"),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(out),
        ],
        check=True,
    )
    compose.sheets(out, fps, count, prefix="hm_animatic")


def sample(i):
    t = st(NAMES[i]) + 0.53 * (end(NAMES[i]) - st(NAMES[i]))
    if NAMES[i] in ["paper", "solid", "hide"]:
        t = st(NAMES[i]) + 0.288
    t = round(t * 15) / 15
    c = draw(t, 270)
    captions(c, round(15 * t), 15)
    im = c.image.resize((207, 368))
    ImageDraw.Draw(im).text(
        (3, 5),
        NAMES[i],
        fill="white",
        stroke_fill="black",
        stroke_width=2,
        font_size=16,
    )
    return i, im


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--preview", action="store_true")
    p.add_argument("--scenes", nargs="+")
    p.add_argument("--resume", action="store_true")
    p.add_argument("--encode", action="store_true")
    p.add_argument("--jobs", type=int, default=4)
    args = p.parse_args()
    w = 540
    fps = 15
    count = round(D * fps)
    folder = contact(w)
    folder.mkdir(exist_ok=True)
    start = time.time()
    with mp.get_context("fork").Pool(args.jobs) as pool:
        if args.preview:
            for group in range(2):
                im = Image.new("RGB", (7 * 207, 4 * 368))
                for i, a in pool.imap_unordered(
                    sample, range(group * 28, (group + 1) * 28)
                ):
                    im.paste(a, ((i % 7) * 207, (i % 28) // 7 * 368))
                im.save(WORK / f"preview{group}.jpg", quality=94)
        else:
            jobs = [
                (i, w, fps, folder)
                for i in range(count)
                if (not args.scenes or cue(i / fps)[0] in args.scenes)
                and (not args.resume or not (folder / f"{i:05d}.json").exists())
            ]
            for n, i in enumerate(pool.imap_unordered(render, jobs, chunksize=5)):
                if n % 120 == 0:
                    print(n, len(jobs), round(time.time() - start, 2), flush=True)
    if args.encode:
        encode(folder, count, fps)
