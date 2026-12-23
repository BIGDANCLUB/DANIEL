"""同じセリフの録音を全部 Gemini に聞かせ、感情・抑揚・言葉の正しさで点をつける。 pick.py 番号の頭...（なしで全部） → takes/scores.json"""
import base64, glob, json, os, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "/tmp/claude-0/s/472038201879/scratchpad"); from pros import stats
KEY = os.environ["GEMINI_API_KEY"]; MODEL = os.environ.get("VERIFY_MODEL", "gemini-3.8-flash")
T = {l["n"].lstrip("0"): l["text"] for l in json.load(open("lines.json"))}
def ask(n):
    F = sorted(glob.glob(f"takes/{n.zfill(2) if n.isdigit() else ('0' + n if len(n) == 2 and n[0] in '6' else n)}_*.wav"))
    if not F: return n, []
    child = n.startswith("c")
    q = ("保育園児がギャン泣きする声の候補です。" if child else f"アニメのセリフ「{T.get(n, '')}」の録音候補です（言い方の伸ばしや小さい「ぉ」は自由）。") + \
        "それぞれについて、①emotion：感情の強さと声の高さ・強さの抑揚（1〜10、棒読みは3以下）②natural：本物らしさ（1〜10）③ok：" + ("指示文や余計な言葉がなく、泣き声として使えるか" if child else "言葉が正しいか") + "④note：20字以内の感想。JSON配列 [{\"i\":番号,\"emotion\":数,\"natural\":数,\"ok\":true/false,\"note\":\"\"}] だけを出力。点に差をつけること。"
    parts = [{"text": q}]
    for i, f in enumerate(F): parts += [{"text": f"候補{i}"}, {"inlineData": {"mimeType": "audio/wav", "data": base64.b64encode(open(f, "rb").read()).decode()}}]
    r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent", data=json.dumps({"contents": [{"parts": parts}], "generationConfig": {"responseMimeType": "application/json"}}).encode(), headers={"x-goog-api-key": KEY, "Content-Type": "application/json"})
    for _ in range(3):
        try: R = json.loads(json.load(urllib.request.urlopen(r, timeout=70))["candidates"][0]["content"]["parts"][0]["text"]); break
        except Exception as e: err = str(e)[:90]; R = []
    if not R: print(n, "ERR", err)
    return n, sorted([dict(file=F[x["i"]], **{k: x.get(k) for k in ("emotion", "natural", "ok", "note")}, **(stats(F[x["i"]]) or {})) for x in R if x["i"] < len(F)], key=lambda x: -(x["ok"] * 20 + x["emotion"] + .6 * x["natural"]))
if __name__ == "__main__":
    N = sys.argv[1:] or [n for n in T if n not in ("8", "18", "24")] + ["c1", "c2", "c3", "c4"]; P = "takes/scores.json"; S = json.load(open(P)) if os.path.exists(P) else {}
    with ThreadPoolExecutor(6) as ex:
        for n, r in ex.map(ask, N):
            S[n] = r; print("##", n, T.get(n, ""))
            for x in r[:4]: print("  ", x["file"][6:-4], x["emotion"], x["natural"], "○" if x["ok"] else "×", f"{x.get('sec')}s 幅{x.get('range')} 強弱{x.get('dyn')} 中央{x.get('med')}", x["note"])
    json.dump(S, open(P, "w"), ensure_ascii=False, indent=1)
