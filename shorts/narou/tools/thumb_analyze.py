#!/usr/bin/env python3
"""ベンチマークのサムネ29枚を分析する。
  python3 thumb_analyze.py feat      # 1枚ずつ特徴を JSON で（再生数は見せない＝先入観なし）→ ../ref/thumb_features.json
  python3 thumb_analyze.py compare   # 上位8枚と下位8枚を並べて比べる → ../ref/thumb_compare.md
"""
import base64, io, json, os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import importlib.util
spec = importlib.util.spec_from_file_location("na", os.path.join(os.path.dirname(os.path.abspath(__file__)), "narou_analyze.py"))

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "..", "ref")


def gem(parts, max_tokens=16384, json_mode=False):
    import urllib.request, urllib.error, time
    key = os.environ["GEMINI_API_KEY"]
    cfg = {"temperature": 0.2, "maxOutputTokens": max_tokens}
    if json_mode:
        cfg["responseMimeType"] = "application/json"
    body = {"contents": [{"parts": parts}], "generationConfig": cfg}
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent"
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key})
    for a in range(5):
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                d = json.load(r)
            return "".join(p.get("text", "") for c in d.get("candidates", [])
                           for p in c.get("content", {}).get("parts", []) if not p.get("thought"))
        except Exception as e:
            print("err", e, file=sys.stderr); time.sleep(20 * (a + 1))
    sys.exit(1)


def img(vid, w=1280):
    im = Image.open(os.path.join(REF, "thumbs", vid + ".jpg")).convert("RGB")
    im = im.resize((w, w * 9 // 16))
    b = io.BytesIO(); im.save(b, "JPEG", quality=88)
    return {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(b.getvalue()).decode()}}


FEAT = """これは YouTube の異世界漫画動画のサムネイルです。見えるものだけを正確に読み取り、次の JSON だけを返してください（日本語）。
{
 "layout": "コマの分け方（例：左コマ・中央の縦帯・右コマ）",
 "panels": [{"position":"左/中央/右","who":"写っている人物・竜と、名前ラベルの文字","expression":"表情・ポーズ","bubble_text":"吹き出しの文字（そのまま）","bubble_color_words":"赤など色を変えている語"}],
 "band_text": "中央の帯の文字（そのまま、改行は/）",
 "band_color": "帯の色",
 "band_highlight_words": "帯の中で赤・青など色を変えた語",
 "text_char_count": "画面上の文字の合計のおよその文字数（数字）",
 "biggest_text": "いちばん大きく目立つ文字",
 "has_dragon": true/false,
 "has_king_or_royalty": true/false,
 "has_beautiful_woman_as_ally": true/false,
 "enemy_face": "敵役の表情（嘲笑・驚き・青ざめ など）",
 "hero_face": "主人公の表情",
 "reversal_visible": "ひっくり返し（立場の逆転）がサムネだけで伝わるか：はっきり/少し/伝わらない",
 "mystery_hook": "見た人が『どうなるの？』と思うポイント",
 "main_colors": "全体の主な色",
 "background": "背景",
 "readability_small": "スマホの小さい表示で読めそうか（読める/やや読める/読みにくい）と理由",
 "eye_catch": "最初に目に入るもの"
}"""


def feat():
    d = json.load(open(os.path.join(REF, "channel.json")))
    vids = d["videos"]

    def one(v):
        t = gem([img(v["id"]), {"text": FEAT}], 8192, True)
        try:
            j = json.loads(t)
        except Exception:
            j = {"raw": t}
        j.update(id=v["id"], title=v["title"], views=v["views"], sec=v["sec"], published=v["published"])
        print("ok", v["id"], file=sys.stderr)
        return j
    with ThreadPoolExecutor(8) as ex:
        out = list(ex.map(one, vids))
    out.sort(key=lambda x: -x["views"])
    json.dump(out, open(os.path.join(REF, "thumb_features.json"), "w"), ensure_ascii=False, indent=1)


CMP = """あなたは YouTube のサムネイル分析の専門家です。同じチャンネル（異世界の「見下され→ひっくり返し」漫画動画）のサムネイルを、
再生数の多い順に並べました。前半が上位8本、後半が下位8本です（再生数・公開日・題名つき）。
全サムネが同じ型（左コマ・中央の黄色い縦帯・右コマ）なので、型の中の「細かい違い」が大事です。
注意：公開日が新しい動画はまだ再生が伸びきっていない可能性があります。公開日も考えに入れてください。

日本語の Markdown で：
## 1. 全体の型（共通点）をくわしく：コマの役割、文字の量・大きさ・色、ラベル、吹き出し、人物の配置、色
## 2. 上位と下位の違い（表）：要素ごとに「上位の傾向」「下位の傾向」「根拠になったサムネ」
  要素の例：左コマの決めゼリフの強さ、敵の表情、竜の有無と大きさ、味方（強者）の種類、帯の文章の中身（数字・年数・意外な一言）、
  文字の量、いちばん大きな文字、逆転が一目でわかるか、色づかい、顔の大きさ、謎（続きが気になる）の作り方
## 3. 1本ずつ短評（上位8・下位8）：良い点／弱い点
## 4. 伸びるサムネの作り方（チェックリスト10項目）
## 5. 第1話「老いぼれ竜の世話係」のサムネ案を3つ
  話：45歳の竜舎番ボルグ。20年、王宮の年寄り竜グラウを世話してきたが、新しい竜舎長ケチャール（宰相の甥）に「老いぼれ竜の世話係なんか、もういらねえ」とクビにされる。
  実はグラウは王都に冬の加護を与えていた建国の守り竜。翌朝、王都は凍りつき、銀髪の女の姿になったグラウが国王の前で「この者を追い出すなら、我も、この国を出る」と言う。
  それぞれ：左コマ・帯の文字・右コマ・吹き出し・ラベル・色。なぜ伸びると思うか。
"""


def compare():
    f = json.load(open(os.path.join(REF, "thumb_features.json")))
    top, bot = f[:8], f[-8:]
    parts = [{"text": CMP}]
    for tag, group in (("上位", top), ("下位", bot)):
        for i, v in enumerate(group, 1):
            parts.append({"text": f"【{tag}{i}】再生{v['views']:,} / 公開{v['published']} / {v['sec']//60}分 / {v['title']}"})
            parts.append(img(v["id"], 960))
    t = gem(parts, 32768)
    open(os.path.join(REF, "thumb_compare.md"), "w").write("<!-- Gemini gemini-3.8-flash / 上位8・下位8のサムネ比較 -->\n\n" + t + "\n")


{"feat": feat, "compare": compare}[sys.argv[1]]()
