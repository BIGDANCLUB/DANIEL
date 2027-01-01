"""台本 script.md を VOICEVOX（四国めたん ノーマル）で読み上げ、out/voice/*.wav と out/timeline.json を作る。"""
import re, json, wave, urllib.request, urllib.parse
from pathlib import Path
R = Path(__file__).resolve().parent.parent; V = R / "out/voice"; V.mkdir(parents=True, exist_ok=True)
SP, API = 2, "http://127.0.0.1:50021"
READ = {"23区": "にじゅうさんく", "3本": "さんぼん", "3枚": "さんまい", "1回転": "いっかいてん", "6分の1": "ろくぶんのいち", "20分の1": "にじゅうぶんのいち",
        "1分54秒": "いっぷんごじゅうよんびょう", "6つ": "むっつ", "2つ": "ふたつ", "1つめ": "ひとつめ", "2つめ": "ふたつめ", "3つめ": "みっつめ", "何十年": "なんじゅうねん", "盾": "たて", "月の石": "つきのいし", "鋼": "はがね", "並べて": "ならべて", "雨も降ります": "あめもふります", "1本": "いっぽん", "2本": "にほん", "6本": "ろっぽん", "1枚": "いちまい", "1割": "いちわり", "2割": "にわり", "4割": "よんわり", "4つめ": "よっつめ", "5つめ": "いつつめ", "6つめ": "むっつめ", "3つ": "みっつ", "1分に": "いっぷんに", "2回転": "にかいてん", "何か月": "なんかげつ", "1.7倍": "いってんななばい", "2.4キロ": "にいてんよんキロ", "6.4キロ": "ろくてんよんキロ", "1キロ": "いちキロ", "数キロ": "すうキロ", "数トン": "すうトン", "数百万人": "すうひゃくまんにん", "数十万円": "すうじゅうまんえん", "二重": "にじゅう", "何倍": "なんばい", "1気圧": "いちきあつ", "銃の弾": "じゅうのたま", "受け皿": "うけざら", "放熱板": "ほうねつばん", "真上": "まうえ", "陸地": "りくち", "釣り合い": "つりあい", "畑": "はたけ", "隕石": "いんせき", "砂粒": "すなつぶ", "翼": "つばさ", "窒素": "ちっそ", "筒": "つつ", "帯": "おび", "土、": "つち、", "重さ": "おもさ", "一歩": "いっぽ", "1974年": "せんきゅうひゃくななじゅうよねん", "1990年代": "せんきゅうひゃくきゅうじゅうねんだい"}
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
        q.update(speedScale=0.97, intonationScale=0.95, prePhonemeLength=0.05, postPhonemeLength=0.05, pauseLengthScale=1.2, outputSamplingRate=48000)
        l["kana"] = q["kana"]
        f.write_bytes(post("/synthesis", json.dumps(q).encode(), speaker=SP))
        with wave.open(str(f)) as w: d = w.getnframes() / w.getframerate()
        l.update(start=round(now, 3), dur=round(d, 3)); now += d + 0.85
    now += 1.2
    out.append(dict(title=s["title"], start=round(start - 0.6, 3), end=round(now - 0.3, 3), lines=s["lines"]))
out[0]["start"] = 0.0; out[-1]["end"] = round(now + 2.5, 3)
json.dump(dict(fps=24, duration=out[-1]["end"], sections=out), open(R / "out/timeline.json", "w"), ensure_ascii=False, indent=1)
print("全体 %.1f 秒" % out[-1]["end"]); [print(f'{s["start"]:6.1f} {s["end"]-s["start"]:5.1f}s {s["title"]}') for s in out]
