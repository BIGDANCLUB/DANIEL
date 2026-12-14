"""Use the v3.2 clock and the original voice samples. Write only in draft4_r2."""

import json
import runpy
from pathlib import Path

assert Path.cwd() == Path(__file__).resolve().parent
runpy.run_path("../draft3/timeline.py")
shots = json.loads(Path("shots_b.json").read_text())
for name in ("driverSide", "paint", "pointing", "last", "dread", "no", "wave", "tap"):
    del shots[name]
# Retain the opening cue times and give the forward view of the turn more room.
shots.update(
    firstSign=0.8,
    driver=1.53,
    returnVan=32.05,
    turn=33.19,
    watch=34.47,
    enter=18.06,
    line=56.27,
)
# Give the turning car a further 45 frames. The rest of the performance
# moves intact, including the 10 ms mouth animation track.
delay = 1.5
shots = {
    k: round(t + (delay if t >= shots["watch"] else 0), 3) for k, t in shots.items()
}
end = 58.3
assert sorted(set(shots.values())) == list(shots.values())
Path("shots_b.json").write_text(json.dumps(shots, indent=2) + "\n")
Path("cuts_b.json").write_text(json.dumps([*shots.values(), end], indent=2) + "\n")
timing = json.loads(Path("timing.json").read_text())
for line in timing:
    if line["n"] >= 14:
        for key in ("start", "end"):
            line[key] = round(line[key] + delay, 3)
mouth = Path(".work/mouth.json")
poses = json.loads(mouth.read_text())
for row in poses:
    if row[0] >= 34.46:
        row[0] = round(row[0] + delay, 3)
mouth.write_text(json.dumps(poses))
Path("timing.json").write_text(json.dumps(timing, ensure_ascii=False, indent=2) + "\n")
# Split at a breath or phrase boundary. The source string must match exactly.
pages = {
    1: [(0, "隣に停められて", ""), (1.25, "傷ついたら、／たまんねぇし…", "傷")],
    5: [
        (0, "残クレで／買ったんだよ。", "残クレ"),
        (2.13, "返す時、金かかったら／どうすんだ！", "金"),
    ],
    8: [(0, "限定プリン、／あと1個！", "あと1個"), (2.15, "ラッキー", "")],
    11: [(0, "恐れ入りますが、", ""), (1.02, "1枠に／停め直してください", "1枠")],
    15: [(0, "…5分、", "5分"), (1.26, "たっちゃった", "")],
    19: [(0, "両方で…", ""), (1.46, "800円かよ", "800円")],
    21: [
        (0, "申し訳ございません、", ""),
        (1.27, "ちょうど／売り切れました", "売り切れ"),
    ],
}
cards = []
for row in timing:
    n = row["n"]
    parts = pages.get(n, [(0, row["caption"], row["highlight"])])
    assert "".join(p[1] for p in parts).replace("／", "") == row["caption"].replace(
        "／", ""
    )
    for i, (delay, text, word) in enumerate(parts):
        start = round(row["start"] + delay, 3)
        stop = (
            round(row["start"] + parts[i + 1][0], 3)
            if i + 1 < len(parts)
            else row["end"]
        )
        # Release the words in the actor's pause, before the next thought.
        if i == 0:
            stop = round(
                stop
                - {5: 0.11, 8: 0.09, 11: 0.12, 15: 0.48, 19: 0.36, 21: 0.06}.get(n, 0),
                3,
            )
        if n in (5, 8, 9, 11, 12, 15, 19, 21, 23) and i == len(parts) - 1:
            stop = round(stop - 0.06, 3)
        cards.append(
            {"n": n, "start": start, "end": stop, "caption": text, "highlight": word}
        )
Path("captions.json").write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n")
art = runpy.run_path("../draft3/art.py")
art["bake"].__globals__["SLOTS"] = cards
art["bake"]()
