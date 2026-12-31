"""Rough 24 fps film of a few shots, with effects and lettering. Run inside an episode folder.
motion.py draw DIR shot ...  |  motion.py film DIR OUT.mp4 shot ...   (restarts where it stopped)"""
import sys, os, math
sys.path.insert(0, os.getcwd())
from script import *
FPS = 24
keys = lambda n: range(math.ceil(SHOTS[n][0] * FPS - 1e-6), math.ceil(SHOTS[n][1] * FPS - 1e-6))
D = Path(sys.argv[2])
if sys.argv[1] == "draw":
    from scenes import *
    import plates
    plates.build = build
    D.mkdir(exist_ok=True, parents=True)
    for n in sys.argv[3:]:
        s, animate = plates.configure(n)
        s.render.film_transparent = False
        s.render.resolution_percentage = 36
        s.cycles.samples = 3
        s.render.threads = 2
        a, b = SHOTS[n]
        for j in keys(n):
            state.t = t = j / FPS
            animate(t, (t - a) / (b - a), n)
            if not (D / f"{j:04}.png").exists():
                render(D / f"{j:04}.png")
        print("DONE", n, flush=True)
else:
    from overlay import *
    import subprocess
    ks = [j for n in sys.argv[4:] for j in keys(n)]
    cmd = f"ffmpeg -v error -y -f rawvideo -s 540x960 -pixel_format rgb24 -r {FPS} -i - -ss {ks[0] / FPS} -i {W / 'mix3.wav'} -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -shortest {sys.argv[3]}"
    with subprocess.Popen(cmd.split(), stdin=subprocess.PIPE) as p:
        for j in ks:
            im = Image.open(D / f"{j:04}.png").convert("RGB").resize((720, 1280), 3)
            p.stdin.write(cv2.resize(process(np.asarray(im), j / FPS, False), (540, 960), interpolation=cv2.INTER_AREA).tobytes())
