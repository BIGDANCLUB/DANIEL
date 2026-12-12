# 第5話の書き出し方

リポジトリ直下で始める。VOICEVOX は 127.0.0.1 のポート 50021、話者は 0。画面の大きさと速さは 1080×1920、30 fps で固定。作業場所はすべてこの作業コピーの `_work/`。旧版のコマや声は使わない。

## 声を作り、数コマ見る

```bash
mkdir -p _work/frames _work/out
export TMPDIR="$PWD/_work" PYTHONDONTWRITEBYTECODE=1
cd shorts/mamoru
python3 beppan_astra/timing.py
bash paper/ba/render.sh check
```

`timing.py` は共通の `voice.py` に台本を渡し、音声を `_work/voice/`、場面ごとのコマ数と字幕の時刻を `paper/ba/timing.json` に書く。巻き戻しも質問を読む時間から計算する。試し書き出しの保存先は `_work/test/`。場面名を付けるとその場面だけになる。例は `bash paper/ba/render.sh check glass match`。

## 全コマを作り、声と合わせる

同じシェルの `shorts/mamoru/` から続ける。

```bash
bash paper/ba/render.sh full
cd drive
python3 title2.py "$TMPDIR/frames/hook/f_0001.png" "$TMPDIR/out/title.mp4" 0 ../beppan_astra/title.json
cd ../beppan_astra
GRADE=paper python3 compose.py "$TMPDIR/frames" "$TMPDIR/out/main.mp4"
python3 finish.py
python3 check.py
```

`render.sh` は `PAGE=ba` で同時に最大3場面を描く。画は紙の素材を Canvas で重ね、床、建物、人物を別々に動かす。巻き戻しは合成時に前半の画を再利用する。`finish.py` は冒頭の実際のコマ数を引き、残りを本編に割り当てる。声と画を同じ比率で速めて、最後に音のピークを抑える。

`check.py` は両方の完成動画の長さと音量を表示し、場面の境目を含む一覧を `_work/*-check-*.jpg` に作る。台本や尺を変更したら、一覧にある時刻指定も見直す。
