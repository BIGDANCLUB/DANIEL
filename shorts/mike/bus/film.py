from stage import *

FRAMES = W / "raw3"
FRAMES.mkdir(exist_ok=True)
FPS = 8
STILLS = W / "stills3"
STILLS.mkdir(exist_ok=True)
LOOK = dict.fromkeys(SHOTS, 0.52)
LOOK.update(
    hook=0.38,
    button=0.87,
    turn=0.86,
    plunge=0.47,
    curve=0.71,
    wheel=0.63,
    inside=0.4,
    roll=0.78,
    engine=0.923,
    wreck=0.52,
    hero=0.69,
    fasten=0.666,
    brace=0.93,
    release=0.24,
    door=0.82,
    find=0.95,
    handle=0.969,
    escape=0.55,
    verge=0.32,
    call=0.64,
    porch=0.88,
    react=0.66,
    catch=0.78,
    hug=0.9,
)


def build(n):
    from natural import Natural

    return Natural(compose(n))


def compose(n):
    if n in INSERT:
        from escape8 import build_insert
        from knit9 import fit_passengers

        return fit_passengers(build_insert(n), n)

    if n in ("hug", "react", "chase", "catch", "porch"):
        from home import home

        return home(n)
    from shots import setup

    return setup(n)


def draw(n, mode, values=None):
    a, b = SHOTS[n]
    full = mode in ("look", "test", "review")
    if (
        mode == "draft"
        and "--resume" in sys.argv
        and all(
            (FRAMES / f"{i:04}.jpg").exists() for i in range(math.ceil(a * FPS), math.ceil(b * FPS))
        )
    ):
        return
    if mode == "look" and "--resume" in sys.argv and (STILLS / f"single3_{n}.jpg").exists():
        return
    start = time.perf_counter()
    s = reset(full)
    animate = build(n)
    if not full and n not in (
        "wheel",
        "aid",
        "react",
        "chase",
        "catch",
        "curve",
        "roll",
        "verge",
        "engine",
        "wreck",
        "hug",
        "porch",
        "glasses",
        "call",
        "section",
        "plunge",
        "turn",
    ):
        draft_lighting()
    if not full and n in ("porch", "react", "chase", "catch", "hug", "aid", "verge", "call"):
        draft_lighting(actors_only=True)
    if n in ("section", "turn", "plunge"):
        diagram_shader()
        s.cycles.samples = 8 if full else 3
        s.cycles.use_denoising = False
    if full and n not in ("hug", "react", "porch", "catch", "chase", "circus"):
        s.cycles.glossy_bounces = 3
        s.cycles.diffuse_bounces = 0
        s.cycles.sample_clamp_indirect = 4.0
    if full and n in ("hug", "react", "hero"):
        s.cycles.samples = 8
    if mode == "review":
        frames = values
    elif mode == "test":
        s.render.resolution_percentage = 48
        s.cycles.samples = 3
        frames = values
    elif mode == "draft":
        frames = [
            (k / FPS, FRAMES / f"{k:04}.jpg") for k in range(math.ceil(a * FPS), math.ceil(b * FPS))
        ]
    else:
        frames = [
            (
                mix(a, b, u),
                (STILLS / f"single3_{n}.jpg" if full else W / f"probe_{n}_{int(100 * u)}.jpg"),
            )
            for u in (values or [LOOK.get(n, 0.52)])
        ]
    for t, path in frames:
        if "--resume" in sys.argv and path.exists():
            continue
        tick = time.perf_counter()
        if s.render.threads == 4 and not (W.parent / "models/done.flag").is_file():
            s.render.threads = 2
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
        if mode == "review":
            with (W / "cost3.tsv").open("a") as f:
                print(
                    n,
                    path.stem,
                    s.render.threads,
                    s.cycles.samples,
                    s.cycles.max_bounces,
                    dt,
                    time.perf_counter() - tick,
                    time.perf_counter() - start,
                    file=f,
                )
        elif mode == "look":
            with (W / "single3.tsv").open("a") as f:
                print(
                    n,
                    s.render.threads,
                    s.cycles.samples,
                    s.cycles.max_bounces,
                    dt,
                    time.perf_counter() - tick,
                    time.perf_counter() - start,
                    file=f,
                )


if __name__ == "__main__":
    names = list(SHOTS) if "all" in sys.argv[2:] else sys.argv[2:]
    for n in names:
        if n == "--resume":
            continue
        key, *v = n.split(",")
        draw(key, sys.argv[1], list(map(float, v)))
