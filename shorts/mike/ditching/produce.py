"""Final frames and cuts. produce.py shoot I/K | produce.py join   (safe to restart)"""

from script import *
import math, os, shutil, subprocess

FPS = 24
P = W / "production"
KEYS = {n: range(math.ceil(a * FPS - 1e-6), math.ceil(b * FPS - 1e-6)) for n, (a, b) in SHOTS.items()}
KEYS["end"] = None
KEYS.pop("end")


def shoot(i, k):
    from scenes import build
    import plates
    from encode import encode

    plates.build = build
    P.mkdir(exist_ok=True)
    names = [n for n in SHOTS if n not in closing.NAMES]
    for n in names[i::k] + list(closing.NAMES)[i::k]:  # shared ending last
        if n in closing.NAMES:
            closing.adopt(KEYS, P)
        cut = P / f"{n}.mp4"
        if cut.exists():
            continue
        plates.draw(n, KEYS[n], P / n)
        encode(n, KEYS[n], P / n, cut)
        print("CUT", n, flush=True)
        # Finished cuts are lossless enough to keep; raw frames go only when space runs short.
        if shutil.disk_usage(P).free < 1.6e9:
            shutil.rmtree(P / n)


def join():
    total = sum(len(v) for v in KEYS.values())
    assert [j for v in KEYS.values() for j in v] == list(range(total)), "cuts must tile the film"
    (P / "order.txt").write_text("".join(f"file '{P / (n + '.mp4')}'\n" for n in SHOTS))
    base = ["ffmpeg", "-v", "error", "-y"]
    out = W / "DIT-005.mp4"
    subprocess.run([*base, "-f", "concat", "-safe", "0", "-i", str(P / "order.txt"), "-i", str(W / "mix3.wav"), "-map", "0:v", "-map", "1:a",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-t", str(total / FPS),
                    "-movflags", "+faststart", str(out)], check=True)
    subprocess.run([*base, "-i", str(out), "-vf", "scale=720:-2:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "copy",
                    "-movflags", "+faststart", str(W / "DIT-005_720p.mp4")], check=True)
    print("JOINED", total, total / FPS)


if __name__ == "__main__":
    if sys.argv[1] == "shoot":
        shoot(*map(int, sys.argv[2].split("/")))
    else:
        join()
