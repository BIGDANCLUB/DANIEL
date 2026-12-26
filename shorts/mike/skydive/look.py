"""Fast stills: python look.py OUT_FOLDER shot,0.2,0.8 shot2,0.5  (fractions of the shot)."""
from script import *
from scenes2 import *
import plates

plates.build = build
if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    scale = int(os.environ.get("SCALE", 40))
    for arg in sys.argv[2:]:
        n, *us = arg.split(",")
        try:
            s, animate = plates.configure(n)
            s.render.film_transparent = False
            s.render.resolution_percentage = scale
            s.cycles.samples = 4
            s.render.threads = int(os.environ.get("THREADS_N", 1))
            a, b = SHOTS[n]
            for u in map(float, us or ["0.5"]):
                state.t = t = a + (b - a) * u
                tic = time.time()
                animate(t, u, n)
                render(out / f"{n}_{int(u*100):02d}.png")
                print(n, u, round(time.time() - tic, 1), flush=True)
        except Exception:
            import traceback; print("FAIL", n); traceback.print_exc()
