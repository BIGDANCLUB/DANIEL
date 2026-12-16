"""GF-008 local raster variant. Never replace the shared doghouse library."""

import os

from studio import HERE, W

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
    # Restrict large triangle bounding boxes to the covered scanlines.
    # Leave the original barycentric, z and edge tests untouched.
    loop = """for (int y = y0; y <= y1; y++)
          for (int x = x0; x <= x1; x++) {"""
    assert src.count(loop) == 1
    src = src.replace(
        loop,
        """for (int y = y0; y <= y1; y++) {
          int left=x0,right=x1;
          if(x1-x0>54) {
            auto clip=[&](float slope,float intercept) {
              if (fabsf(slope)<1e-10f) return;
              float boundary = a.x + (-.0001f-intercept)/slope;
              if(slope>0) left=max(left,(int)floorf(min(boundary,float(w+3)))-2);
              else right=min(right,(int)ceilf(max(boundary,-3.f))+2);
            };
            clip(ux,uy*(y-a.y)); clip(vx,vy*(y-a.y));
            clip(-ux-vx,1.f-(uy+vy)*(y-a.y));
          }
          for (int x = left; x <= right; x++) {""",
    ).replace(
        "A.mark * (1 - u - v) + B.mark * u + C.mark * v};",
        "A.mark * (1 - u - v) + B.mark * u + C.mark * v}; }",
    )
    # Export premultiplied BGRA for the fish layer. Keep paint unchanged for the ensemble.
    layer = src[src.index('extern "C" void paint') :].replace(
        "void paint", "void fish_layer"
    )
    layer = layer.replace("out[3 * i + k]", "out[4 * i + 2 - k]").replace(
        "out[3 * (y * w + x) + k]", "out[4 * (y * w + x) + 2 - k]"
    )
    layer = layer.replace(
        "if (alpha > 0)",
        "out[4*(y*w+x)+3] = buf[y*w+x].mat ? 255 : round(255*alpha); if (alpha > 0)",
    )
    src += "\n" + layer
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
