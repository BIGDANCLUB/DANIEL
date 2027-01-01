#!/usr/bin/env python3
"""声を1行ずつきびしく聞きくらべる。python3 check_voice.py ep10
- 台本にない言葉のかけら・抜け・読みまちがい（宿→しゅく、10時→きゅうじ など）があれば NG。
- NG の行は ep/_strict_bad.json に書く。--delete を付けると、その声を消す（story.py で作り直す）。
- OK の行は voice_gemini/_ok.json に覚えて、次からは聞かない。APIキーは環境変数 GEMINI_API_KEY（値は出さない）。"""
import base64, concurrent.futures as cf, json, os, subprocess, sys, time, urllib.request
ep = sys.argv[1]
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent"
okp = f"{ep}/voice_gemini/_ok.json"
ok = set(json.load(open(okp))) if os.path.exists(okp) else set()
L = {}
for c in json.load(open(f"{ep}/timeline.json"))["cuts"]:
    for it in c.get("items", []):
        if "wav" in it and it["wav"] not in ok:
            L[it["wav"]] = it["say"]


def judge(a):
    w, say = a
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{ep}/{w}", "-ac", "1", "-ar", "16000", "-f", "mp3", "-"], capture_output=True).stdout
    q = ("音声の日本語を、発音どおり全部ひらがなで書き起こしてから、台本と比べて。台本：「" + say + "」\n"
         "次のどれかなら ok は false：台本にない言葉やほかの文のかけらが入っている／台本の一部が抜けている／漢字や数字の読みがまちがっている（宿はやど、10時はじゅうじ、など）。"
         "「……」のところのため息や「あ」「はあ」、語尾ののばし、字の書き方のちがいは問わない。"
         'JSONだけで：{"kana":"","ok":true,"why":""}')
    b = {"contents": [{"parts": [{"inlineData": {"mimeType": "audio/mp3", "data": base64.b64encode(p).decode()}}, {"text": q}]}],
         "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
    for _ in range(4):
        try:
            r = urllib.request.Request(URL, data=json.dumps(b).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
            j = json.loads(json.load(urllib.request.urlopen(r, timeout=90))["candidates"][0]["content"]["parts"][0]["text"])
            return w, say, (j[0] if isinstance(j, list) else j)
        except Exception as e:
            err = type(e).__name__
            time.sleep(5)
    return w, say, {"ok": None, "why": "判定できず " + err, "kana": ""}


bad = []
with cf.ThreadPoolExecutor(8) as ex:
    for w, say, j in ex.map(judge, L.items()):
        if j.get("ok") is True:
            ok.add(w)
        else:
            bad.append(w)
            print("NG", w[-16:-4], say[:34], "=>", str(j.get("kana"))[:70], "|", str(j.get("why"))[:60])
json.dump(sorted(ok), open(okp, "w"))
json.dump(bad, open(f"{ep}/_strict_bad.json", "w"))
if "--delete" in sys.argv:
    for w in bad:
        os.remove(f"{ep}/{w}")
print(f"聞いた {len(L)} / NG {len(bad)}")
