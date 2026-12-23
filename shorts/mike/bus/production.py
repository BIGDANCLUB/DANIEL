"""24 fps BUS-001 renderer. Re-run the same command after an interruption."""

import os, sys

sys.dont_write_bytecode = True
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "4"
import argparse, fcntl, hashlib, json, math, shutil, subprocess, time, wave
from datetime import datetime, timedelta, timezone
from script import HERE, ROOT, W, SHOTS, END, TIMING, DATA, LINES, ROWS, words, shot
from encode import FPS, encode, check
from olive import measure, read_mask

FIRST = "roll engine hero react catch hug".split()
ORDER = FIRST + [n for n in SHOTS if n not in FIRST]
TIMELINE = {n: range(math.ceil(a * FPS), math.ceil(b * FPS)) for n, (a, b) in SHOTS.items()}
JST = timezone(timedelta(hours=9))


def validate():
    assert all([w for w, *_ in row] == words(line) for row, line in zip(ROWS, LINES, strict=True))
    assert 100 <= END <= 105 and len(ROWS) == 18
    assert [p["p"] for p in DATA["paragraphs"]] == list(range(1, 19))
    assert sorted(ORDER) == sorted(SHOTS)
    assert [k for frames in TIMELINE.values() for k in frames] == list(range(math.ceil(END * FPS)))
    assert all(frames and all(n == shot(k / FPS) for k in frames) for n, frames in TIMELINE.items())
    if DATA["mode"] == "recorded":
        assert abs(DATA["insert_frames"] - (END - 77.9975) * FPS) < 0.002
        with wave.open(str(W / "voice.wav")) as voice:
            assert (voice.getnchannels(), voice.getframerate(), voice.getsampwidth()) == (
                1,
                24000,
                2,
            )
            assert abs(voice.getnframes() / 24000 - END) < 1 / FPS


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def inputs():
    paths = list(HERE.glob("*.py")) + [
        TIMING,
        HERE / "transcript.txt",
        HERE.parent / "models/pose.py",
        ROOT / "shorts/fonts/Figtree[wght].ttf",
        *sorted((W.parent / "models").glob("*.blend")),
    ]
    if DATA["mode"] == "recorded":
        paths.append(W / "voice.wav")
    return {str(p.relative_to(ROOT)): digest(p) for p in sorted(paths)}


def atomic(path, text):
    tmp = path.with_suffix(path.suffix + ".new")
    tmp.write_text(text)
    tmp.replace(path)


def cleanup(folder, keys):
    # Only the numbered files of this verified shot belong to us.
    for k in keys:
        for suffix in (".png", ".matte.png"):
            (folder / f"{k}{suffix}").unlink(missing_ok=True)
    for d in folder.glob("tmp*"):
        if d.is_dir() and not d.is_symlink():
            for name in ("clean.png", "maskMatte.png", "take.png"):
                (d / name).unlink(missing_ok=True)
            if not any(d.iterdir()):
                d.rmdir()


class Queue:
    def __init__(self, root, progress_path, cuts, order):
        self.root = root
        self.path = progress_path
        self.cuts = cuts
        self.order = order
        self.total = sum(map(len, cuts.values()))
        self.done = []
        self.frames = 0
        self.start = time.monotonic()
        self.root.mkdir(parents=True, exist_ok=True)
        self.active = ""

    def report(self, status):
        now = datetime.now(JST).strftime("%Y-%m-%d %H:%M:%S JST")
        free = shutil.disk_usage(self.root).free / 1e9
        text = (
            f"{now}    {self.root.name}   {DATA['mode']}    24 fps\n"
            f"{status}    {self.active}\n"
            f"描画 {self.frames}/{self.total} コマ    検証済み {len(self.done)}/{len(self.order)} カット\n"
            f"今回の経過 {(time.monotonic()-self.start)/60:.1f} 分    空き {free:.2f} GB\n"
            f"完了    {' '.join(self.done)}\n"
            f"順序    {' '.join(self.order)}\n"
        )
        atomic(self.path, text)
        if free < 0.35 and status == "描画中":
            raise OSError("空きが350MBを下回りました")

    def frame(self, n, k, dt):
        self.frames += 1
        keys = self.cuts[n]
        self.active = f"{n}    {k-keys.start+1}/{len(keys)}    F{k}    {dt:.2f} 秒"
        self.report("描画中")

    def render(self, n):
        from plates import draw

        keys = self.cuts[n]
        folder = self.root / n
        movie = self.root / f"{n}.mp4"
        receipt = self.root / f"{n}.sha256"
        self.active = n
        if movie.exists() and receipt.exists() and digest(movie) == receipt.read_text().strip():
            self.frames += len(keys)
        else:
            # The PNG is atomically installed after its corresponding matte is complete.
            self.frames += sum((folder / f"{k}.png").exists() for k in keys)
            self.report("描画中")
            draw(n, keys, folder, self.frame)
            self.report("字幕・動画の作成と全コマの検証中")
            log = ["frame\tpixels\tL*\ta*\tb*\th(deg)\tC*"]

            def meter(k, rgb):
                row = measure(rgb, read_mask(folder, k))
                if row:
                    log.append(f"{k}\t{row[0]}\t" + "\t".join(f"{v:.3f}" for v in row[1:]))

            encode(n, keys, folder, movie, review=meter)
            if len(log) > 1:
                atomic(self.root / f"{n}.tsv", "\n".join(log) + "\n")
            atomic(receipt, digest(movie) + "\n")
        cleanup(folder, keys)
        self.done.append(n)
        self.report("カット検証済み")

    def run(self):
        try:
            for n in self.order:
                self.render(n)
            self.active = ""
            self.report("全カット検証済み")
        except BaseException as exc:
            self.report(f"中断 {type(exc).__name__} {exc}")
            raise

    def assemble(self, mix, target):
        # Explicit, exact per-cut durations avoid millisecond rounding at edit boundaries.
        playlist = self.root / "order.ffconcat"
        atomic(
            playlist,
            "ffconcat version 1.0\n"
            + "".join(
                f"file '{n}.mp4'\nduration {len(keys)/FPS:.9f}\n" for n, keys in self.cuts.items()
            ),
        )
        work = self.root / "movie.partial.mp4"
        gain = 0.0
        for _ in range(3):
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-y",
                    "-threads",
                    "2",
                    "-f",
                    "concat",
                    "-safe",
                    "1",
                    "-i",
                    str(playlist),
                    "-i",
                    str(mix),
                    "-map",
                    "0:v",
                    "-map",
                    "1:a",
                    "-c:v",
                    "copy",
                    "-af",
                    f"apad,atrim=end_sample={self.total*2000},volume={gain:.2f}dB,alimiter=limit=0.69:level=false:latency=true",
                    "-ar",
                    "48000",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "256k",
                    "-movflags",
                    "+faststart",
                    str(work),
                ],
                check=True,
            )
            loudness = subprocess.run(
                [
                    "ffmpeg",
                    "-hide_banner",
                    "-nostats",
                    "-i",
                    str(work),
                    "-vn",
                    "-af",
                    "loudnorm=I=-14:TP=-1:LRA=9:print_format=json",
                    "-f",
                    "null",
                    "-",
                ],
                capture_output=True,
                check=True,
            ).stderr.decode()
            report = json.loads(loudness[loudness.rindex("{") :])
            atomic(self.root / "audio.json", json.dumps(report, indent=2))
            if self.total < 24:
                break  # short pipeline test
            diff = -14 - float(report["input_i"])
            if abs(diff) <= 0.5 and float(report["input_tp"]) <= -1:
                break
            gain += diff
        else:
            raise ValueError("Check audio.json before release")
        check(work, range(self.total))
        work.replace(target)
        self.report(f"結合・検証済み {target.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="validate timings and show render order only"
    )
    args = parser.parse_args()
    validate()
    if args.check:
        print(DATA["mode"], len(SHOTS), sum(map(len, TIMELINE.values())), "frames", *ORDER)
        return
    if DATA["mode"] != "recorded":
        raise SystemExit("本番用の timing.json と voice.wav を待っています。録音機能はありません。")
    lock = (W / "production.lock").open("a")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    manifest = json.dumps(inputs(), indent=1, sort_keys=True)
    version = hashlib.sha256(manifest.encode()).hexdigest()[:16]
    root = W / "production" / version
    queue = Queue(root, W / "progress.txt", TIMELINE, ORDER)
    atomic(root / "inputs.json", manifest)
    queue.run()
    try:
        if inputs() != json.loads(manifest):
            raise RuntimeError("入力に変更があります。再実行してください。")
        queue.report("音声の合成と時系列順の結合中")
        from sound import master

        master(root)
        queue.assemble(root / "mix3.wav", W / "BUS-001-extended.mp4")
        (root / "mix3.f32").unlink(missing_ok=True)
    except BaseException as exc:
        queue.report(f"結合中断 {type(exc).__name__} {exc}")
        raise


if __name__ == "__main__":
    main()
