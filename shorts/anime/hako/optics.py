"""光芒と舞うほこり。箱に対する始点・終点をレンダリング時のカメラに投影する。"""

import cv2
import numpy as np
from mathutils import Vector
from kit import bpy


def finish(path, frame, beams, rain):
    import stage

    if beams or rain:
        cv2.setNumThreads(1)
        sc = bpy.context.scene
        img = cv2.imread(path)
        h, w = img.shape[:2]
        cam = sc.camera
        projection = (
            cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=w, y=h)
            @ cam.matrix_world.inverted()
        )
        shine = np.zeros((h, w), np.float32)
        rng = np.random.default_rng(47)
        for root, a, b, r, intensity in beams:

            def project(pt):
                p = projection @ root.matrix_world @ Vector((*pt, 1))
                return np.array([(1 + p.x / p.w) * w * 0.5, (1 - p.y / p.w) * h * 0.5])

            start, end = project(a), project(b)
            unit = end - start
            width = h * r
            length = np.linalg.norm(unit)
            unit /= max(1, length)
            normal = np.array([unit[1], -unit[0]])
            amount = intensity((frame - 1) / 30)
            for i in range(46):
                d = (rng.random() + frame * 0.0016) % 1
                pt = (
                    start
                    + d * (end - start)
                    + (rng.uniform(-1, 1) + 0.18 * np.sin(i + frame * 0.093)) * normal * width * (1 + d)
                )
                cv2.circle(
                    shine,
                    tuple(pt.astype(int)),
                    max(1, round(h * rng.uniform(0.0005, 0.0023))),
                    amount * rng.uniform(0.24, 1.3),
                    -1,
                )
            if amount <= 0:
                continue
            x, y, rw, rh = cv2.boundingRect(np.float32([start, end]))
            pad = int(4 * width + 2)
            x0, y0 = max(x - pad, 0), max(y - pad, 0)
            x1, y1 = min(w, x + rw + pad), min(h, y + rh + pad)
            if x1 <= x0 or y1 <= y0:
                continue
            yy, xx = np.ogrid[y0:y1, x0:x1]
            dx = (xx - start[0]).astype("f")
            dy = (yy - start[1]).astype("f")
            t = (dx * unit[0] + dy * unit[1]) / length
            v = (dx * normal[0] + dy * normal[1]) / (width * (0.84 + np.maximum(t, 0) * 0.9))
            ray = np.exp(-v * v * 1.35) * 0.64 + 0.19 * np.exp(-v * v * 0.27)
            shine[y0:y1, x0:x1] += amount * (
                ray * np.clip(t * 60 + 1, 0, 1) * np.clip(1 - t, 0, 1) ** 0.74
                + 0.8 * np.exp(-v * v - 350 * t * t)
            )
        if rain:
            drops = np.zeros_like(shine)
            for x, y, s in rng.uniform(0, 1, (475, 3)):
                y = (y + frame * (0.071 + 0.116 * s)) % 1.15 - 0.08
                x = (x - 0.14 * y) % 1
                a = int(w * x), int(h * y)
                b = int(w * (x - 0.005 * s)), int(h * (y + 0.016 + 0.043 * s))
                cv2.line(drops, a, b, 0.07 + 0.23 * s**3, 1)
            img = img.astype("f") + cv2.GaussianBlur(drops, (0, 0), 0.57)[:, :, None] * np.array(
                [255, 216, 187], dtype="f"
            )
        img = img.astype("f") + cv2.GaussianBlur(shine, (0, 0), 0.74)[:, :, None] * np.array(
            [89, 186, 255], dtype="f"
        )
        if not cv2.imwrite(path, np.minimum(255, img).astype("uint8"), [cv2.IMWRITE_PNG_COMPRESSION, 1]):
            raise IOError(path)
    stage.finish(path, frame)
