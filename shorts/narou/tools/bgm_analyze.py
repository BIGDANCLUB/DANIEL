#!/usr/bin/env python3
"""動画の BGM を Gemini に聞かせて調べる。usage: python3 bgm_analyze.py <ID> → ../ref/bgm_<ID>.md"""
import os, sys
sys.argv = [sys.argv[0], "x"] + sys.argv[1:]
import importlib.util
spec = importlib.util.spec_from_file_location("na", os.path.join(os.path.dirname(os.path.abspath(__file__)), "narou_analyze.py"))
src = open(spec.origin).read().replace("\nmain()\n", "\n")
ns = {"__file__": spec.origin}; exec(compile(src, spec.origin, "exec"), ns)
vid = sys.argv[2]
P = """この動画（異世界ものの漫画動画）の BGM（背景音楽）だけに注目して、最初から最後まで聞いてください。日本語の Markdown で：

## 1. BGM の切りかわり一覧（表）
列：開始 m:ss | 終了 m:ss | 場面（何が起きているか） | 曲の特徴（ジャンル・主な楽器・テンポのおよその BPM・長調/短調・雰囲気） | 前に出てきた曲と同じか（同じなら「曲A」のように記号をそろえる） | 曲の名前・作曲者がわかれば（自信の度合いも。わからなければ「不明」）
## 2. 使われている曲のまとめ（曲A, 曲B…ごとに）
特徴、どんな場面で使うか、全体の何%くらいの時間か、似た曲を探すための検索キーワード（日本語と英語。例：「ファンタジー 宮廷 ワルツ フリーBGM」）
## 3. 音量と入れ方
声に対する BGM の大きさ、切りかえ方（フェード・急に止める）、無音にする場面、効果音との関係
## 4. まねするための BGM の割り当ての型（場面の種類 → 曲の種類）
推測は推測と書くこと。曲名は確かなときだけ書くこと。"""
text, u = ns["gem"]([ns["video"](vid, fps=0.2), {"text": P}])
ns["save"](f"bgm_{vid}.md", f"https://youtu.be/{vid} BGM fps=0.2", text, u)
