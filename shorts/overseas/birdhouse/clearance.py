"""Measure board clearance on the entry beats and separation during the feint."""

from film_bh import *
import stage


def probe(i):
    j, u = beat(i)
    name = SCENES[j]
    surfaces = []
    build = stage.bird

    def watch(s, *args, **kwargs):
        n = len(s.verts)
        build(s, *args, **kwargs)
        surfaces.append(s.verts[n:])

    stage.bird = watch
    try:
        s, cam, fx = scene(name, u, i / 30)
    finally:
        stage.bird = build
    row = {"frame": i, "scene": name}
    if name == "block":
        a, b = s.heads
        row["head_gap"] = float(a[:, 1].min() - b[:, 1].max())
    else:
        bird_mesh = np.concatenate(surfaces[-1])
        x, y, z = bird_mesh[:, :3].T
        r = np.hypot(x, z - Z)
        radius = SMALL if name != "in" else BIG
        board = (y >= 0) & (y <= 0.036)
        if board.any():
            row["bore_gap"] = float(radius - r[board].max())
        row["rear_gap"] = float(0.44 - max(y))
        row["radius"] = float(r.max())
        row["front"] = float(max(y))
        row["tail"] = float(min(y))
        if name in ["stuck", "why"]:
            row["shoulder_gap"] = float(-y[r > SMALL].max())
    return row


def main():
    result = {}
    for c in ["pass", "stuck", "why", "in", "block"]:
        j = SCENES.index(c)
        rows = [probe(i) for i in range(START[j], START[j + 1])]
        result[c] = {
            k: [min(values), max(values)]
            for k in set.union(*(set(r) for r in rows)) - {"scene"}
            if (values := [r[k] for r in rows if k in r])
        }
        for field in ["head_gap", "bore_gap", "rear_gap", "shoulder_gap"]:
            if field in result[c]:
                assert result[c][field][0] >= 0, (c, field, result[c][field])
        if c == "pass":
            assert rows[0]["front"] < 0 and rows[-1]["tail"] > 0.036
        if c == "stuck":
            assert result[c]["front"][1] > 0.036 and result[c]["tail"][1] < 0
        print(c, result[c], flush=True)
    (W / "clearance.json").write_text(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
