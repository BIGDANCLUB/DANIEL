#!/usr/bin/env python3
"""絵を Gemini に見せ、話す人物の顔の位置を読む → images.py の POS 用に face_pos.json を作る。
usage: python3 face_pos.py ep01"""
import base64, io, json, os, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
ep = os.path.join(HERE, "..", sys.argv[1])
sys.path.insert(0, ep)
import images as IM
NAMES = {"ボルグ": "BORG (dark-brown haired man about 45, leather apron)", "ケチャール": "KECHAR (blond nobleman, curled mustache, purple coat)",
         "グラウ": "GRAU (the dragon, or the tall silver-haired woman with horns)", "国王": "the KING (crown, gray beard)",
         "ピピ": "PIPI (small boy, orange hair, freckles)", "商人": "the MERCHANT (plump, top hat, striped coat)",
         "騎士": "a KNIGHT or the dragon-knight CAPTAIN in armor", "宰相": "the MINISTER (bald, thin, dark robes, gold chain)"}
speakers = {}
for l in open(os.path.join(ep, "script.txt"), encoding="utf-8"):
    l = l.strip()
    if l.startswith("@"):
        cur = l[1:]
    m = re.match(r"^([^#=@~:：][^:：]*)[:：]", l)
    if m and m.group(1) != "N":
        speakers.setdefault(cur, set()).add(m.group(1))


def ask(iid):
    who = sorted(speakers[iid])
    im = Image.open(os.path.join(ep, "images", iid + ".png")).convert("RGB").resize((960, 540))
    b = io.BytesIO(); im.save(b, "JPEG", quality=85)
    desc = "\n".join(f"- {w}: {NAMES[w]}" for w in who)
    prompt = (f"In this image, find the face (head) of each character below. Return JSON only: "
              f'{{"<key>": [x, y, size]}} where x, y are the center of the face as fractions of image width/height (0-1), '
              f"and size is the face height as a fraction of image height. If the character is not visible, use null. "
              f"If the character is a dragon, give the dragon's head.\n{desc}\nKeys: {who}")
    body = {"contents": [{"parts": [{"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(b.getvalue()).decode()}}, {"text": prompt}]}],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",
                                 data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    for a in range(4):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=120))
            t = "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"] if not p.get("thought"))
            return iid, json.loads(t)
        except Exception as e:
            print(iid, "err", e, file=sys.stderr); time.sleep(10 * (a + 1))
    return iid, None


with ThreadPoolExecutor(8) as ex:
    res = dict(ex.map(ask, sorted(speakers)))
json.dump(res, open(os.path.join(ep, "face_pos.json"), "w"), ensure_ascii=False, indent=1)
print(len(res), "枚", sum(1 for v in res.values() if v is None), "失敗")
