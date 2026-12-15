"""RB-006 local raster variant. Never replace the shared doghouse library."""

import os

from bunny import HERE, W

# isort: split
# The episode bootstrap above makes the shared rendering modules importable.

import ctypes as ct
import hashlib
import subprocess

import look

FIX = W / "fix"
FIX.mkdir(exist_ok=True)


def board_ids(s):
    return getattr(s, "boards", set())


def build():
    src = look.SRC.read_text()
    anchor = "if (m.group != other.group || dist > max(6.f, cam.scale * .008f))"
    assert src.count(anchor) == 1
    # A large depth step parallel to the board is not a silhouette. Test
    # separation along the face normal, preserving edges between parallel boards.
    src = src.replace(
        anchor,
        """
            if (m.cast == 2 && q.mat == r.mat && q.norm.dot(r.norm) > .99999f) {
              V step = (abs(d) == 1 ? cam.x : cam.y) * (d < 0 ? -1.f : 1.f);
              if (abs(q.norm.dot(step - cam.z * dist)) < .01f)
                continue;
            }
            """ + anchor,
    )
    src += "\n" + (HERE.parent / "birdhouse/wood.cpp").read_text()
    target = FIX / ("wood_" + hashlib.sha256(src.encode()).hexdigest()[:16] + ".so")
    if not target.exists():
        part = target.with_suffix(f".{os.getpid()}.so")
        subprocess.run(
            [
                "g++",
                "-std=c++17",
                "-O3",
                "-ffast-math",
                "-fopenmp",
                "-shared",
                "-fPIC",
                "-x",
                "c++",
                "-",
                "-o",
                str(part),
            ],
            input=src.encode(),
            check=True,
            env=dict(os.environ, TMPDIR=str(FIX)),
        )
        part.replace(target)
    lib = ct.CDLL(str(target))
    lib.paint.restype = None
    lib.wood_mask.restype = None
    return lib


LIB = build()


def prepare(s):
    look.native = LIB
    for i in board_ids(s):
        # Both 1 and 2 enable shadow casting. Only 2 marks a board.
        s.materials[i][-1] = 2


def audit(s, cam, im, labels):
    """Same coverage pass as BH-004, after rendering, before PNG compression."""
    import numpy as np
    from look import ptr

    ids = board_ids(s)
    if not ids:
        return [0, 0, 0]
    for key, faces in enumerate(s.faces, 1):
        faces[:, 3] = key if faces[0, 3] in ids else 0
    m = np.zeros((1920, 1080), np.uint8)
    v, f, _ = s.arrays()
    camera = np.asarray(cam.data(1080 / cam.span), np.float32)
    LIB.wood_mask(ptr(v), len(v), ptr(f), len(f), ptr(camera), 1080, 1920, ptr(m))
    for label in labels:
        x, y, r, b = map(round, label["peak"])
        m[max(0, y - 12) : b + 13, max(0, x - 12) : r + 13] = 0
    rgb = np.asarray(im)
    filled = np.zeros(1, np.int32)
    count = LIB.black_pixels(ptr(m), ptr(rgb), 1080, 1920, ptr(filled))
    return [count, int(np.count_nonzero(m)), int(filled[0])]
