"""Use the v3.2 clock and the original voice samples. Write only in draft4_r1."""

import json
import runpy
from pathlib import Path

assert Path.cwd() == Path(__file__).resolve().parent
runpy.run_path("../draft3/timeline.py")
shots = json.loads(Path("shots_b.json").read_text())
for name in ("driverSide", "paint", "pointing", "last", "dread"):
    del shots[name]
# Retain the opening cue times and give the forward view of the turn more room.
shots.update(
    firstSign=0.8,
    driver=1.53,
    returnVan=32.05,
    turn=33.19,
    tap=34.47,
    watch=34.92,
    line=55.47,
)
end = 56.0
Path("shots_b.json").write_text(json.dumps(shots, indent=2) + "\n")
Path("cuts_b.json").write_text(json.dumps([*shots.values(), end], indent=2) + "\n")
timing = json.loads(Path("timing.json").read_text())
# Split at a breath or phrase boundary. The source string must match exactly.
pages = {
    1: [(0, "隣に停められて", ""), (1.25, "傷ついたら、／たまんねぇし…", "傷")],
    5: [
        (0, "残クレで／買ったんだよ。", "残クレ"),
        (2.13, "返す時、金かかったら／どうすんだ！", "金"),
    ],
    8: [(0, "限定プリン、／あと1個！", "あと1個"), (2.15, "ラッキー", "")],
    11: [(0, "恐れ入りますが、", ""), (1.02, "1枠に／停め直してください", "1枠")],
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
        cards.append(
            {"n": n, "start": start, "end": stop, "caption": text, "highlight": word}
        )
Path("captions.json").write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n")
art = runpy.run_path("../draft3/art.py")
art["bake"].__globals__["SLOTS"] = cards
art["bake"]()
