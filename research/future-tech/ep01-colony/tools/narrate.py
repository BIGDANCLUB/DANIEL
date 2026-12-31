"""台本 script.md を VOICEVOX（玄野武宏）で読み上げ、out/voice/*.wav と out/timeline.json を作る。"""
import re, json, wave, urllib.request, urllib.parse
from pathlib import Path
R = Path(__file__).resolve().parent.parent; V = R / "out/voice"; V.mkdir(parents=True, exist_ok=True)
SP, API = 11, "http://127.0.0.1:50021"
READ = {"23区": "にじゅうさんく", "3本": "さんぼん", "3枚": "さんまい", "1回転": "いっかいてん", "6分の1": "ろくぶんのいち", "20分の1": "にじゅうぶんのいち",
        "1分54秒": "いっぷんごじゅうよんびょう", "6つ": "むっつ", "2つ": "ふたつ", "1つめ": "ひとつめ", "2つめ": "ふたつめ", "3つめ": "みっつめ", "何十年": "なんじゅうねん", "盾": "たて", "月の石": "つきのいし", "鋼": "はがね"}
t = (R / "script.md").read_text(encoding="utf-8")
secs, cur = [], None
for line in t.splitlines():
    m = re.match(r"^## (.+)", line)
    if m: cur = dict(title=m[1], lines=[]); secs.append(cur); continue
    m = re.match(r"^- `([A-Z]-\d+)` (.+)$", line)
    if m and cur is not None: cur["lines"].append(dict(id=m[1], text=m[2].replace("★", "").strip()))
def post(path, data=None, **q):
    r = urllib.request.Request(API + path + ("?" + urllib.parse.urlencode(q) if q else ""), data, {"Content-Type": "application/json"}, method="POST")
    return urllib.request.urlopen(r, timeout=120).read()
now, out = 1.0, []
for s in secs:
    if not s["lines"]: continue
    start = now
    for l in s["lines"]:
        say = l["text"]
        for a, b in READ.items(): say = say.replace(a, b)
        f = V / (l["id"] + ".wav")
        q = json.loads(post("/audio_query", text=say, speaker=SP))
        q.update(speedScale=0.95, intonationScale=0.9, prePhonemeLength=0.05, postPhonemeLength=0.05, pauseLengthScale=1.2, outputSamplingRate=48000)
        f.write_bytes(post("/synthesis", json.dumps(q).encode(), speaker=SP))
        with wave.open(str(f)) as w: d = w.getnframes() / w.getframerate()
        l.update(start=round(now, 3), dur=round(d, 3)); now += d + 0.55
    now += 0.9
    out.append(dict(title=s["title"], start=round(start - 0.6, 3), end=round(now - 0.3, 3), lines=s["lines"]))
out[0]["start"] = 0.0; out[-1]["end"] = round(now + 2.5, 3)
json.dump(dict(fps=24, duration=out[-1]["end"], sections=out), open(R / "out/timeline.json", "w"), ensure_ascii=False, indent=1)
print("全体 %.1f 秒" % out[-1]["end"]); [print(f'{s["start"]:6.1f} {s["end"]-s["start"]:5.1f}s {s["title"]}') for s in out]
