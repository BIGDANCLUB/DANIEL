# DM-001 第2周の作り方

[比較と検査](../compare/round_2.md)・[台本 v3.2](../scripts_v3.md)・[元の制作環境](../draft3/README.md)

このフォルダで `bash make.sh` を実行すると、本番を `/home/user/out/drive_manner/draft4_r2.mp4` に書き出し、一覧画像と検査値を `../compare/round_2*` に保存する。参考動画は不要。旧版の映像や画像を書き換えない。

- `edit.py` は draft3 の timeline.py と art.py をこのフォルダで実行する。元の時刻表から本番用の [カット表](shots_b.json)、[声](timing.json)、[字幕](captions.json)と口の動きを作る。#14 以降の声だけ開始を45コマ遅らせ、元の音声の長さ・中身とセリフの順番は保つ。
- `stage.js` はカメラと芝居、`film.js` は合成、`lens.js` は第1周と同じ背景ぼけ。新しい会話の引きでは冒頭の人物の影を固定して使う。画像を一部作り直すときは、そのカットの頭から終わりまでを指定する。店内の会話なら `REDRAW=1 node render.cjs final_b $(seq 792 856)`。全体なら `REDRAW=1 bash make.sh`。
- `mix.py` は自作音を合成し、使用時刻と素材別の音量を `.work/sound.json` に出す。札を動かす場合は film.js、mix.py、verify.py の時刻を合わせる。音だけ直すなら `python3 mix.py && bash mux.sh && python3 verify.py`。
- 初回は第1周の未変更の本番画像を利用した。同じ画・同じ字幕と濃さのコマだけをこの周の作業用フォルダに複製し、変更部分は再描画した。新しい環境では全コマを作成する。すでにある画像は既定で再利用するので、時刻を変えたら全体を再描画する。

### 乗り降りの再検査

`stage.js` で金森の両靴の頂点を姿勢に合わせてワールド座標に直し、路面と板を囲う範囲から必要な高さを求める。板が上がった後は後ろ側の路面に着地する。今回の集計は [shoe_checks.json](shoe_checks.json)。本番を作り直す場合は次のように計測ログを出せる。

```bash
SHOES=1 REDRAW=1 node render.cjs final_b $(seq 272 369) $(seq 962 995) $(seq 1324 1355) > .work/shoes.log
```

`shoe` 行は、コマ番号、靴の頂点数、最低点の高さ、板の範囲内の最低点、地上17cm未満にある靴の最大Z、補正した高さの順。単位はm。板の範囲に頂点がなければ高さ10以上、低い位置に頂点がなければZは−10。板はZ 4.54〜5.06で判定。路面に対する靴の頂点の検査に限り、車内や全身の衝突判定は含まない。
