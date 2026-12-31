"""Low quality moving preview. draft.py shoot PART/PARTS | draft.py join OUT.mp4"""
from script import *
import math, os

FPS = 8
D = W / "draft"
KEYS = {n: range(math.ceil(a * FPS), math.ceil(b * FPS)) for n, (a, b) in SHOTS.items()}
if __name__ == "__main__" and sys.argv[1] == "shoot":
    from scenes import *
    import plates

    plates.build = build
    D.mkdir(exist_ok=True)
    closing.preview(SHOTS, KEYS, D)
    i, k = map(int, sys.argv[2].split("/"))
    names = sys.argv[3:] or sorted(SHOTS, key=lambda n: -len(KEYS[n]))[i::k]
    for n in names:
        if all((D / f"{j:04}.png").exists() for j in KEYS[n]):
            continue
        s, animate = plates.configure(n)
        s.render.film_transparent = False
        s.render.resolution_percentage = 50
        s.cycles.samples = 3
        s.render.threads = 2
        a, b = SHOTS[n]
        for j in KEYS[n]:
            state.t = t = j / FPS
            animate(t, (t - a) / (b - a), n)
            render(D / f"{j:04}.png")
        print("DONE", n, flush=True)
elif __name__ == "__main__":
    from overlay import *
    import subprocess

    cmd = f"ffmpeg -v error -y -f rawvideo -s 360x640 -pixel_format rgb24 -r {FPS} -i - -i {W/'mix3.wav'} -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart {sys.argv[2]}"
    with subprocess.Popen(cmd.split(), stdin=subprocess.PIPE) as p:
        for j in range(math.ceil(END * FPS)):
            im = np.asarray(Image.open(D / f"{j:04}.png").convert("RGB"))
            p.stdin.write(process(im, j / FPS).tobytes())
        p.stdin.close()
        p.wait()
