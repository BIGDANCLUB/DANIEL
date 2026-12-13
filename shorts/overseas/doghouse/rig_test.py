"""Run all performance variants through sampled shots, without writing film frames."""

import json
from multiprocessing import Pool
import numpy as np
import acting, film, pup
from mix import FINAL
from look import Scene
from edit import cue

ACTIONS = {
    "walk": 3.27,
    "enter": 3.92,
    "stand": 12.94,
    "turn": 13.55,
    "down": 14.72,
    "shiver": 7.09,
    "dig": 52.55,
    "curl": 55.37,
    "chin": 63.15,
    "drink": 77.8,
    "curtain": 125.24,
    "sniff": 70.5,
    "stretch": 17.21,
    "hall": 141.3,
    "sleep": 146.97,
}


def check(style):
    pup.DOG_STYLE = style
    results = {}
    for action, sec in ACTIONS.items():
        samples = []
        for t in (sec - 0.06667, sec, sec + 0.06667):
            local = cue(t)
            c, p = film.kennel(local)
            r, root, angle, floor = acting.blocking(local, c, p)
            sc = Scene("study")
            opts = pup.perform(r, angle, local, film.camera(local))
            pup.dog(sc, r, root, angle, 0.0054, floor, style=style, **opts)
            v, f, m = sc.arrays()
            assert np.isfinite(v).all() and np.isfinite(m).all()
            assert f[:, :3].min() >= 0 and f[:, :3].max() < len(v)
            samples.append(len(v))
        results[action] = samples
    print(style, len(ACTIONS), "actions OK", flush=True)
    return style, results


if __name__ == "__main__":
    with Pool(2) as pool:
        result = dict(pool.map(check, ["NOW", "A", "B", "C"]))
    (FINAL / "rig_tests.json").write_text(
        json.dumps(dict(times=ACTIONS, vertices=result), indent=2)
    )
