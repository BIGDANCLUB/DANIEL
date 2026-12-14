"""BH-004 local raster variant. Never replace the shared doghouse library."""

import ctypes as ct
import hashlib
import subprocess
from birds import HERE, W, os
import look

FIX = W / "fix"
FIX.mkdir(exist_ok=True)
BOARDS = {"ffbb69", "f5a55c", "c1723e", "ffbf72", "f1a052", "24998d"}


def board_ids(s):
    return {
        i
        for (col, _, width, *rest), i in s._paint_ids.items()
        if col in BOARDS or (col == "a16244" and width == 0.9)
    }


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
    src += "\n" + (HERE / "wood.cpp").read_text()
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
