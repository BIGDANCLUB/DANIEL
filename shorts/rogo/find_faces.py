#!/usr/bin/env python3
"""絵の中の全部の顔（名前の無い人も）の場所を Gemini に聞いて ep/faces.json に書く。字幕・吹き出しはここをよける。python3 find_faces.py ep10"""
import base64, concurrent.futures as cf, glob, io, json, os, sys, time, urllib.request
from PIL import Image
ep = sys.argv[1]
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent"
Q = ('この絵に見えている人の顔を全部（横顔・小さい顔・後ろ向きの頭も）見つけて。写真や本の中の人は除く。JSON配列だけ：'
     '[{"box_2d":[ymin,xmin,ymax,xmax]}]（0〜1000）。顔とひたい・あごが入る大きさで。いなければ []。')


def f(p):
    im = Image.open(p).convert("RGB").resize((1280, 720))
    b = io.BytesIO(); im.save(b, "JPEG", quality=88)
    body = {"contents": [{"parts": [{"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(b.getvalue()).decode()}}, {"text": Q}]}],
            "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
    for _ in range(4):
        try:
            r = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
            j = json.loads(json.load(urllib.request.urlopen(r, timeout=90))["candidates"][0]["content"]["parts"][0]["text"])
            return os.path.basename(p)[:-4], [[round(v / 1000, 3) for v in (x["box_2d"][1], x["box_2d"][0], x["box_2d"][3], x["box_2d"][2])] for x in j]
        except Exception:
            time.sleep(4)
    return os.path.basename(p)[:-4], None


P = [p for p in sorted(glob.glob(f"{ep}/images/*.png")) if not os.path.basename(p).startswith(("MAP", "CHAR", "THUMB"))]
with cf.ThreadPoolExecutor(8) as ex:
    R = dict(ex.map(f, P))
json.dump(R, open(f"{ep}/faces.json", "w"), ensure_ascii=False, indent=0)
print(len(R), "枚 / 顔", sum(len(v or []) for v in R.values()), "/ 失敗", [k for k, v in R.items() if v is None])
