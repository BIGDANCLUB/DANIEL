"""Sample stills at given seconds: python still_natural.py OUT T [T ...]"""
import sys
from plates import *
from script import shot
out = Path(sys.argv[1]); out.mkdir(exist_ok=True, parents=True)
groups = {}
for x in sys.argv[2:]:
    k = round(float(x) * 24); groups.setdefault(shot(k / 24), []).append(k)
for n, keys in groups.items():
    s, go = configure(n)
    s.render.threads_mode = "FIXED"; s.render.threads = 1
    s.render.resolution_percentage = 50
    s.cycles.samples = min(4, s.cycles.samples)
    a, b = SHOTS[n]
    for k in sorted(keys):
        for j in range(max(math.ceil(a * 24), k - 10), k + 1):
            state.t = t = j / 24
            go(t, (t - a) / (b - a), n)
        s.render.film_transparent = False
        render(out / f"{k/24:06.2f}_{n}.png")
        print("STILL", n, k / 24, flush=True)
