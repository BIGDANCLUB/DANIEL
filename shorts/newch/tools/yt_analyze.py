#!/usr/bin/env python3
"""YouTube 動画を Gemini に見せて分析し、Markdown で保存する。

使い方:
  python3 yt_analyze.py <動画ID> --prompt motion|intro [--start 0 --end 150 --fps 4]
  - APIキーは環境変数 GEMINI_API_KEY から読む（値は表示しない）
  - 結果は ../ref/<動画ID>_<prompt>.md
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, "..", "ref")
MODEL = os.environ.get("GEMINI_ANALYZE_MODEL", "gemini-3.8-flash")

PROMPTS = {
    "motion": """あなたは動画編集の分析者です。この動画（日本のシニア向け「漫画」ストーリー動画。静止画＋ナレーション）を最初から最後まで見て、
「絵が実際に動いている箇所（動画素材・AI動画化・部分アニメ・パーティクル等）」を全部洗い出してください。
カメラのズーム/パン（ケン・バーンズ）だけの箇所は「動き」に数えず、別に扱います。

出力は日本語の Markdown で、次の順に：

## 0. 基本情報
タイトル、チャンネル名、長さ、主人公と話のあらすじ（3行）、語りの形（一人称/三人称）。

## 1. 動いている箇所の一覧（表）
列：開始 m:ss | 終了 m:ss | 秒数 | 何が動くか（湯気・雪・水・火・人物の手・まばたき・髪・波 等） | 動きの種類（A=絵全体がAIで動画化されたような自然な動き / B=静止画にエフェクト素材を重ねた / C=人物の口・まばたきなど部品アニメ / D=実写素材） | その場面の役割（冒頭のつかみ・場面転換・感情の山・答え合わせ 等）
※ 見落としがないよう、少しでも絵の中身が動いていれば入れてください。時刻はできるだけ正確に。

## 2. 分布のまとめ
- 1分ごとの「動いている秒数」の表（0-1分, 1-2分, …）
- 最初の60秒・最初の3分で、動いている時間の割合（%）
- 動きの入れ方のパターン（例：章の頭の風景だけ、食べ物の湯気だけ、等）

## 3. 動きがない部分の作り
1枚あたりの平均秒数、ケン・バーンズの種類、切り替え（カット/ディゾルブ）の割合、全体の絵の枚数の見積もり。

## 4. まねするときの要点（5つ）
""",
    "intro": """この区間はシニア向け漫画ストーリー動画の冒頭です。1秒単位で注意深く見てください。
日本語の Markdown で、次を出してください。

## A. カット表（この区間すべて）
列：時刻 m:ss | 絵の内容 | 中身が動いているか（なし / 湯気・雪など部分 / 絵全体が動画） | 動きの詳しい説明（何が・どの方向に・どれくらい） | カメラ（ズームイン/アウト/パン/固定） | 切り替え（カット/ディゾルブ/暗転） | そのときの語り・セリフの要旨

## B. まとめ
- この区間で「中身が動いている」カットの数と合計秒数""",
    "verify": """この区間を1カットずつ厳しく確認してください。カメラのズーム・パン（絵全体が拡大・移動するだけ）は「動きなし」です。
「絵の中身が動いている」と言えるのは、カットの最初と最後のコマを比べて、人物の手・顔・目・体の位置や形、湯気・水・炎・雪・葉などが
変わっている場合だけです。推測で書かず、はっきり見えたものだけ書いてください。自信がないものは「不明」としてください。

日本語の Markdown で：
## 表
列：時刻 m:ss〜m:ss | 絵の内容 | 判定（動きなし / 部分だけ動く / 人物も動く / 不明） | 最初のコマと最後のコマで何が変わったか（具体的に）
## まとめ
- 「部分だけ動く」「人物も動く」それぞれのカット数と合計秒数
- 動くカットで、カメラのズーム・パンは同時に使われているか
""",
    "_unused": """
- この区間で「中身が動いている」カットの数と合計秒数
- 動くカットはどんな絵か（風景・食べ物・人物・小道具）。人物そのもの（顔・手・体）が動くことはあるか
- 1カットの動画の長さ（何秒くらいか）。同じカットの中で静止画→動画に切り替わることはあるか
- 動きの大きさ（かすかに揺れる程度か、はっきり動くか）
""",
}


def call(video_id, prompt_key, start, end, fps):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        sys.exit("GEMINI_API_KEY がありません")
    part = {"file_data": {"file_uri": f"https://www.youtube.com/watch?v={video_id}"}}
    meta = {}
    if start is not None:
        meta["start_offset"] = f"{start}s"
    if end is not None:
        meta["end_offset"] = f"{end}s"
    if fps:
        meta["fps"] = fps
    if meta:
        part["video_metadata"] = meta
    body = {
        "contents": [{"parts": [part, {"text": PROMPTS[prompt_key]}]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 32768},
    }
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=900) as r:
                data = json.load(r)
            break
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:500]
            print(f"[{video_id}] HTTP {e.code}: {msg}", file=sys.stderr)
            if e.code in (429, 500, 503) and attempt < 3:
                time.sleep(30 * (attempt + 1))
                continue
            sys.exit(1)
    text = "".join(p.get("text", "") for c in data.get("candidates", [])
                   for p in c.get("content", {}).get("parts", []))
    return text, data.get("usageMetadata", {})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video_id")
    ap.add_argument("--prompt", default="motion", choices=PROMPTS)
    ap.add_argument("--start", type=int)
    ap.add_argument("--end", type=int)
    ap.add_argument("--fps", type=float)
    a = ap.parse_args()
    text, usage = call(a.video_id, a.prompt, a.start, a.end, a.fps)
    os.makedirs(REF, exist_ok=True)
    suffix = f"_{a.start}-{a.end}" if a.prompt == "verify" else ""
    out = os.path.join(REF, f"{a.video_id}_{a.prompt}{suffix}.md")
    with open(out, "w") as f:
        f.write(f"<!-- Gemini {MODEL} / https://www.youtube.com/watch?v={a.video_id} "
                f"/ start={a.start} end={a.end} fps={a.fps} -->\n\n{text}\n")
    print(f"[{a.video_id}] 保存: {out} / tokens={usage.get('totalTokenCount')}")


if __name__ == "__main__":
    main()
