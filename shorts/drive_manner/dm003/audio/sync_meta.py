"""できた WAV から、組み立て用の lines.json（n・who・text・sec・model）を作り直す（API は使わない）。"""
import json, os, wave
HERE = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(HERE, "tts_lines.json")))
models = {}
meta = []
for l in cfg["lines"]:
    p = os.path.join(HERE, l["out"]); n = os.path.basename(p).split("_")[0]
    with wave.open(p) as w: sec = w.getnframes() / w.getframerate()
    meta.append(dict(n=n, who=l["who"], voice=cfg["voices"][l["who"]]["gemini"], model=models.get(n, cfg["model"]),
                     text=l.get("text", l["say"]), tone=l.get("tone", ""), file=l["out"], sec=round(sec, 3)))
json.dump(meta, open(os.path.join(HERE, "lines.json"), "w"), ensure_ascii=False, indent=1)
print("lines.json", len(meta), "行、声の合計", round(sum(m["sec"] for m in meta), 2), "秒")
