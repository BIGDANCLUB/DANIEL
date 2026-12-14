# DM-001 第3周の作り方

[比較と検査](../compare/round_3.md)・[台本 v3.2](../scripts_v3.md)・[必要な環境](../draft3/README.md)

このフォルダで `bash make.sh` を実行する。本番は `/home/user/out/drive_manner/draft4_r3.mp4`、一覧と検査値は `../compare/round_3*`。参考録画も外部の音声生成も不要。旧版のファイルは上書きしない。

- `edit.py` は draft3 の timeline.py、art.py をここで実行する。元の20本を同じ方法で切り出し、#14以降を第2周より15コマ後ろにずらす。口の動きとタイマーも合わせた。時刻表は [shots_b.json](shots_b.json) と [timing.json](timing.json)。
- [captions.json](captions.json) の start で1枚目を表示する。reveal がある時は1行目だけの画像を prefix から読み、reveal の時刻に2行目を足す。画像の境目で黒い縁が欠けないように、上の行を別に描く。編集後に元の台本と文字を照合する。
- `stage.js` で芝居とカメラ、`film.js` で照明、看板、字幕、時計、札を扱う。駐車場と喫茶店の図柄は外した。看板と精算機、タイマーはこの周専用の画像を作る。画像のキャッシュは .work/final_b に置く。元の人物や町、車のモデルは変更しない。
- 第2周と画、芝居、字幕の濃さが同じ部分には既存の本番画像を使った。キャッシュがなければ全コマを描く。全体を作り直す時は `REDRAW=1 bash make.sh`。途中で止めたら、変更がない限り `bash make.sh` で残りから再開できる。カットの一部だけ変えた場合は、そのカットの全コマを再描画する。例として `REDRAW=1 node render.cjs final_b $(seq 1613 1648)` で水無瀬の両手の動きを描き直せる。
- `mix.py` は環境音と効果音を合成し、使用時刻と素材別の音量を .work/sound.json に出す。映像を変えずに音を直したら `python3 mix.py && bash mux.sh && python3 verify.py`。FFmpeg でAACにした後の音量、ピーク、無音、元の声との相関も測る。
- `python3 -B ../draft3/geometry.py final_b` で板と車、切り返しのすき間を確認する。靴は `SHOES=1 REDRAW=1 node render.cjs final_b $(seq 272 369) $(seq 908 995) $(seq 1339 1370)` の shoe 行で確認できる。各行の値はコマ番号、両靴の頂点数、最低点の高さ、板の範囲内の最低点、地上17cm未満の最大Z、補正した高さ。単位はm。板の範囲外は高さ10以上、低い頂点がなければZは−10。
