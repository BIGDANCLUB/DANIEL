"""Geometry checks on the actual animated skin and fitted hardware."""

from film import WORK, DURATION, CHANGES, BOWL, P, stage, camera, cue
from house import rod, CAP_HALF, RAMP_RUN, RAMP_RISE
from look import vec, rx, rz
import numpy as np
import json


def sample_contact(sec, w=1080):
    t = cue(sec)
    c, p, rig, v, head = stage(t, w, inspect=True)
    base, tip = rod(c) if c.roof is not None else (None, None)
    result = {}
    if 126.8 <= t <= 133.8:
        # Check rod jacket on its centreline, in wall and lid coordinates.
        shaft = np.linspace(base, tip, 101)[:-4]
        result["rod_wall"] = min(shaft[:, 0]) + c.width / 2 - 0.073 - 0.016
        pivot = vec(0, c.depth + 0.022, c.top - c.depth * c.pitch + 0.008)
        local = (shaft - pivot) @ rx(c.roof).T + pivot
        result["rod_lid"] = (
            min(c.top - c.lining - 0.009 - c.pitch * local[:, 1] - local[:, 2]) - 0.011
        )
        result["rod_divider"] = c.split - CAP_HALF - 0.016 - max(shaft[:, 0])
        result["length"] = np.linalg.norm(tip - base)
    if v is None:
        return result, {}
    x, y, z = v.T
    r, pos, angle, s = rig
    cam = camera(t)
    face = cam.project(head)
    result["head_x"], result["head_y"] = face
    result["head_bottom"] = face[1] + 0.15 * 1080 / cam.span
    projected = cam.project(v[::8] + p)
    result["left"], result["right"], result["bottom"] = (
        min(projected[:, 0]),
        max(projected[:, 0]),
        max(projected[:, 1]),
    )

    def rect(x0, x1, y0, y1):
        return np.maximum.reduce([x0 - x, x - x1, y0 - y, y - y1]).min()

    if 12.54 < t < 151.5 or 158.3 <= t < 163:
        X = c.width / 2
        W = c.opening / 2
        L = 0.042 + (c.lining + 0.008 if c.lining else 0)
        result["wall"] = min(
            rect(-X, c.entry - W, -0.032, L),
            rect(c.entry + W, X, -0.032, L),
            rect(-X, -X + L, 0, c.depth),
            rect(X - L, X, 0, c.depth),
            rect(-X, X, c.depth - L, c.depth),
        )
        if c.divider:
            result["divider"] = rect(
                c.split - CAP_HALF, c.split + CAP_HALF, 0.042, c.divider + 0.019
            )
        if c.height > 0.75:
            mask = (y >= -0.04) & (y < L) & (abs(x - c.entry) < W)
            if mask.any():
                result["lintel"] = c.floor + c.sill + c.doorway - max(z[mask])
                if c.sill:
                    mask &= y >= (0 if c.ramp else -0.04)
                    if mask.any():
                        result["sill"] = min(z[mask]) - c.floor - c.sill
        interior = (y >= L) & (y < c.depth) & (abs(x) < X)
        ground = np.where(interior, c.bed, 0)
        if c.ramp:
            on_ramp = (abs(x - c.entry) < W) & (y < 0) & (y >= -RAMP_RUN)
            ground[on_ramp] = RAMP_RISE * (1 + y[on_ramp] / RAMP_RUN)
        result["floor"] = min(z - ground)
        if 105.6 < t < 109.32 and c.flap:
            for index, (side, a) in enumerate(zip([-1, 1], c.flap)):
                u = (
                    v - vec(c.entry + side * W / 2, 0.01, c.floor + c.sill + c.doorway)
                ) @ rx(a)
                result[f"leaf{index}"] = np.maximum.reduce(
                    [
                        abs(u[:, 0]) - W / 2 + 0.0025,
                        abs(u[:, 1]) - 0.006,
                        abs(u[:, 2] + 0.31) - 0.304,
                    ]
                ).min()
        if 133.9 < t < 151.48:
            d = v + p - BOWL
            radius = np.linalg.norm(d[:, :2], axis=1)
            result["rim"] = np.maximum.reduce(
                [radius - 0.135, 0.099 - radius, d[:, 2] - 0.103]
            ).min()
            result["tongue_water"] = np.min(d[radius < 0.1, 2], initial=1) - 0.084
    if t < 12.1 or t > 163.5:
        result["beam"] = 0.677 - np.max(v[y + P[1] > 1.609, 2], initial=0)
    if 152.2 < t < 157.68:
        result["backdoor"] = 4.7 - max(y + P[1])
    pads = {}
    for key, foot in r.paws.items():
        q = pos + rz(angle) @ foot
        surface = pos[2] + (s(foot.reshape(1, 3))[0] if s else 0)
        if abs(q[2] - surface) < 0.00001:
            pads[str(key)] = q
    return result, pads


def audit(seconds, w=1080):
    rows = []
    prev = {}
    last = -10
    for index, sec in enumerate(seconds):
        if index % 100 == 0:
            print("sample", round(sec, 2), flush=True)
        row, pads = sample_contact(sec, w)
        row["time"] = sec
        if (
            prev
            and sec - last < 0.08
            and not any(cue(last) < q <= cue(sec) for q in CHANGES)
        ):
            row["drift"] = max(
                [
                    np.linalg.norm((pads[k] - prev[k])[:2])
                    for k in prev.keys() & pads.keys()
                ]
                + [0]
            )
        rows.append(row)
        prev = pads
        last = sec
    return rows


if __name__ == "__main__":
    import sys

    fps = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    times = [i / fps for i in range(round(DURATION * fps))]
    if "--parts" in sys.argv:
        times = [
            t
            for t in times
            if any(
                a <= t <= b
                for a, b in [
                    (65.63, 71.98),
                    (85.30, 94.60),
                    (105.16, 109.31),
                    (126.91, 133.71),
                    (142.20, 145.30),
                    (149.60, 151.23),
                ]
            )
        ]
    (WORK / "final").mkdir(exist_ok=True)
    rows = audit(times)
    (WORK / f"final/contact{fps}.json").write_text(json.dumps(rows))
    for k in sorted(set().union(*rows)):
        values = [(r[k], round(r["time"], 3)) for r in rows if k in r]
        print(k, min(values), max(values), [s for n, s in values if n < -0.0001][:30])
