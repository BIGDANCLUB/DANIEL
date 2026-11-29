# 老後の失敗談シリーズ（長尺・横16:9・約20分）

参考：YouTube「老後の答え帖」。分析は `REFERENCE.md`。

## しくみ
- `epXX/script.txt` 台本（ナレーションの枠・吹き出し・絵の切りかえ・章）
- `epXX/slides.json` 解説スライド（答え合わせの表・チェックリスト）
- `epXX/config.json` 声（VOICEVOX）・間・BGM
- `epXX/images.py` 絵のリスト → `prompts.md`（Imagegen 用）と `images.json`（吹き出しの位置）
- `epXX/images/<ID>.png` 絵（無い絵は仮の絵になる）

## 作り方
```
bash ../tools/voicevox_setup.sh          # VOICEVOX を起動
python3 story.py ep01                    # 声を作って時間割（timeline.json, chapters.txt）
python3 render.py ep01                   # 場面ごとに書き出し → final.mp4（止まっても続きから）
python3 render.py ep01 --still 12 3.0    # 確認用の1枚
```
絵を差しかえたら、その絵を使う場面だけ書き出し直しになる。
