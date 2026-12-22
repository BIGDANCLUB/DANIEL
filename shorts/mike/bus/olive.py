"""D65 Lab on sRGB. Grade with material coverage, not a chroma key."""

from script import W
import numpy as np
import cv2
from functools import lru_cache

cv2.setNumThreads(1)


def light_cloth(lab):
    lo, hi = np.percentile(lab[:, 0], (60, 90))
    L, a, b = lab[(lab[:, 0] >= lo) & (lab[:, 0] <= hi)].mean(0, dtype=float)
    return np.array([L, a, b, np.degrees(np.arctan2(b, a)) % 360, np.hypot(a, b)])


@lru_cache
def reference(angle):
    rgb = cv2.imread(str(W.parent / f"turn/source/mike_{angle:03d}.png"))[:, :, ::-1]
    fg = ((np.ptp(rgb, axis=2) > 29) | (rgb.mean(2) < 153)).astype("uint8")
    _, idx, stats, _ = cv2.connectedComponentsWithStats(fg)
    y = np.nonzero(idx == (stats[1:, 4].argmax() + 1))[0]
    unit = np.ptp(y) / 188
    z, x = np.indices(rgb.shape[:2])
    x = abs(x - 512) / unit
    z = (y.max() - z) / unit
    roi = (
        ((x > 3) & (x < 16) & (z >= 138) & (z < 149))
        | ((x > 19) & (x < 26) & (z >= 143) & (z < 148))
        | ((x < 14) & (z >= 118) & (z < 133))
    )
    return light_cloth(cv2.cvtColor(rgb[roi, None].astype("f") / 255, cv2.COLOR_RGB2Lab)[:, 0])


if __name__ == "__main__":
    print(reference(0), reference(180))


def read_mask(folder, k):
    path = folder / f"{k}.matte.png"
    if path.exists():
        return cv2.imread(str(path))[:, :, ::-1]


def finish(rgb, masks, n):
    if masks is None:
        return rgb
    # Fixed transform throughout the take. Preserve value contrast from soot, seams and folds.
    weights = cv2.resize(masks, rgb.shape[1::-1])[:, :, :2].astype("f") / 255
    if n not in ("catch", "hug", "call"):
        weights[:, :, 1] = 0
    on = weights.max(2) > 0.005
    if not on.any():
        return rgb
    cloth, skin = weights[on].T
    lab = cv2.cvtColor(rgb[on, None].astype("f") / 255, cv2.COLOR_RGB2Lab)
    l, a, b = lab[:, 0].T
    cl = np.clip(l / 16, 0, 1)
    val = l * 0.82 + 4.6 * cl - 0.22 * np.maximum(l - 31, 0)
    warmth = np.clip((l - 3) / 23, 0, 1) * np.clip((96 - l) / 20, 0, 1)
    a += cloth * ((-0.91 + 0.64 * np.tanh((a + 0.7) / 10)) * cl - a) + skin * warmth * (
        1.65 - 0.18 * np.maximum(0, a - 10)
    )
    b += cloth * ((10.86 + 1.45 * np.tanh((b - 11) / 10)) * cl - b) + skin * warmth * np.clip(
        (10.5 if n == "call" else 8.6) - b * 0.29, 0, 11
    )
    l += cloth * (val - l) + skin * warmth * 1.45
    rgb[on] = np.rint(cv2.cvtColor(lab, cv2.COLOR_Lab2RGB)[:, 0] * 255).astype("uint8")
    return rgb


def measure(rgb, masks):
    if masks is None:
        return
    cloth = cv2.resize(masks[:, :, 0], rgb.shape[1::-1]) >= 248
    inner = cv2.erode(cloth.astype("uint8"), np.ones((7, 7), "uint8")) > 0
    if inner.sum() < 80:
        inner = cloth
    if inner.sum() < 10:
        return
    lab = cv2.cvtColor(rgb[inner, None].astype("f") / 255, cv2.COLOR_RGB2Lab)[:, 0]
    return [int(inner.sum()), *map(float, light_cloth(lab))]
