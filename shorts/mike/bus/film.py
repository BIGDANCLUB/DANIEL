from stage import *

FRAMES = W / "raw2"
FRAMES.mkdir(exist_ok=True)
FPS = 8
STILLS=W/"stills2"
STILLS.mkdir(exist_ok=True)
LOOK=dict.fromkeys(SHOTS,.52)
LOOK.update(hook=.38,button=.87,turn=.86,plunge=.47,curve=.71,wheel=.63,inside=.75,roll=.78,engine=.83,hero=.63,fasten=.72,brace=.93,release=.24,door=.82,handle=.969,escape=.55,support=.8,verge=.32,call=.64,porch=.88,react=.79,catch=.78,hug=.9)


def build(n):
    if n in ("hug","react","chase","catch", "porch"):
        from home import home

        return home(n)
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
    if full and "--resume" in sys.argv and (STILLS/f"look2_{n}.jpg").exists():return
    start = time.perf_counter()
    s = reset(full)
    animate = build(n)
    if not full and n not in (
        "wheel","aid","react","chase","catch","curve",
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
    if n in ("section","turn","plunge"):
        diagram_shader()
        s.cycles.samples=8 if full else 3
        s.cycles.use_denoising=False
    if full and n not in ("hug","react","porch","catch","chase","circus"):
        s.cycles.glossy_bounces=3
        s.cycles.diffuse_bounces=0
        s.cycles.sample_clamp_indirect=4.0
    if full and n in ("hug","react","hero"):s.cycles.samples=8
    if mode == "draft":
        frames = [
            (k / FPS, FRAMES / f"{k:04}.jpg") for k in range(math.ceil(a * FPS), math.ceil(b * FPS))
        ]
    else:
        frames = [
            (mix(a, b, u), (STILLS/f"look2_{n}.jpg" if full else W/f"probe_{n}_{int(100 * u)}.jpg"))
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
            with (W / "cost2.tsv").open("a") as f:
                print(n,THREADS,s.cycles.samples,s.cycles.max_bounces,dt, time.perf_counter() - tick, time.perf_counter() - start, file=f)


if __name__ == "__main__":
    for n in sys.argv[2:]:
        if n == "--resume":
            continue
        key, *v = n.split(",")
        draw(key, sys.argv[1], list(map(float, v)))
