"""Gemini に自作ショートの冒頭（最初の数秒）を見せて、スワイプされない冒頭への改善案を出させる。
usage: python3 gem_hook.py 冒頭.mp4 出力.md [お手本のYouTube URL]
キーは環境変数 GEMINI_API_KEY（値は表示しない）。"""
import json
import sys

sys.path.insert(0, __import__("os").path.dirname(__file__))
import gem_compare as G  # noqa: E402

mine, out = sys.argv[1], sys.argv[2]
ref = sys.argv[3] if len(sys.argv) > 3 else None
f = G.upload(mine)
prompt = """これは日本の YouTube ショート（縦型）の、最初の約8秒です。
チャンネル：実際の事件を、オリジナルキャラ「水無瀬（19歳の女子大生）」が体験して、防ぎ方を解説する。紙の切り絵（ペーパークラフト）風。
今の数字：ショートフィードで「スワイプして消去 60.5%／視聴を継続 39.5%」、残った人の平均視聴は長い。
最初の0〜2秒で止まってもらうことが課題です。この冒頭を秒単位で見て、日本語で答えてください。
1. 0秒・0.5秒・1秒・2秒・3秒の時点で、見る人の目に何が入り、何が分かり、何が分からないか
2. スワイプされる原因になっていそうな点（重要な順、理由つき）
3. 画（最初の1コマ・構図・動き・色・明るさ・水無瀬の見せ方）、文字（量・大きさ・位置・言葉）、声（最初の一言・速さ・声の高さ）、音（最初の音・BGM・効果音）、それぞれの具体的な直し方
4. 最初の一言・帯の文字の言いかえ案を5つ（各10字以内、強い・続きが気になる・うそや大げさにならない）
5. 「いちばん効く直し 上位5」（すぐ試せる順）
事実と違うあおりや、性的な見せ方は案に入れないでください。"""
parts = []
if ref:
    parts.append({"file_data": {"file_uri": ref}})
    prompt = "1本目はよく見られている参考のショート、2本目が自作です。参考の冒頭とくらべながら答えてください。\n" + prompt
parts += [{"file_data": {"file_uri": f["uri"], "mime_type": "video/mp4"}}, {"text": prompt}]
r = G.req(f"{G.API}/v1beta/models/{G.MODEL}:generateContent", json.dumps({"contents": [{"parts": parts}]}).encode(), {"Content-Type": "application/json"})
res = json.load(r)
txt = "".join(p.get("text", "") for p in res["candidates"][0]["content"]["parts"])
open(out, "w").write(txt)
print(txt)
