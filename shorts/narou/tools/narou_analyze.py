#!/usr/bin/env python3
"""なろうシリーズ：ベンチマーク（@isekaibara）を Gemini で3周分析する。

  python3 narou_analyze.py r1meta                 # 1周目a：題名・数字・サムネ（画像）からチャンネルの型
  python3 narou_analyze.py r1 <ID>                # 1周目b：動画をざっと見て あらすじ・型（fps 0.25）
  python3 narou_analyze.py r2 <ID>                # 2周目：構成を細かく（fps 1）
  python3 narou_analyze.py r3 <ID> <start> <end> [fps]   # 3周目：区間を細かく確かめる
キー：GEMINI_API_KEY（値は表示しない）。結果は ../ref/
"""
import base64, io, json, os, sys, time, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "..", "ref")
MODEL = os.environ.get("GEMINI_ANALYZE_MODEL", "gemini-3.8-flash")

R1META = """あなたは YouTube チャンネルの分析者です。以下は異世界ものの「漫画動画」チャンネル（@isekaibara、2026年9月末開設）の全動画データ（再生数順）と、
上位動画のサムネイル画像です（画像の順番は一覧の上から）。日本語の Markdown で、まねして新チャンネルを作るための分析をしてください。

## 1. チャンネルの型（ジャンル・題材・主人公の立場・敵役・ひっくり返し方・視聴者層の推定）
## 2. 題名の型（構造をテンプレート化。「」の使い方、w の使い方、数字の入れ方、…で終える、【異世界】、文字数）。伸びた題名と伸びない題名の違い
## 3. 長さ・投稿頻度と再生数の関係
## 4. サムネの型（レイアウト・コマ数・文字の位置と色・ラベル・吹き出し・表情・色づかい）。全サムネで共通する点と違う点
## 5. 題材のパターン分類（追放もの・婚約破棄・竜・聖女など）と、それぞれの再生数
## 6. まねするときの要点（7つ）と、避けるべき点

データ：
"""

R1 = """この動画（異世界ものの漫画動画）をざっと見てください。日本語の Markdown で短く：
## 基本：題名、長さ、主人公（性別・身分・能力）、語りの視点（一人称/三人称）、声（ナレーター1人か、キャラごとに声優がいるか、人数）
## あらすじ（ネタバレ込み・8行以内）
## 話の山の位置（見下される場面・ひっくり返る場面・ざまぁ・ハッピーエンド）を m:ss で
## 絵の作り：静止画か、動く絵はあるか、吹き出しや字幕の有無、BGM の雰囲気
"""

R2 = """あなたは動画編集と脚本の分析者です。この動画（異世界ものの漫画動画）を最初から最後まで見て、まったく同じ構成で別の話を作れるように、
日本語の Markdown で細かく分析してください。推測は「推測」と書いてください。

## 0. 基本情報（題名、長さ、主人公、語りの視点、あらすじ5行）
## 1. 冒頭のつかみ（0:00〜1:00 を 5〜10秒ごとに。何を見せ、何を言うか。題名の場面をいつ見せるか。自己紹介はいつか）
## 2. 話の流れ（章立て）：開始 m:ss | 章の内容 | 役割（見下し・過去・逆転の前ぶれ・ざまぁ・その後 など） | 長さ
## 3. 語りと声：ナレーションの視点、話す速さ（字/分の推定）、声の人数と役（男女・年代）、キャラの声に演技があるか、心の声の扱い
## 4. 絵：全体の絵の枚数の推定、1枚の平均秒数、切り替え（カット/ディゾルブ/暗転/スライド）、カメラ（ズーム・パン・揺れ）、絵柄（アニメ調か等）、同じ絵の使い回し
## 5. 文字：字幕（位置・色・縁取り・フォント・常に出るか）、吹き出し（縦/横・位置）、名前ラベル、強調文字（大きい赤文字など）
## 6. 動く絵：絵の中身が動く箇所（AI 動画化・エフェクト重ね・揺れ）の時刻・秒数・何が動くか。最初の1分と後半でどう違うか
## 7. 音：BGM（曲調・場面で変わるか・音量）、効果音（どんな場面で何の音）、無音の使い方
## 8. 終わり方：最後の1分の流れ、締めの言葉、登録のお願い、終わり画面
## 9. まねするための台本テンプレート（章ごとの秒数と中身の型）
"""

R3 = """この区間（{start_mmss}〜{end_mmss}）だけを、1カットずつ厳しく見てください。推測で書かず、見えた・聞こえたものだけ書き、自信がないものは「不明」と書いてください。
カメラのズーム・パン（絵全体の拡大・移動）は「中身の動き」に数えません。

日本語の Markdown で：
## 表（この区間の全カット）
列：時刻 m:ss〜m:ss | 絵の内容 | カメラ（固定/ズームイン/ズームアウト/パン/揺れ） | 中身の動き（なし / 部分（湯気・光・炎など） / 人物も動く / 不明）と何が変わったか | 切り替え（カット/ディゾルブ/暗転/白フラッシュ 等） | 画面の文字（字幕・吹き出し・ラベルの位置と色） | 語り・セリフ（要旨）と話者（ナレ/キャラ名・男女） | 効果音
## まとめ
- カット数、1カット平均秒数
- 中身が動くカット：数と合計秒数（部分 / 人物も動く に分けて）
- 字幕・吹き出しの出し方の決まり
- この区間の役割（つかみ・本編・締め など）
"""


def gem(parts, max_tokens=32768):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        sys.exit("GEMINI_API_KEY がありません")
    body = {"contents": [{"parts": parts}],
            "generationConfig": {"temperature": 0.2, "maxOutputTokens": max_tokens}}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=1200) as r:
                data = json.load(r)
            break
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:400]
            print(f"HTTP {e.code}: {msg}", file=sys.stderr)
            if e.code in (429, 500, 503, 504) and attempt < 4:
                time.sleep(30 * (attempt + 1)); continue
            sys.exit(1)
        except Exception as e:  # タイムアウトなど
            print("err", e, file=sys.stderr)
            if attempt < 4:
                time.sleep(20); continue
            sys.exit(1)
    text = "".join(p.get("text", "") for c in data.get("candidates", [])
                   for p in c.get("content", {}).get("parts", []) if not p.get("thought"))
    return text, data.get("usageMetadata", {})


def video(vid, start=None, end=None, fps=None):
    part = {"file_data": {"file_uri": f"https://www.youtube.com/watch?v={vid}"}}
    meta = {}
    if start is not None: meta["start_offset"] = f"{start}s"
    if end is not None: meta["end_offset"] = f"{end}s"
    if fps: meta["fps"] = fps
    if meta: part["video_metadata"] = meta
    return part


def mmss(s):
    return f"{int(s)//60}:{int(s)%60:02d}"


def save(name, head, text, usage):
    os.makedirs(REF, exist_ok=True)
    out = os.path.join(REF, name)
    with open(out, "w") as f:
        f.write(f"<!-- Gemini {MODEL} / {head} -->\n\n{text}\n")
    print(f"保存: {out} / tokens={usage.get('totalTokenCount')}")


def main():
    mode = sys.argv[1]
    if mode == "r1meta":
        from PIL import Image
        d = json.load(open(os.path.join(REF, "channel.json")))
        vids = sorted(d["videos"], key=lambda v: -v["views"])
        lines = [f"{i}. 再生{v['views']:,} / {v['sec']//60}:{v['sec']%60:02d} / 公開{v['published']} / 高評価{v['likes']} / コメント{v['comments']} / {v['title']}"
                 for i, v in enumerate(vids, 1)]
        parts = [{"text": R1META + "\n".join(lines) + "\n\n概要欄（共通）:\n" + vids[0]["description"]}]
        for v in vids[:16]:
            im = Image.open(os.path.join(REF, "thumbs", v["id"] + ".jpg")).convert("RGB").resize((960, 540))
            b = io.BytesIO(); im.save(b, "JPEG", quality=85)
            parts.append({"text": f"サムネ：{v['title'][:30]}…（再生{v['views']:,}）"})
            parts.append({"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(b.getvalue()).decode()}})
        text, u = gem(parts)
        save("r1_channel.md", "題名・数字・サムネ16枚", text, u)
    elif mode == "r1":
        vid = sys.argv[2]
        text, u = gem([video(vid, fps=0.25), {"text": R1}], 8192)
        save(f"r1_{vid}.md", f"https://youtu.be/{vid} fps=0.25", text, u)
    elif mode == "r2":
        vid = sys.argv[2]
        text, u = gem([video(vid, fps=1), {"text": R2}])
        save(f"r2_{vid}.md", f"https://youtu.be/{vid} fps=1", text, u)
    elif mode == "r3":
        vid, s, e = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
        fps = float(sys.argv[5]) if len(sys.argv) > 5 else 2
        p = R3.format(start_mmss=mmss(s), end_mmss=mmss(e))
        text, u = gem([video(vid, s, e, fps), {"text": p}])
        save(f"r3_{vid}_{s}-{e}.md", f"https://youtu.be/{vid} {mmss(s)}-{mmss(e)} fps={fps}", text, u)


main()
