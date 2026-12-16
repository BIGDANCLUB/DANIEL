"""make_lines.py の CAST・LINES から、gemini-tts-batch スキル用の tts_lines.json を作る。
本番（gemini-3.8-flash-tts）以外のモデルで作った仮の声の WAV は lines/temp/ へ移して、作り直しの対象にする（--move-temp）。"""
import json, os, sys, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "make_lines.py")).read().split("def dur")[0]
ns = {"__file__": os.path.join(HERE, "make_lines.py")}
exec(src.replace("import tts_gemini as TG", "TG=None").replace('MODEL = os.environ.get("TTS_MODEL", TG.DEFAULTS["model"])', ""), ns)
CAST, SCENE, NOTES, LINES = ns["CAST"], ns["SCENE"], ns["NOTES"], ns["LINES"]
cfg = {"model": "gemini-3.8-flash-tts", "batch": 12,
       "common": f"{SCENE} {NOTES}",
       "voices": {who: {"gemini": v, "style": f"# AUDIO PROFILE\n{prof}"} for who, (v, prof) in CAST.items()},
       "lines": [{"who": who, "say": text, "tone": tone, "out": f"lines/{n}_{who}.wav"} for n, who, text, tone in LINES]}
json.dump(cfg, open(os.path.join(HERE, "tts_lines.json"), "w"), ensure_ascii=False, indent=1)
print("tts_lines.json", len(cfg["lines"]), "行")
if "--move-temp" in sys.argv:
    mf = os.path.join(HERE, "models.json"); models = json.load(open(mf)) if os.path.exists(mf) else {}
    os.makedirs(os.path.join(HERE, "lines", "temp"), exist_ok=True)
    for n, who, *_ in LINES:
        p = os.path.join(HERE, "lines", f"{n}_{who}.wav")
        if models.get(n, cfg["model"]) != cfg["model"] and os.path.exists(p):
            shutil.move(p, os.path.join(HERE, "lines", "temp", f"{n}_{who}.wav")); models.pop(n)
            print("仮の声を作り直しへ", n)
    json.dump(models, open(mf, "w"), indent=1)
