"""Use the v3.2 clock and the original voice samples. Write only in draft4_r3."""

import json
import runpy
from pathlib import Path

from PIL import Image, ImageDraw

assert Path.cwd() == Path(__file__).resolve().parent
runpy.run_path("../draft3/timeline.py")
shots = json.loads(Path("shots_b.json").read_text())
for name in (
    "driverSide",
    "paint",
    "pointing",
    "last",
    "dread",
    "no",
    "wave",
    "tap",
    "outDoor",
):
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
# Give the turning car a further 60 frames. The rest of the performance
# moves intact, including the 10 ms mouth animation track.
delay = 2.0
shots = {
    k: round(t + (delay if t >= shots["watch"] else 0), 3) for k, t in shots.items()
}
end = 58.8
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
    11: [(0, "恐れ入りますが、／1枠に停め直してください", "1枠")],
    15: [(0, "…5分、", "5分"), (1.31, "たっちゃった", "")],
    19: [(0, "両方で…", ""), (1.51, "800円かよ", "800円")],
    21: [(0, "申し訳ございません、／ちょうど売り切れました", "売り切れ")],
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
        # Drop the page at the breath. Leave the small pauses before the
        # time and amount completely clear for the counter and payment.
        if i == 0:
            stop -= {5: 0.14, 8: 0.12, 15: 0.61, 19: 0.53}.get(n, 0)
        if i == len(parts) - 1:
            stop -= {
                1: 0.11,
                2: 0.08,
                3: 0.10,
                4: 0.08,
                5: 0.12,
                6: 0.1,
                7: 0.13,
                8: 0.15,
                9: 0.13,
                11: 0.08,
                12: 0.17,
                14: 0.08,
                15: 0.18,
                19: 0.13,
                21: 0.09,
                22: 0.11,
                23: 0.13,
            }.get(n, 0)
        card = {
            "n": n,
            "start": start,
            "end": round(stop, 3),
            "caption": text,
            "highlight": word,
        }
        # Add the lower row on the next phrase. The first row does not move.
        reveal = {3: 1.14, 6: 0.90, 8: 1.41, 9: 1.56, 11: 1.12, 12: 1.88, 21: 1.39}
        if n in reveal and i == 0:
            assert text.count("／") == 1
            card["reveal"] = round(start + reveal[n], 3)
        cards.append(card)
art = runpy.run_path("../draft3/art.py")
# Bake a standalone first line as well. Its black outline can extend into
# the next row, so never split a bitmap through the border.
prefixes = []
for c in cards:
    if "reveal" in c:
        c["prefix"] = len(cards) + len(prefixes)
        prefixes.append(dict(c, caption=c["caption"].split("／")[0]))
art["bake"].__globals__["SLOTS"] = cards + prefixes
art["bake"]()
Path("captions.json").write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n")

# Use plain functional labels in place of the fictional parking service mark.
out = Path("town3d/out/parking")
for name in ("rules", "rate"):
    pic = Image.open(out / f"{name}.png").convert("RGB")
    draw = ImageDraw.Draw(pic)
    draw.rectangle((0, 0, pic.width, 220), fill="#063d40")
    art["center"](draw, pic.width / 2, 110, "駐車場のご案内", 115, "#f7f8ef")
    pic.save(out / f"{name}.png")
for key in ("3", "4", "thanks", "input"):
    name = f"screen_{key}.png"
    pic = Image.open(Path("../town3d/out/parking") / name).convert("RGB")
    draw = ImageDraw.Draw(pic)
    draw.rectangle((0, 0, 785, 128), fill="#07534e")
    art["center"](draw, 246, 64, "駐車料金", 68, "#bcfff0")
    pic.save(out / name)
for name, caption, size in (("header", "精 算 機", 208), ("name", "駐車場", 95)):
    pic = Image.new("RGB", (1400, 280) if name == "header" else (960, 148), "#063d40")
    art["center"](
        ImageDraw.Draw(pic), pic.width / 2, pic.height / 2, caption, size, "#f7f8ef"
    )
    pic.save(out / f"{name}.png")
for name in Path(".work/art").glob("timer_*.png"):
    pic = Image.open(name).convert("RGBA")
    draw = ImageDraw.Draw(pic)
    draw.rectangle((39, 19, 318, 87), fill="#07534e")
    art["center"](draw, 172, 52, "入庫後", 55, "#bcfff0")
    pic.save(name)
