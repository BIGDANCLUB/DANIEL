"""声の録音は必ずこれを通す（ユーザー「録音も高い」・2027-01-03）。各話の audio/ の中で：  python3 ../../record.py 台本.json 接尾辞 モデル [本数] [番号...]
・1セリフ2本まで、1話60本まで（takes/ にある数で数える）。こえる分は録らずに止まる。
・増やす時は、先にユーザーに聞く（RECORD_PER_LINE / RECORD_MAX）。402・429 が出たら、くり返さない。
・録った本数と秒数を gemini_usage.jsonl に残す（合計は python3 ../../listen.py の横に rec として出る）。
"""
import glob, json, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
PER, TOP = int(os.environ.get("RECORD_PER_LINE", 2)), int(os.environ.get("RECORD_MAX", 60))
def plan(lines, want, have, only=(), per=PER, top=TOP):
    """録ってよい物だけを返す。have＝{番号: もうある本数}"""
    have = dict(have); out = []
    for l in lines:
        n = l["out"].split("/")[1].split("_")[0]
        if only and n not in only: continue
        for _ in range(want):
            if have.get(n, 0) >= per or sum(have.values()) >= top: break
            out.append((l, have.get(n, 0))); have[n] = have.get(n, 0) + 1
    return out
def main():
    sys.path.insert(0, "/home/user/DANIEL/.claude/skills/gemini-tts-batch/scripts"); import gemini_tts_batch as G
    cfg = json.load(open(sys.argv[1])); tag, model = sys.argv[2:4]; want = int(sys.argv[4]) if len(sys.argv) > 4 else 1; have = {}
    for f in glob.glob("takes/*.wav"): n = Path(f).name.split("_")[0]; have[n] = have.get(n, 0) + 1
    J = plan(cfg["lines"], want, have, sys.argv[5:]); stop = []; log = Path(__file__).with_name("gemini_usage.jsonl")
    def job(a):
        if stop: return None
        l, r = a; m = re.match(r"takes/([^_]+)_([^_.]+)", l["out"]); out = f"takes/{m[1]}_{m[2]}_{tag}{r}.wav"; v = cfg["voices"][l["who"]]
        try: pcm, rate = G._tts(dict(model=model, voice=v["gemini"]), G.prompt_for(v["style"], cfg.get("common", ""), [(l["say"], l["tone"])]))
        except (SystemExit, Exception) as e:
            if re.search("402|429|STOP|per_day", str(e)): stop.append(str(e)[:120])
            return None
        if not pcm: return None
        pcm = G.trim(pcm, rate); G._write(out, pcm, rate); s = round(len(pcm) / 2 / rate, 2)
        with log.open("a") as f: f.write(json.dumps({"day": time.strftime("%Y-%m-%d", time.gmtime(time.time() + 9 * 3600)), "rec": 1, "sec": s, "model": model}) + "\n")
        return out
    with ThreadPoolExecutor(3) as ex: R = [x for x in ex.map(job, J) if x]
    print("録った", len(R), "本／この話の合計", sum(have.values()) + len(R), "本（上限", TOP, "）", *stop[:1])
if __name__ == "__main__": main()
