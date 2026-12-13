"""30 fps geometry audit. Run separately from the renderer."""

import contact
from finish_hm import *
from collections import defaultdict


def collect(s, cam, w, ss=None):
    c = contact.geometry(s, cam, w, ss)
    c.keep = []
    for i, face in enumerate(getattr(s, "faces3d", [])):
        xy = cam.project(face)
        c.keep.append(("face" + str(i), tuple(np.r_[xy.min(0), xy.max(0)])))
    for mesh in getattr(s, "pets", []):
        if contact.scene in ("roll", "bath"):
            contact.log["sand"].append(float(mesh[:, 2].min() - 0.055))
            low = mesh[mesh[:, 2] < 0.067]
            if len(low):
                contact.log["dish"].append(
                    float(0.2262 - np.hypot(low[:, 0] + 0.034, low[:, 1] + 0.228).max())
                )
        for name, center, axes, size in getattr(s, "ellipsoids", []):
            dist = np.linalg.norm(
                (mesh - center) @ np.linalg.inv(axes).T / size, axis=1
            )
            contact.log[name].append(float((dist.min() - 1) * min(size)))
    return c


def setup():
    contact.setup()
    for module in (contact.acting_hm, contact.shots):
        module.photograph = collect
    original = Scene.oval

    def oval(s, p, size, material, R=I, *args, **kwargs):
        if material in getattr(s, "skin_ids", []):
            s.ellipsoids = getattr(s, "ellipsoids", []) + [
                ("hand", s.origin + s.transform @ p, s.transform @ R, size)
            ]
        original(s, p, size, material, R, *args, **kwargs)

    Scene.oval = oval


def test(i):
    t = i / FPS
    contact.scene = cue(t)[0]
    contact.log = defaultdict(list)
    c = draw(t, 27)
    captions(c, i, FPS)
    rectangles = []
    for label in c.report:
        label["risks"] += check(label["peak"], rectangles)
        rectangles.append((label["text"], label["peak"]))
    return [
        i,
        contact.scene,
        {k: min(v) for k, v in contact.log.items()},
        [x for x in c.report if x["risks"]],
    ]


def audit(stride, jobs):
    with get_context("fork").Pool(jobs, initializer=setup) as pool:
        results = pool.map(test, range(0, COUNT, stride), chunksize=6)
    (FINAL / f"contacts{stride}.json").write_text(json.dumps(results))
    for key in NAMES:
        flags = {}
        problems = []
        for i, k, data, risks in results:
            if k == key:
                for item, d in data.items():
                    if d < -0.0002:
                        flags[item] = round(min(flags.get(item, 0), d), 6)
                if risks:
                    problems.append((i, risks))
        if flags or problems:
            print(key, flags, len(problems), problems[:1])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--stride", type=int, default=1)
    p.add_argument("--jobs", type=int, default=4)
    args = p.parse_args()
    audit(args.stride, args.jobs)
