"""Short-range, motion-compensated temporal filtering of Cycles images before rain and typography."""

import numpy as np
import cv2
import time

cv2.setNumThreads(1)


def motion(a, b):
    h, w = a.shape[:2]
    small = lambda c: cv2.resize(
        cv2.cvtColor(c, cv2.COLOR_RGB2GRAY), (w // 2, h // 2), interpolation=cv2.INTER_AREA
    )
    flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)

    def calc(a, b):
        return cv2.resize(flow.calc(a, b, None), (w, h)) * 2

    x, y = small(a), small(b)
    return calc(x, y), calc(y, x)


def warp(frame, field):
    return cv2.remap(frame, field, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def align(a, b, flow, back, xy):
    field = xy + flow
    # Reject occluded pixels, mismatched edges, the fire front and strobing lights.
    error = flow + warp(back, field)
    match = warp(b, field)
    d = cv2.absdiff(a, match).max(2).astype("f")
    weight = np.exp(-np.sum(error**2, 2) / 3.2 - (d / 20) ** 2)
    weight *= np.clip(1 - (cv2.blur(d, (5, 5)) / 26) ** 2, 0, 1)
    return match, weight, field


def stabilize(seq):
    """Do not include a neighbouring cut in seq. No recursion or feedback from filtered images."""
    h, w = seq[0].shape[:2]
    xy = np.indices((w, h), dtype="f").transpose(2, 1, 0).copy()
    pairs = [motion(a, b) for a, b in zip(seq, seq[1:])]
    clean = []
    for i, frame in enumerate(seq):
        acc = frame.astype("f")
        total = np.ones((h, w), "f")
        for j in (i - 1, i + 1):
            if j < 0 or j >= len(seq):
                continue
            fw, bw = pairs[min(i, j)]
            if j < i:
                fw, bw = bw, fw
            neighbour, weight, _ = align(frame, seq[j], fw, bw, xy)
            weight *= 0.79
            acc += neighbour * weight[:, :, None]
            total += weight
        clean.append(np.uint8(np.round(acc / total[:, :, None])))
    return clean, measure(seq, clean, pairs, xy)


def measure(seq, clean, pairs, xy):
    """Evaluate exactly the same trackable regions with the original flow in both passes."""
    stats = []
    gray = lambda x: cv2.cvtColor(x, cv2.COLOR_RGB2GRAY).astype("f")
    for i, (fw, bw) in enumerate(pairs):
        _, w, field = align(seq[i], seq[i + 1], fw, bw, xy)
        mask = w > 0.36
        mask[:6] = mask[-6:] = False
        mask[:, :6] = mask[:, -6:] = False
        row = [mask.mean()]
        for clip in (seq, clean):
            delta = gray(clip[i]) - warp(gray(clip[i + 1]), field)
            low = cv2.GaussianBlur(delta, (0, 0), 2.25)
            fine = delta - low
            row.extend(
                [
                    np.abs(delta[mask]).mean(),
                    np.abs(fine[mask]).mean(),
                    np.abs(low[mask]).mean(),
                    np.percentile(np.abs(delta[mask]), 95),
                ]
            )
        stats.append(row)
    return np.array(stats).tolist()


def stream(frames):
    """Three-frame window, bounded memory for a full-resolution continuous shot."""
    frames = iter(frames)
    prev = None
    a = next(frames)
    h, w = a.shape[:2]
    xy = np.indices((w, h), dtype="f").transpose(2, 1, 0).copy()
    import itertools

    for b in itertools.chain(frames, [None]):
        acc = a.astype("f")
        total = np.ones((h, w), "f")
        if b is not None:
            fw, bw = motion(a, b)
        for valid, forward in [(prev is not None, False), (b is not None, True)]:
            if not valid:
                continue
            args = (a, b, fw, bw, xy) if forward else (a, prev, last_bw, last_fw, xy)
            neighbour, weight, _ = align(*args)
            weight *= 0.79
            acc += neighbour * weight[:, :, None]
            total += weight
        yield np.uint8(np.round(acc / total[:, :, None]))
        if b is not None:
            last_fw, last_bw = fw, bw
        prev, a = a, b
