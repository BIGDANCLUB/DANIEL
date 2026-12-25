"""Colour repair for the national photo in the mountains: blue air light off, one white balance, and an even tone across the patchwork of flights."""
import numpy as np
from PIL import Image
from scipy import ndimage


def balance(M, black, gain):
    L = (M.astype(np.float32) / 255) ** 2.2; L = np.maximum(L - np.array(black, np.float32), .0012) * np.array(gain, np.float32)
    return (np.clip(L, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)


def even(M, mpp, target, radius=250, strength=.62):
    k = max(1, int(round(25 / mpp))); H, W = M.shape[:2]; S = (np.asarray(Image.fromarray(M).resize((W // k, H // k), Image.BOX)).astype(np.float32) / 255) ** 2.2
    L = ndimage.gaussian_filter(S, (radius / (mpp * k),) * 2 + (0,)); r = np.clip((np.array(target) + .006) / (L + .006), .35, 2.6) ** strength; out = np.empty_like(M)
    for c in range(3): out[..., c] = np.clip(M[..., c].astype(np.float32) * np.asarray(Image.fromarray((r[..., c] ** (1 / 2.2)).astype(np.float32)).resize((W, H), Image.BILINEAR)), 0, 255)
    return out


def balance_where_blue(M, mpp, black, gain):
    """Only the veiled flights need the correction; the others in the patchwork are left alone."""
    k = max(1, int(round(25 / mpp))); H, W = M.shape[:2]; S = (np.asarray(Image.fromarray(M).resize((W // k, H // k), Image.BOX)).astype(np.float32) / 255) ** 2.2
    L = ndimage.gaussian_filter(S, (60 / (mpp * k),) * 2 + (0,)); w = np.clip((L[..., 2] / (L[..., 0] + .002) - .85) / .25, 0, 1).astype(np.float32); w = np.asarray(Image.fromarray(w).resize((W, H), Image.BILINEAR))[..., None]
    return (balance(M, black, gain) * w + M * (1 - w)).astype(np.uint8)
