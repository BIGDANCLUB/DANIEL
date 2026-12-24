"""1本ずつ、同時に録る。 one.py takes_xxx.json 接尾辞 モデル [回数] [番号...]  → takes/番号_声_接尾辞回.wav（あるものは作らない）"""
import json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "/home/user/DANIEL/.claude/skills/gemini-tts-batch/scripts"); import gemini_tts_batch as G
cfg = json.load(open(sys.argv[1])); tag, model = sys.argv[2:4]; R = int(sys.argv[4]) if len(sys.argv) > 4 else 1; only = sys.argv[5:]
def job(a):
    l, r = a; m = re.match(r"takes/([^_]+)_([^_.]+)(?:_([^_.]+))?", l["out"]); out = f"takes/{m[1]}_{m[2]}_{(m[3] or '')}{tag}{r}.wav"
    if os.path.exists(out): return
    v = cfg["voices"][l["who"]]
    for _ in range(3):
        try:
            pcm, rate = G._tts(dict(model=model, voice=v["gemini"]), G.prompt_for(v["style"], cfg.get("common", ""), [(l["say"], l["tone"])]))
            if pcm and G.plausible(pcm, rate, l["say"] + "ああああ"): G._write(out, G.trim(pcm, rate), rate); return out
        except SystemExit as e: return "STOP " + str(e)[:120]
        except Exception as e: err = str(e)[:80]
    return "FAIL " + out
J = [(l, r) for l in cfg["lines"] for r in range(int(os.environ.get("FROM", 0)), R) if not only or l["out"].split("/")[1].split("_")[0] in only]
with ThreadPoolExecutor(4) as ex: res = [x for x in ex.map(job, J) if x]
print(len(J), "本中", sum(x.startswith("takes") for x in res), "本できた", [x for x in res if not x.startswith("takes")][:4])
