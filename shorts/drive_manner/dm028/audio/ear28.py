"""1セリフ1回だけ：2本を続けて聞かせて、読み・アクセント・演技の良いほうを選ぶ（listen.py を通す。flash だけ）"""
import glob, json, sys, wave
import numpy as np
from concurrent.futures import ThreadPoolExecutor as TP
sys.path.insert(0, "../.."); from listen import ask; from polish import load, tight, R
T = {m["n"]: m["text"] for m in json.load(open("lines.json"))}
def g(n):
    F = sorted(glob.glob(f"takes/{n}_*.wav")); x = []
    for f in F: y = tight(load(f), .16); x += [y / abs(y).max() * .8, np.zeros(int(.8 * R))]
    p = f"/tmp/claude-0/s/472038201879/scratchpad/ear28_{n}.wav"; x = np.concatenate(x)
    with wave.open(p, "wb") as w: w.setparams((1, 2, R, 0, "NONE", "")); w.writeframes((x * 32767).astype("<i2").tobytes())
    try: d = ask(p, f"同じセリフ「{T[n]}」の録音が{len(F)}本、続けて入っています（順にA、B）。1本ずつ、①聞こえたとおりのひらがな②東京の人が聞いたアクセントの自然さ1〜10③演技の良さ1〜10。最後に、コメディのショート動画に使うならどちらか。JSONだけ {{\"A\":{{\"kana\":\"\",\"accent\":0,\"act\":0}},\"B\":{{\"kana\":\"\",\"accent\":0,\"act\":0}},\"best\":\"A\"}}")
    except (Exception, SystemExit) as e: return n, str(e)[:80], F
    return n, d, F
if __name__ == "__main__":
    N = sys.argv[1:] or sorted(T); O = json.load(open("ear28.json")) if glob.glob("ear28.json") else {}
    with TP(8) as e:
        for n, d, F in e.map(g, N): O[n] = d; print(n, T[n], [f.split("_")[-1][:-4] for f in F], d if isinstance(d, str) else " ".join(f"{k}:{v['kana']} {v['accent']}/{v['act']}" for k, v in d.items() if isinstance(v, dict)) + " 良い=" + str(d.get("best")), flush=True)
    json.dump(O, open("ear28.json", "w"), ensure_ascii=False, indent=0)
