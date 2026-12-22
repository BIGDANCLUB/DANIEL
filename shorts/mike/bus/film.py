from stage import *

FRAMES = W / "raw"
FRAMES.mkdir(exist_ok=True)
FPS = 8
LOOK = dict(hook=0.37, roll=0.633, hero=0.61, handle=0.969, verge=0.32, hug=0.84)


def build(n):
    if n in ("hug", "porch"):
        from home import home

        return home()
    from shots import setup

    return setup(n)


def draw(n, mode, values=None):
    a, b = SHOTS[n]
    full = mode == "look"
    if (
        mode == "draft"
        and "--resume" in sys.argv
        and all(
            (FRAMES / f"{i:04}.jpg").exists() for i in range(math.ceil(a * FPS), math.ceil(b * FPS))
        )
    ):
        return
    start = time.perf_counter()
    s = reset(full)
    animate = build(n)
    if not full and n not in (
        "curve",
        "roll",
        "verge",
        "engine",
        "hug",
        "porch",
        "glasses",
        "call",
        "section",
        "plunge",
        "turn",
    ):
        draft_lighting()
    if full and n not in ("porch", "hug", "roll", "curve", "engine", "verge"):
        s.cycles.max_bounces = 1
        s.cycles.samples = 2
    if full and n == "verge":
        s.cycles.samples = 2
        s.cycles.max_bounces = 2
    if mode == "draft":
        frames = [
            (k / FPS, FRAMES / f"{k:04}.jpg") for k in range(math.ceil(a * FPS), math.ceil(b * FPS))
        ]
    else:
        frames = [
            (mix(a, b, u), W / (f"look_{n}.jpg" if full else f"probe_{n}_{int(100 * u)}.jpg"))
            for u in (values or [LOOK.get(n, 0.52)])
        ]
    frozen = None
    for t, path in frames:
        if mode == "draft" and "--resume" in sys.argv and path.exists():
            continue
        tick = time.perf_counter()
        if n == "hug" and t >= ROWS[-1][-1][-1]:
            if mode == "draft" and frozen:
                path.write_bytes(frozen.read_bytes())
                continue
            frozen = path
            t = ROWS[-1][-1][-1]
        state.t = t
        animate(t, (t - a) / (b - a), n)
        dt = render(path)
        print(
            "FRAME",
            n,
            path.name,
            round(dt, 3),
            round(time.perf_counter() - tick, 3),
            round(time.perf_counter() - start, 3),
            flush=True,
        )
        if full:
            with (W / "cost.tsv").open("a") as f:
                print(n, dt, time.perf_counter() - tick, time.perf_counter() - start, file=f)


if __name__ == "__main__":
    for n in sys.argv[2:]:
        if n == "--resume":
            continue
        key, *v = n.split(",")
        draw(key, sys.argv[1], list(map(float, v)))
