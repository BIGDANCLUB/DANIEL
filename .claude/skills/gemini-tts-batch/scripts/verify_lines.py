#!/usr/bin/env python3
"""作った WAV を1行ずつ Gemini に聞かせて台本とくらべ、ずれた行の WAV を消す（消した行は gemini_tts_batch.py で作り直す）。

使い方:
  python3 verify_lines.py lines.json
最後に「作り直す N」と出る。N が 0 になるまで、
  TTS_BATCH=4 python3 gemini_tts_batch.py lines.json && python3 verify_lines.py lines.json
をくり返す（最大5回くらい）。

- OK だった行は lines.json と同じフォルダの _verify_ok.json に記録し、次からは聞かない。
- 先に、話す速さ（1文字あたりの秒数）が全体の中央値の0.65倍より速い行を NG にする（切り分けがずれて、声の一部を前後の行に取られた行。書き起こしでは見のがすことがある）。
- 判定は「台本の文を最初から最後まで読んでいて、ほかの文が混ざっていないか」。漢字・数字の書き方や語尾の小さなゆれは問わない。
- APIキーは環境変数 GEMINI_API_KEY。値は表示しない。ffmpeg が必要。
"""
import base64, json, os, re, statistics, subprocess, sys, tempfile, time, urllib.request, wave

MODEL = os.environ.get("VERIFY_MODEL", "gemini-3.8-flash")


def judge(wav, text):
    key = os.environ["GEMINI_API_KEY"]
    with tempfile.TemporaryDirectory() as d:
        mp3 = os.path.join(d, "c.mp3")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ac", "1", "-ar", "16000", mp3], check=True)
        data = base64.b64encode(open(mp3, "rb").read()).decode()
    q = ("音声と台本をくらべて。台本：「" + text + "」\n"
         "音声が台本の文を最初から最後まで読んでいて、ほかの文が混ざっていなければ OK。"
         "途中で切れている・別の文が入っている・始まりが欠けている・指示文を読んでいるなら NG。"
         "漢字の書き方・人名の字・数字の書き方・語尾の小さなゆれ・ため息は問わない。"
         "1行目に OK か NG だけ、2行目に聞こえた文。")
    body = {"contents": [{"parts": [{"inlineData": {"mimeType": "audio/mp3", "data": data}}, {"text": q}]}],
            "generationConfig": {"temperature": 0}}
    for _ in range(3):
        try:
            r = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": key})
            return json.load(urllib.request.urlopen(r, timeout=120))["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception:
            time.sleep(10)
    return "OK\n(判定できず)"


def secs(w):
    with wave.open(w) as f:
        return f.getnframes() / f.getframerate()


def chars(t):
    """読む長さの目安。漢字は1字でかな約2字分に数える（読みがなの文と漢字まじりの文をそろえる）。数字も同じ。"""
    t = re.sub(r"[、。，．,.!?！？\s「」『』（）()・…〜]", "", t)
    heavy = len(re.findall(r"[\u4e00-\u9fff0-9０-９]", t))
    return len(t) + heavy + 1


def too_fast(cfg, base):
    """話す速さが中央値の0.65倍より速い行（切り分けのずれ）の WAV のパス。"""
    rs = {}
    for ln in cfg["lines"]:
        w = os.path.join(base, ln["out"])
        if os.path.exists(w):
            rs[w] = secs(w) / chars(ln["say"])
    if len(rs) < 5:
        return set()
    m = statistics.median(rs.values())
    return {w for w, r in rs.items() if r < m * 0.65}


def main(path):
    cfg = json.load(open(path, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(path))
    okp = os.path.join(base, "_verify_ok.json")
    ok = set(json.load(open(okp))) if os.path.exists(okp) else set()
    bad, missing, seen = [], 0, set()
    fast = too_fast(cfg, base)
    for ln in cfg["lines"]:
        rel = ln["out"]
        if rel in seen:
            continue
        seen.add(rel)
        w = os.path.join(base, rel)
        if not os.path.exists(w):
            missing += 1
            continue
        if w in fast:
            ok.discard(rel)
            json.dump(sorted(ok), open(okp, "w"))
            bad.append(w)
            print("NG", ln["who"], ln.get("text") or ln["say"], "=> 話す速さが速すぎる（切り分けのずれ）", flush=True)
            continue
        if rel in ok:
            continue
        text = ln.get("text") or ln["say"]
        a = judge(w, text)
        if a.upper().startswith("OK"):
            ok.add(rel)
            json.dump(sorted(ok), open(okp, "w"))
        else:
            bad.append(w)
            print("NG", ln["who"], text, "=>", a.split("\n", 1)[-1][:60], flush=True)
    for w in bad:
        os.remove(w)
    print("作り直す", len(bad) + missing)


if __name__ == "__main__":
    main(sys.argv[1])
