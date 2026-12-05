"""Gemini に参考元（YouTube）と自作の動画を見せて、ちがいを細かく出させる。
usage: python3 gem_compare.py 自作.mp4 出力.md [前回の指摘.md]
キーは環境変数 GEMINI_API_KEY（値は表示しない）。"""
import json
import os
import sys
import time
import urllib.request

KEY = os.environ["GEMINI_API_KEY"]
API = "https://generativelanguage.googleapis.com"
MODEL = os.environ.get("GEM_MODEL", "gemini-3.1-pro-preview")
REF = "https://www.youtube.com/watch?v=SWN7sO3tX74"


def req(url, data=None, headers=None, method=None):
    h = {"x-goog-api-key": KEY}
    h.update(headers or {})
    r = urllib.request.Request(url, data=data, headers=h, method=method)
    return urllib.request.urlopen(r, timeout=600)


def upload(path):
    size = os.path.getsize(path)
    r = req(f"{API}/upload/v1beta/files", json.dumps({"file": {"display_name": os.path.basename(path)}}).encode(),
            {"X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start", "X-Goog-Upload-Header-Content-Length": str(size),
             "X-Goog-Upload-Header-Content-Type": "video/mp4", "Content-Type": "application/json"})
    up = r.headers["X-Goog-Upload-URL"]
    r = req(up, open(path, "rb").read(), {"X-Goog-Upload-Offset": "0", "X-Goog-Upload-Command": "upload, finalize"})
    f = json.load(r)["file"]
    while f.get("state") == "PROCESSING":
        time.sleep(5)
        f = json.load(req(f"{API}/v1beta/{f['name']}"))
    return f


def main(mine, out, prev=None):
    f = upload(mine)
    prompt = """1本目はお手本の YouTube ショート、2本目はそれを参考に作った自作の動画です。
自作は「お手本と同じ形式・構成・テンポ・見せ方、絵と音楽の雰囲気」に近づけたいです（ただしお手本の映像・音声・キャラクター・メロディをそのまま写すことはしません。お題は別のニュース）。
次の項目ごとに、お手本と自作のちがいを具体的に（秒数つきで）挙げ、自作をお手本に近づけるための直し方を、重要な順に日本語で書いてください。
1. 絵のスタイル（線の太さ・色・塗り・影・質感・背景の描きこみ・明るさ・色の数）
2. 人物の描き方（体の形・顔・服のしわ・動きの自然さ・ポーズ）
3. カメラ（寄り引き・角度・動き・1カットの長さ・カット数）
4. 字幕（位置・大きさ・フォント・色・ふち・出るタイミング）
5. 巻き戻しの演出
6. ナレーション（声・速さ・間・抑揚）
7. BGM（楽器・テンポ・雰囲気・音量）と効果音（種類・量・タイミング・音量）
8. 最初の3秒と終わり方
9. 全体の長さとテンポ
最後に「いちばん効く直し 上位10」を箇条書きで。"""
    if prev:
        prompt += "\n\n前回の指摘（このうち直ったもの・まだのものも分けて書いてください）：\n" + open(prev).read()[:6000]
    body = {"contents": [{"parts": [{"file_data": {"file_uri": REF}}, {"file_data": {"file_uri": f["uri"], "mime_type": "video/mp4"}},
                                    {"text": prompt}]}]}
    r = req(f"{API}/v1beta/models/{MODEL}:generateContent", json.dumps(body).encode(), {"Content-Type": "application/json"})
    res = json.load(r)
    txt = "".join(p.get("text", "") for p in res["candidates"][0]["content"]["parts"])
    open(out, "w").write(txt)
    print(txt[-1500:])


if __name__ == "__main__":
    main(*sys.argv[1:])
