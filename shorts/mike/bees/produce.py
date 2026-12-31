"""Final frames and cuts. produce.py shoot I/K | label I/K | join   (safe to restart)"""

from script import *
import math, os, shutil, subprocess

HERE = Path(__file__).resolve().parent
FPS = 24
P = W / "production"  # captioned cuts
CLEAN = W / "clean"  # the same cuts without any lettering: keep these
KEYS = {n: range(math.ceil(a * FPS - 1e-6), math.ceil(b * FPS - 1e-6)) for n, (a, b) in SHOTS.items()}
KEYS["end"] = None
KEYS.pop("end")


def shoot(i, k):
    from scenes import build
    import plates
    from encode import encode

    plates.build = build
    P.mkdir(exist_ok=True)
    CLEAN.mkdir(exist_ok=True)
    names = [n for n in SHOTS if n not in closing.NAMES]
    for n in names[i::k] + list(closing.NAMES)[i::k]:  # shared ending last
        if n in closing.NAMES:
            closing.adopt(KEYS, P)
        cut = CLEAN / f"{n}.mp4"
        if cut.exists():
            continue
        plates.draw(n, KEYS[n], P / n)
        encode(n, KEYS[n], P / n, cut, labels=False, crf="9")
        print("CUT", n, flush=True)
        shutil.rmtree(P / n)  # the clean cut is the master now


def label(i, k):
    from label import letter

    P.mkdir(exist_ok=True)
    for n in list(SHOTS)[i::k]:
        src, dst, tmp = CLEAN / f"{n}.mp4", P / f"{n}.mp4", P / f"{n}.part.mp4"
        newest = max(p.stat().st_mtime for p in (src, HERE / "overlay.py", HERE.parent / "kit/cap.py"))
        if dst.exists() and dst.stat().st_mtime > newest:
            continue
        letter(n, KEYS[n], src, tmp)
        tmp.replace(dst)  # a stopped run never leaves half a cut


def join():
    total = sum(len(v) for v in KEYS.values())
    assert [j for v in KEYS.values() for j in v] == list(range(total)), "cuts must tile the film"
    (P / "order.txt").write_text("".join(f"file '{P / (n + '.mp4')}'\n" for n in SHOTS))
    base = ["ffmpeg", "-v", "error", "-y"]
    out = W / "BEE-008.mp4"
    subprocess.run([*base, "-f", "concat", "-safe", "0", "-i", str(P / "order.txt"), "-i", str(W / "mix3.wav"), "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-t", str(total / FPS),
                    "-movflags", "+faststart", str(out)], check=True)
    subprocess.run([*base, "-i", str(out), "-vf", "scale=720:-2:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "copy",
                    "-movflags", "+faststart", str(W / "BEE-008_720p.mp4")], check=True)
    print("JOINED", total, total / FPS)


if __name__ == "__main__":
    if sys.argv[1] == "shoot":
        shoot(*map(int, sys.argv[2].split("/")))
    elif sys.argv[1] == "label":
        label(*map(int, sys.argv[2].split("/")))
    else:
        join()
