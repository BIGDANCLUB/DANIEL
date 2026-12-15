"""Optional preflight for the doorway, curtain and face positions."""

from multiprocessing import Pool

import numpy as np

from film import COUNT, SCENES, beat, draw


def inspect(i):
    _im, r = draw(i, layout=True)
    return [
        i,
        r["scene"],
        r.get("clearance", []),
        r.get("flap_gap", None),
        [l for l in r["labels"] if l["risks"]],
        [[round(k) for k in box] for box in r["heads"]],
    ]


if __name__ == "__main__":
    with Pool(2) as p:
        for i, c, cl, flap, bad, boxes in p.imap(
            inspect,
            [
                i
                for i in range(COUNT)
                if SCENES[beat(i)[0]]
                in (
                    "pass",
                    "spill",
                    "dry",
                    "enter",
                    "gap",
                    "sniff",
                    "porch",
                    "why",
                    "spot",
                    "lesson",
                    "open",
                )
            ],
        ):
            floor = 0.014 if c == "pass" else 0.18
            if (
                bad
                or (cl and (cl[0] > 0.093 or cl[1] < floor or cl[2] > floor + 0.238))
                or (flap is not None and flap < 0.003)
                or any(b[0] < 0 or b[2] > 1080 for b in boxes)
            ):
                print(i, c, np.round(cl, 4), flap, bad, boxes, flush=True)
