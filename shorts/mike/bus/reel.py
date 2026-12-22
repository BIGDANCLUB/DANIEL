"""Third lighting review. All indices lie on the same 24 fps master timeline."""

from script import *
import math

FPS = 24
DIR = W / "review3"
SERIES = "wheel inside roll engine wreck porch react chase catch hug".split()
CHANGED = "curve wheel inside roll engine wreck fumes hero brace release low handle support aid verge call porch react chase catch hug".split()

GESTURES = {
    "handle": (0.712, 0.88, 0.95),
    "release": (0.565, 0.832, 0.986),
    "fumes": (0.65, 0.776, 0.831),
}


def details(n):
    a, b = SHOTS[n]
    return [round((a + x * (b - a)) * FPS) for x in GESTURES.get(n, ())]


def indices(n):
    a, b = SHOTS[n]
    first, end = math.ceil(a * FPS), math.ceil(b * FPS) - 1
    mid = (first + end) // 2
    # Include ignition, impact, lift, reaction, and the previously held part of the embrace.
    centre = {
        "engine": when(4, "flames") + 0.38,
        "roll": when(4, "slams"),
        "catch": a + 0.68 * (b - a),
        "hug": a + 0.66 * (b - a),
    }.get(n, mid / FPS)
    start = max(first, min(round(centre * FPS) - 2, end - 5))
    return [first, mid, end], list(range(start, start + 6)) if n in SERIES else []


def source(n, k):
    return DIR / n / f"{k:04}.jpg"


def queue(args):
    from film import draw

    for arg in args:
        if arg.startswith("-"):
            continue
        n, *vs = arg.split(",")
        (DIR / n).mkdir(exist_ok=True, parents=True)
        a, b = SHOTS[n]
        if vs:
            draw(n, "test", [(a + (b - a) * float(u), DIR / f"{n}_{u}.jpg") for u in vs])
            continue
        keys, run = indices(n)
        keys += details(n)
        if n == "hug" and "--whole" in args:
            keys = list(range(keys[0], keys[-1] + 1))
        frames = [
            (k / FPS, source(n, k))
            for k in sorted(set(keys + run))
            if not ("--resume" in args and source(n, k).exists())
        ]
        if frames:
            draw(n, "review", frames)


if __name__ == "__main__":
    import fcntl

    lock = (W / "review3.lock").open("a")
    fcntl.flock(lock, fcntl.LOCK_EX)
    DIR.mkdir(exist_ok=True)
    queue(sys.argv[1:])
