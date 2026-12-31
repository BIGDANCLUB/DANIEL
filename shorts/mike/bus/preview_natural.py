"""Low-resolution strip of one shot: python preview_natural.py OUT CUT [STEP] [FIRST LAST]"""
import sys
from plates import *
out, n = Path(sys.argv[1]), sys.argv[2]
step = int(sys.argv[3]) if len(sys.argv) > 3 else 5
a, b = SHOTS[n]
lo, hi = math.ceil(a * 24), math.ceil(b * 24)
first, last = map(int, sys.argv[4:6]) if len(sys.argv) > 5 else (lo, hi)
s, go = configure(n)
s.render.threads_mode = "FIXED"
s.render.threads = 1
s.render.resolution_percentage = 30
s.cycles.samples = 2
s.render.film_transparent = False
tiles = []
for k in range(lo, last):
    state.t = t = k / 24
    go(t, (t - a) / (b - a), n)
    if k >= first and (k - first) % step == 0:
        p = out / f"_{n}.png"
        render(p)
        im = cv2.imread(str(p))[:, :, :3]
        cv2.putText(im, f"{n} {k}", (4, 14), 0, 0.42, (0, 255, 255), 1)
        tiles.append(im)
(out / f"_{n}.png").unlink()
cols = 10
while len(tiles) % cols:
    tiles.append(np.zeros_like(tiles[0]))
rows = [np.hstack(tiles[i : i + cols]) for i in range(0, len(tiles), cols)]
cv2.imwrite(str(out / f"{n}{'_%d' % first if len(sys.argv) > 5 else ''}.jpg"), np.vstack(rows))
