"""Recreate animated poses and measure the floor, openings and pen clearances."""

import hashlib
import json
from collections import defaultdict

import stage
from film import COUNT, FRAMES, HERE, SCENES, W, beat


def sample(i):
    j, u = beat(i)
    name = SCENES[j]
    animals = []
    original = stage.rabbit

    def capture(*args, **kw):
        a = original(*args, **kw)
        animals.append(a)
        return a

    stage.rabbit = capture
    try:
        s, cam, _fx = stage.scene(name, u, i / 30)
    finally:
        stage.rabbit = original
    entries = []
    for k, a in enumerate(animals):
        x, y, z = a.T
        entries.append(("ground", float(z.min())))
        if name == "set":
            under = z[y > -0.271]
            if under.size:
                entries.append(("under roof", float(0.369 - under.max())))
        if name in ("solid", "rest", "bonk", "wall", "small"):
            entries.append(("mat", float(z.min() - 0.036)))
        if (
            name
            in (
                "stand",
                "run",
                "twist",
                "room",
                "chew",
                "teeth",
                "pile",
                "size",
                "more",
                "jaw",
                "grind",
                "hay",
                "shadow",
                "freeze",
                "prey",
                "again",
                "in",
                "nose",
                "doors",
                "summer",
                "flat",
                "risk",
            )
            or j >= 45
            and name not in ("rewind", "start", "count", "one", "loop")
        ):
            entries.append(
                ("pen", float(min(1.455 - abs(x).max(), 0.946 - abs(y).max())))
            )
        if name in ("social", "slow", "fixed", "pens", "checkpair", "checkslow"):
            entries.append(
                ("divider", float((-x.max() if k == 0 else x.min()) - 0.055))
            )
        if name in ("snack", "corner", "box"):
            entries.append(("tray feet", float(z.min() - 0.046)))
            low = z < 0.093
            entries.append(
                (
                    "tray wall",
                    float(
                        min(
                            0.289 - abs(x[low] - 0.78).max(),
                            0.173 - abs(y[low] - 0.53).max(),
                        )
                    ),
                )
            )
        if name in ("in", "nose", "doors"):
            entries.append(("hideout", min(s.checks["arch"])))
    heads = []
    for h in getattr(s, "heads", []):
        xy = cam.project(h)
        heads.append([*xy.min(0), *xy.max(0)])
    return name, entries, heads


def inspect(step=1):
    stats = defaultdict(list)
    problems = defaultdict(list)
    signature = hashlib.sha256()
    for filename in (
        "geometry.py",
        "stage.py",
        "bunny.py",
        "home.py",
        "scenery.py",
        "film.py",
        "script.py",
        "timing.json",
    ):
        signature.update((HERE / filename).read_bytes())
    cache = W / "geometry" / signature.hexdigest()[:14]
    cache.mkdir(parents=True, exist_ok=True)
    for i in range(0, COUNT, step):
        path = cache / f"{i:06}.json"
        if path.exists():
            name, entries, heads = json.loads(path.read_text())
        else:
            name, entries, heads = sample(i)
            path.with_suffix(".part").write_text(json.dumps([name, entries, heads]))
            path.with_suffix(".part").replace(path)
        actual = FRAMES / f"{i:06}.json"
        if actual.exists() and json.loads(actual.read_text())["heads"] != heads:
            problems[name, "outdated projection"].append(i)
        for key, gap in entries:
            stats[key].append((gap, i, name))
            if gap < -0.00001:
                problems[name, key].append(i)
        if not i % 300:
            print(i, flush=True)
    report = {k: {"tested": len(v), "minimum": min(v)} for k, v in stats.items()}
    report["issues"] = {str(k): v for k, v in problems.items()}
    print({k: [len(v), min(v), max(v)] for k, v in problems.items()})
    print({k: min(v) for k, v in stats.items()})
    if step == 1:
        (W / "geometry.json").write_text(json.dumps(report, indent=2))
        assert not problems, report["issues"]


if __name__ == "__main__":
    import sys

    inspect(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
