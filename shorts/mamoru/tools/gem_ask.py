"""Gemini に動画ファイルを見せて質問する。usage: python3 gem_ask.py 動画.mp4 出力.md "質問"  （キーは GEMINI_API_KEY、表示しない）"""
import json
import sys
import urllib.request

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import gem_compare as G  # noqa: E402

f = G.upload(sys.argv[1])
body = {"contents": [{"parts": [{"file_data": {"file_uri": f["uri"], "mime_type": "video/mp4"}}, {"text": sys.argv[3]}]}]}
r = G.req(f"{G.API}/v1beta/models/{G.MODEL}:generateContent", json.dumps(body).encode(), {"Content-Type": "application/json"})
txt = "".join(p.get("text", "") for p in json.load(r)["candidates"][0]["content"]["parts"])
open(sys.argv[2], "w").write(txt)
print(txt)
