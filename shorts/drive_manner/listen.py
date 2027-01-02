"""Gemini に音を聞かせる時は、必ずこれを通す（ユーザー「何がそんなにクレジット喰っているの」・2027-01-03）。
・使うのは安い flash だけ（pro は使わない）。考える量は少なめ。
・1日に LIMIT 回まで。こえたら止まる（どうしても要る時は、ユーザーに聞いてから LISTEN_LIMIT を上げる）。
・使ったトークン数を gemini_usage.jsonl に書き残す。  合計を見る：python3 listen.py
"""
import base64, json, os, sys, time, urllib.error, urllib.request
from pathlib import Path
MODEL = "gemini-3.8-flash"; LIMIT = int(os.environ.get("LISTEN_LIMIT", 60)); LOG = Path(__file__).with_name("gemini_usage.jsonl")
day = lambda: time.strftime("%Y-%m-%d", time.gmtime(time.time() + 9 * 3600))
def rows(): return [json.loads(l) for l in LOG.read_text().splitlines()] if LOG.exists() else []
def ask(wav, question, js=True):
    if sum(r["day"] == day() and not r.get("rec") for r in rows()) >= LIMIT: raise SystemExit(f"今日はもう {LIMIT} 回聞かせた。ここで止める")
    cfg = {"thinkingConfig": {"thinkingLevel": "low"}}
    if js: cfg["responseMimeType"] = "application/json"
    body = {"contents": [{"parts": [{"inlineData": {"mimeType": "audio/wav", "data": base64.b64encode(Path(wav).read_bytes()).decode()}}, {"text": question}]}], "generationConfig": cfg}
    r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent", data=json.dumps(body).encode(), headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"], "Content-Type": "application/json"})
    try: d = json.load(urllib.request.urlopen(r, timeout=70))
    except urllib.error.HTTPError as e:
        if e.code in (402, 429): raise SystemExit(f"Gemini {e.code}：クレジット切れか上限。くり返さない")
        raise
    u = d.get("usageMetadata", {})
    with LOG.open("a") as f: f.write(json.dumps({"day": day(), "in": u.get("promptTokenCount"), "out": u.get("candidatesTokenCount"), "think": u.get("thoughtsTokenCount")}) + "\n")
    t = d["candidates"][0]["content"]["parts"][0]["text"]; return json.loads(t) if js else t
if __name__ == "__main__":
    for k in sorted({r["day"] for r in rows()}): A = [r for r in rows() if r["day"] == k]; R = [r for r in A if not r.get("rec")]; Q = [r for r in A if r.get("rec")]; print(k, "聞いた", len(R), "回", {q: sum(r[q] or 0 for r in R) for q in ("in", "out", "think")}, "録音", len(Q), "本", round(sum(r["sec"] for r in Q)), "秒")
