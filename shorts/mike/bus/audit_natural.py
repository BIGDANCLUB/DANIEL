"""Pose-only sweep of a shot. Prints residual wrist angles, palm slip and per-frame jumps."""
import sys, json, math
from film import *
from natural import people, position

def sweep(n, step=1):
    s = reset(False)
    go = build(n)
    a, b = SHOTS[n]
    keys = range(math.ceil(a * 24), math.ceil(b * 24), step)
    last = {}; rows = []; jump = {}
    for k in keys:
        t = k / 24; state.t = t
        go(t, (t - a) / (b - a), n)
        for key, d in go.log.items():
            rows.append((k, *key, d))
            r = next(o for o in people() if o["actor"] == key[0])
            side = "Left" if "Left" in key[1] else "Right"
            for j in (("Arm", "ForeArm", "Hand") if key[1].endswith("Arm") else ("UpLeg", "Leg")):
                q = r.pose.bones[side + j].rotation_quaternion.copy()
                o = last.get((key[0], side + j))
                if o:
                    v = math.degrees(2 * math.acos(min(1, abs(o.dot(q)))))
                    if v > jump.get((key[0], side + j), (0, 0))[0]:
                        jump[key[0], side + j] = (v, k)
                last[key[0], side + j] = q
    out = []
    for key in sorted({(r[1], r[2]) for r in rows}):
        g = [r[3] for r in rows if (r[1], r[2]) == key]
        side = "Left" if "Left" in key[1] else "Right"
        parts = ("Arm", "ForeArm", "Hand") if key[1].endswith("Arm") else ("UpLeg", "Leg")
        out.append(f"{n:9} {key[0]:9} {key[1]:11} swivel {min(d['swivel'] for d in g):4.0f}..{max(d['swivel'] for d in g):3.0f} "
          f"fore {min(d['fore'] for d in g):5.0f}..{max(d['fore'] for d in g):4.0f} upper {min(d['upper'] for d in g):5.0f}..{max(d['upper'] for d in g):4.0f} "
          f"wrist+{max(d['wrist']-d['limit'] for d in g):4.0f} roll {max(abs(d['roll']) for d in g):4.0f} slip {1000*max(d['slip'] for d in g):4.0f}mm  jump "
          + " ".join(f"{p}:{jump.get((key[0], side + p), (0, 0))[0]:.0f}@{jump.get((key[0], side + p), (0, 0))[1]}" for p in parts))
    open(str(W.parent / "joints" / f"sweep_{n}.txt"), "w").write("\n".join(out) + "\n")

for n in sys.argv[1:]:
    sweep(n, 1)
