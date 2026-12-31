"""Lettered contact sheets of the 8 fps draft. Run inside an episode folder.
draftview.py OUT_PREFIX EVERY [shot ...]"""
import sys, os, math
sys.path.insert(0, os.getcwd())
from overlay import *
import cv2

D = W / "draft"
every = int(sys.argv[2])
only = set(sys.argv[3:])
tiles = []
for n, (a, b) in SHOTS.items():
    if n in "porch react chase catch hug".split() or only and n not in only:
        continue
    ks = list(range(math.ceil(a * 8 - 1e-6), math.ceil(b * 8 - 1e-6)))
    for q, j in enumerate(ks[:: every] if len(ks) > every else [ks[0], ks[-1]]):
        p = D / f"{j:04}.png"
        im = np.asarray(Image.open(p).convert("RGB")) if p.exists() else np.zeros((640, 360, 3), "u1")
        x = cv2.resize(np.ascontiguousarray(process(im, j / 8)), (200, 356), interpolation=cv2.INTER_AREA)
        cv2.putText(x, f"{n} {j/8:.1f}", (4, 350), 0, 0.42, (0, 0, 0), 3)
        cv2.putText(x, f"{n} {j/8:.1f}", (4, 350), 0, 0.42, (255, 255, 255), 1)
        tiles.append(x)
P = 40
for i in range(0, len(tiles), P):
    T = tiles[i : i + P]
    T += [np.zeros_like(T[0])] * (-len(T) % 10)
    big = np.vstack([np.hstack(T[k : k + 10]) for k in range(0, len(T), 10)])
    cv2.imwrite(f"{sys.argv[1]}{i // P}.jpg", big[:, :, ::-1], [1, 88])
print(len(tiles))
