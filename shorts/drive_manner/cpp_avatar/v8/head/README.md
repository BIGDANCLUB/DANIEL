# 水無瀬 v8 頭部

[正面](out/front.jpg) ・ [斜め](out/34.jpg) ・ [横](out/side.jpg) ・ [後ろ](out/back.jpg) ・ [元絵と重ねる](out/overlay.jpg) ・ [表情](out/expressions.jpg) ・ [骨の動作](out/motion.jpg)

## データの使い方

- `head.blend` は Blender 5.1 の編集用ファイルです。顔の開口部と頬は連続した四角面です。まぶた、口を囲む流れは [顔の網目](out/face_wire.jpg) と [斜め](out/loops_wire.jpg) で確認できます。テクスチャをファイルに同梱しています。
- `Minase` アーマチュアのカスタムプロパティを 0 から 1 へ動かすと、関係する全パーツのシェイプキーが連動します。両目を閉じるときは `blink`、片目ずつ閉じるときは `blinkLeft` と `blinkRight` を使います。両目と左右の同時加算、同じ部位の複数表情の過大な加算は避けてください。視線は v7 と同じ名前のモーフで虹彩と光を移動します。
- `head.glb` は Y 上、+Z 前、メートル単位です。v7 の初期位置・階層を保った全84骨を含みます。首は y=1.352 m まで。後ろ髪は head と HairNape、HairMid、HairEnds、HairTip、耳飾りは head と leftPendant、rightPendant で変形します。表情27種のほかに座位用の後ろ髪補正 `seatDrape` が入っています。
- GLB は同じ材質と動きの部品をまとめた描画用データです。[材質別内訳](out/counts.json) は保存後の .blend を開き直して連結成分と元の面数を集計しています。網目画像の `*_wire.jpg` では四角面を三角に分ける対角線を除いています。
- `COLOR_0` の R は陰影、G は輪郭線の幅倍率、B は束ごとのばらつきです。毛束の UV は根元を V=0、先端を V=1 にしています。色確認は `../look/studio.mjs` を通します。髪の帯のつやと陰影・輪郭線には共通シェーダーが必要です。汎用 GLB ビューアでは頂点色の扱いも異なります。襟や肩は確認用に体側 GLB を重ねています。頭部のファイルには含みません。

## 再生成

このディレクトリで実行します。Python に NumPy、Pillow、bpy 5.1.x、リポジトリに `../../out/minase_v7.vrm` が必要です。生成時はローカルの `.bpy51`、体側で共有している `../body/.work/b51`、環境の bpy の順に探します。確認画像の生成には Playwright と Chromium、共通 look、元絵、体側の GLB、Inter フォントを使用します。

```sh
nice -n 10 python3 build.py
nice -n 10 python3 check_glb.py
nice -n 10 python3 inspect_form.py
nice -n 10 python3 renders.py color wire
nice -n 10 python3 renders.py more expressions poses
```

形は `face.py`、`expression.py`、`detail.py`、`hair.py` で定義します。`atlas.py` と `paint.py` が UV と 2048 px の PNG を作り、同じ形状から `export.py` と `blender_scene.py` が GLB と編集用ファイルを作成します。網目確認用の辺は `out/.edges.json` に出力します。
