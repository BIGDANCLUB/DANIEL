"""参考の YouTube 動画を Gemini に見てもらい、型（構成・絵柄・音・字幕）をまとめる。

使い方: python3 naro/research/analyze_youtube.py VIDEO_ID [VIDEO_ID ...]
結果は naro/research/<VIDEO_ID>.md に保存（あればとばす＝続きから再開できる）。
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from tts_gemini import _request  # noqa: E402

MODEL = os.environ.get("ANALYZE_MODEL", "gemini-pro-latest")
HERE = os.path.dirname(os.path.abspath(__file__))

PROMPT = """この動画を、似た「型」の新しいシリーズを作るための参考として細かく分析してください。
キャラ・名前・ロゴ・音楽そのものはコピーしません。型だけを学びます。日本語で、見出しつきのMarkdownで答えてください。

1. 基本情報：タイトル、だいたいの長さ、画面の向き（縦/横）
2. 冒頭0〜10秒：何を見せ、何を言い、どう引きつけているか（秒ごと）
3. 話のあらすじ（起承転結）と、使われている「なろう系・漫画あるある」の型（例：自分だけが秘密を知っている、実は最強 など）
4. 場面リスト：場面ごとに「開始秒・場所・登場人物・出来事・カメラ（寄り/引き/動き）」の表。場面の数と平均の長さも
5. 絵柄：3Dの雰囲気、色、ライティング、キャラの体の形・頭身・顔の描き方、服、背景
6. 文字の出し方：字幕の位置・色・フチ・フォントの感じ、セリフ吹き出しや効果文字の有無
7. 声：ナレーションの有無、セリフの声（人の声/合成音声）、キャラごとの声のちがい
8. 音楽と効果音：BGMの雰囲気と切りかわり、効果音が入るタイミングの例
9. 視聴者を最後まで見させる工夫（引き・どんでん返し・次回への引き）
10. 同じ型で新しい話を作るときのテンプレート（場面ごとの秒数つき）
"""


def analyze(vid):
    out = os.path.join(HERE, f"{vid}.md")
    if os.path.exists(out):
        print(f"{vid}: すでにあるのでとばす")
        return
    body = {
        "contents": [{"parts": [
            {"file_data": {"file_uri": f"https://www.youtube.com/watch?v={vid}"}},
            {"text": PROMPT},
        ]}],
    }
    print(f"{vid}: {MODEL} で分析中…", flush=True)
    res = _request(f"models/{MODEL}:generateContent", body)
    text = "".join(p.get("text", "") for p in res["candidates"][0]["content"]["parts"])
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"# 参考動画 {vid}\n\nhttps://www.youtube.com/watch?v={vid}\n（{MODEL} による分析）\n\n{text}\n")
    print(f"{vid}: 保存 → {out}")


if __name__ == "__main__":
    for v in sys.argv[1:]:
        analyze(v)
