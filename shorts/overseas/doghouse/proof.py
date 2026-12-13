"""Geometry checks on the actual animated skin and fitted hardware."""

from film import HERE, WORK, DURATION, CHANGES, P, stage, camera, cue
from effects import BOWL
from edit import clip, cut_at
from house import rod, CAP_HALF, RAMP_RUN, RAMP_RISE
from look import vec, rx, rz
import numpy as np
import json
import hashlib


def sample_contact(sec, w=1080):
    t = cue(sec)
    c, p, rig, v, head = stage(t, w, inspect=True)
    base, tip = rod(c) if c.roof is not None else (None, None)
    result = {}
    if c.stay and base is not None:
        # Check rod jacket on its centreline, in wall and lid coordinates.
        shaft = np.linspace(base, tip, 101)[:-4]
        result["rod_wall"] = min(shaft[:, 0]) + c.width / 2 - 0.073 - 0.016
        pivot = vec(0, c.depth + 0.022, c.top - c.depth * c.pitch + 0.008)
        local = (shaft - pivot) @ rx(c.roof).T + pivot
        result["rod_lid"] = (
            min(c.top - c.lining - 0.009 - c.pitch * local[:, 1] - local[:, 2]) - 0.011
        )
        if c.divider:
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
    mesh = cam.project(r.mesh)
    result["head_box"] = [*mesh.min(0), *mesh.max(0)]
    projected = cam.project(v[::8] + p)
    result["left"], result["right"], result["bottom"] = (
        min(projected[:, 0]),
        max(projected[:, 0]),
        max(projected[:, 1]),
    )

    def rect(x0, x1, y0, y1):
        return np.maximum.reduce([x0 - x, x - x1, y0 - y, y - y1]).min()

    if not 158.95 <= t < 162:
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
        if c.roof == 0 and not c.section and interior.any():
            result["ceiling"] = min(
                c.top - c.pitch * y[interior] - c.lining - 0.009 - z[interior]
            )
        ground = np.where(interior, c.bed, 0)
        if c.ramp:
            on_ramp = (abs(x - c.entry) < W) & (y < 0) & (y >= -RAMP_RUN)
            ground[on_ramp] = RAMP_RISE * (1 + y[on_ramp] / RAMP_RUN)
        result["floor"] = min(z - ground)
        if c.flap:
            for index, (side, a) in enumerate(zip([-1, 1], c.flap)):
                u = (
                    v - vec(c.entry + side * W / 2, 0.01, c.floor + c.sill + c.doorway)
                ) @ rx(a)
                result[f"leaf{index}"] = np.maximum.reduce(
                    [
                        abs(u[:, 0]) - W / 2 + 0.0025,
                        abs(u[:, 1]) - 0.006,
                        abs(u[:, 2] + 0.31 * c.flap_length)
                        - (0.31 * c.flap_length - 0.006),
                    ]
                ).min()
        if 49 <= t < 55.34 or 166 <= t < 168 or 9.48 <= t < 11.39:
            # Main frozen panel, before it slides out.
            result["blanket"] = np.maximum.reduce(
                [abs(x - 0.261) - 0.387, abs(y - 0.621) - 0.4505, z - c.floor - 0.0225]
            ).min()
        if 138.94 <= t < 148.87:
            d = v + p - BOWL
            radius = np.linalg.norm(d[:, :2], axis=1)
            result["rim"] = np.maximum.reduce(
                [radius - 0.135, 0.099 - radius, d[:, 2] - 0.103]
            ).min()
            if 140.37 <= t < 142.63:
                result["ice"] = np.min(d[radius < 0.1, 2], initial=1) - 0.092
            if 145.33 <= t:
                result["tongue_water"] = np.min(d[radius < 0.1, 2], initial=1) - 0.084
    if 158.95 <= t < 161.91:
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
            and (clip(last) == clip(sec) or not cut_at(sec))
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


def portion(job):
    """Retain one frame of overlap so planted feet are checked across chunks."""
    a, b, fps, directory, resume = job
    path = directory / f"{fps}_{a:05}_{b:05}.json"
    if resume and path.exists():
        return json.loads(path.read_text())
    rows = audit([i / fps for i in range(max(0, a - 1), b)])
    if a:
        rows = rows[1:]
    temp = path.with_suffix(".part")
    temp.write_text(json.dumps(rows))
    temp.replace(path)
    return rows


if __name__ == "__main__":
    import argparse
    from multiprocessing import Pool

    parser = argparse.ArgumentParser()
    parser.add_argument("fps", nargs="?", type=int, default=3)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    fps = args.fps
    count = round(DURATION * fps)
    # Never trust sample files from an older edit, rig or collision model.
    inputs = [
        "proof.py",
        "edit.py",
        "film.py",
        "motion.py",
        "dog.py",
        "pup.py",
        "house.py",
        "acting.py",
        "timing.json",
        "effects.py",
        "look.py",
        "raster.cpp",
    ]
    version = hashlib.sha256(
        b"".join((HERE / name).read_bytes() for name in inputs)
    ).hexdigest()[:12]
    cache = WORK / "doghouse_v4" / "contact" / version
    cache.mkdir(exist_ok=True, parents=True)
    jobs = [
        (i, min(count, i + 150), fps, cache, args.resume) for i in range(0, count, 150)
    ]
    with Pool(args.jobs) as pool:
        rows = [r for part in pool.imap(portion, jobs) for r in part]
    assert len(rows) == count
    (WORK / f"doghouse_v4/contact{fps}.json").write_text(json.dumps(rows))
    for k in sorted(set().union(*rows) - {"head_box"}):
        values = [(r[k], round(r["time"], 3)) for r in rows if k in r]
        print(k, min(values), max(values), [s for n, s in values if n < -0.0001][:30])
    solids = {
        "wall",
        "sill",
        "lintel",
        "floor",
        "ceiling",
        "blanket",
        "divider",
        "rim",
        "ice",
        "rod_lid",
        "rod_wall",
        "rod_divider",
        "leaf0",
        "leaf1",
        "backdoor",
    }
    bad = [
        (r["time"], k, v)
        for r in rows
        for k, v in r.items()
        if (k in solids and v < -0.0001) or (k == "drift" and v > 0.0001)
    ]
    assert not bad, bad[:15]
