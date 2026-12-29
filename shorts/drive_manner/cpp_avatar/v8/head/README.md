# 水無瀬 v8 頭部

**S1　[案 B のやわらかい笑顔を 5 方向から比較](out/soft_smile.jpg)** ・ [前版から 5 回の調整](out/soft_smile_steps.jpg) ・ 見本の [正面](ref_smile_front.png) と [斜め](ref_smile_34.png) ・ [見本の生成条件](SMILE_PROMPTS.md)

[元絵・A・B の比較](out/compare_ab.jpg) ・ [元絵の 4 表情と斜めの笑顔](out/reference_poses.jpg) ・ [左右 45° までの視線](out/gaze_ab.jpg) ・ [4 表情を正面と斜めで比較](out/morphs_ab.jpg)

| 案 | アニメーション用 | Blender 編集用 | 形の違い | 表情と集計 |
|---|---|---|---|---|
| A | [head.glb](head.glb) | [head.blend](head.blend) | あご先の丸みの幅は約 15 mm。頭頂からあご先まで 247.52 mm | [表情](out/expressions.jpg) ・ [材質別の面・部品数](out/counts.json) |
| B | [head_b.glb](head_b.glb) | [head_b.blend](head_b.blend) | あご先を 2.5 mm 短くし、丸みを約 18 mm に。口角を少し上げ、瞳の位置で目を A より約 6% 大きく開きます | [表情](out/expressions_b.jpg) ・ [材質別の面・部品数](out/counts_b.json) |

両案とも頭部、首、耳飾り、従来の髪と共通骨格を含みます。確認画像の襟と肩は `../body/body.glb` を重ねています。統合時に別担当の髪を使う場合は、材質が `Hair` または `HairInner` のメッシュだけを差し替えます。対象は `Fringe`、`Lengths`、`HairInner` です。

## S1 の表情

通常顔は R4 から口角を 0.6 mm 上げて眉をゆるめました。通常顔の目とあごの形は同じです。`smile` を 1 にすると口幅は約 12% 広がり、口角はさらに 2.2 mm 上がります。下まぶたは瞳の位置で約 1.32 mm 上がり、頬もついてきます。上まぶたは下げずに瞳の光を残しました。頬の赤みは `FaceSkin` に薄く描いてあるので、通常顔にも少し見えます。

| 見せたい表情 | 操作 |
|---|---|
| 口を閉じたほほえみ | `smile` |
| 笑いながら話す | `smile` に `aa`、`ih`、`ou`、`ee`、`oh` のいずれかを重ねる |
| ほほえんだままのまばたき | `smile` に `blink` を重ねる。左右の片目も使えます |
| 目を閉じた笑顔 | `closedSmile`。目元と頬だけなら `smilingEyes` |
| イラストのように口を開いた笑顔 | `openSmile`。開きを控えるときは `happy`、目も閉じて笑うときは `delight` |

## 確認画像

| 方向 | 色つき | 編集用の辺 |
|---|---|---|
| 正面 | [front](out/front.jpg) | [front_wire](out/front_wire.jpg) |
| 斜め 34° | [34](out/34.jpg) | [34_wire](out/34_wire.jpg) |
| 横 | [side](out/side.jpg) | [side_wire](out/side_wire.jpg) |
| 後ろ | [back](out/back.jpg) | [back_wire](out/back_wire.jpg) |

- [元絵と 50% で重ねた正面・横顔](out/overlay.jpg)、[下あごの輪郭](out/contour.jpg)、[運転席の角度で発音](out/driver.jpg)、[笑顔](out/illustration.jpg)
- [まぶたの動きと網目](out/eyelids.jpg)、[顔の網目](out/face_wire.jpg)、[斜めからの網目](out/loops_wire.jpg)、[瞳・石・口の拡大](out/details.jpg)、[骨の動作](out/motion.jpg)
- 方向別の写真、重ね合わせ、拡大と網目は A です。比較表の正面は `orig_faces.png` 左上、横は `orig_turnaround.png`、斜めは `orig_illust.png` の傾きを戻した笑顔です。イラストの角度と表情は 32° の通常顔と異なります。
- [元絵の表情との比較](out/reference_poses.jpg) は、上から通常顔、伏し目、驚き、困り顔、斜めの笑顔です。最下段はイラストの傾きを残し、モデルのカメラを横 21°、上 5°、傾き 33.5° にしました。笑顔は `openSmile` 1、視線は `lookLeft` 0.8 です。
- [笑顔の 5 方向](out/soft_smile.jpg) は `../look/studio.mjs` の `shots` で撮影しました。距離 2.2 m、高さ 1.5 m、画角 8°、全 30 枚とも同じ切り取りです。左列は画像生成した見本 2 枚と、元絵の傾きを戻したものです。

## 使い方

- Blender 5.1 の `Minase` アーマチュアでカスタムプロパティを 0 から 1 へ動かすと、関係するパーツのシェイプキーが連動します。両目は `blink`、片目は `blinkLeft` と `blinkRight` です。`smile`、母音 1 つ、まばたきは各 1 まで同時に使えます。そのほかの表情間を切り替えるときは、同じ部位のウェイトの和が 1 を超えないように混ぜてください。視線は v7 と同じ名前のモーフで虹彩と光を移動します。
- GLB は Y 上、+Z 前、メートル単位。v7 の初期位置・階層を保つ全 84 骨です。首の下端は y=1.352 m。後ろ髪には head と HairNape、HairMid、HairEnds、HairTip、耳飾りには head と leftPendant、rightPendant を使います。表情 27 種に加え、座位での髪の補正 `seatDrape` が入っています。
- 7 枚の 2048 px テクスチャは両形式に同梱しています。毛束の UV は根元が V=0、先端が V=1 です。`COLOR_0` の R は陰影、G は輪郭線の幅倍率、B は部品ごとのばらつきです。髪の帯のつやと輪郭には共通の `../look/look.mjs` を使います。汎用ビューアでは頂点色の扱いが異なり、見た目が変わります。
- 色つきの 4 方向と A/B の比較には Three.js の PCFShadowMap を使いました。[同じ光での影の比較](out/shadows.jpg) では VSM を使ったときに頬に影の段が見えます。網目の画像は三角化で増えた対角線を除き、元の辺を表示します。

## 検査の範囲

保存した .blend を開き直し、つながっているメッシュごとに部品を数えます。各案 230 部品、29,940 四角、3,064 三角。GLB は同じ材質と動きの部品をまとめ、62,944 三角で描きます。従来の髪を除く頭部は 115 部品、15,902 四角、1,568 三角です。

[正面の測点 A](out/alignment.json) と [B](out/alignment_b.json) は、元絵での高さ 364 px を基準に、目頭・目尻・虹彩の中心・眉・鼻・口・あご先の計 11 点と、頬下からあご先を通る半周 181 方向を GLB の正投影で比べています。横顔と斜めは画像で確認します。

[形状検査 A](out/deformation.json) と [B](out/deformation_b.json) では、各案 3,681 通りで目と口を囲む 13 周のうち外側 11 周の投影の向きを確認します。内側の 2 周は厚みのため奥に折り返します。全 351 組で 7 段階の切り替えを試し、笑顔・母音・まばたきを独立に重ねた場合も調べます。歯・舌と唇の距離は個別の口形と、笑顔に母音を重ねた 80 通りで測ります。二重の線の中央が皮膚に隠れないかも、両目で笑顔 4 段階とまばたき 6 段階を組み合わせて調べます。前髪との距離は元絵座標 y=109〜220 の額と毛束の奥行き差です。

## 再生成

このフォルダで実行します。作成環境は Python 3.13、NumPy、Pillow、bpy 5.1.2。骨格は `../../out/minase_v7.vrm` から読みます。bpy はローカルの `.bpy51`、体側で共有中の `../body/.work/b51`、Python 環境の順で探します。必要な場合は `nice -n 10 python3 -m pip install --no-deps --target .bpy51 bpy==5.1.2` でローカルに用意できます。

```sh
for option in '' '--b'
do
  nice -n 10 python3 build.py $option
  nice -n 10 python3 check_glb.py $option
  nice -n 10 python3 alignment.py $option
  nice -n 10 python3 inspect_form.py $option
done
```

A だけを生成する場合は `nice -n 10 python3 build.py`、B だけの場合は `nice -n 10 python3 build.py --b` を使います。`face.py`、`expression.py`、`detail.py`、`hair.py` は形状、`atlas.py` と `paint.py` は UV と色、`export.py` と `blender_scene.py` は出力を担当します。網目用の辺は `out/.edges.json` と `out/.edges_b.json` に保存されます。

確認画像の再生成には Node.js、Playwright の Chromium、リポジトリ内の Three.js、共通 look、体側 GLB、元絵、Inter と Noto Sans CJK JP、DejaVu Sans が必要です。各描画は順番に実行されます。

```sh
nice -n 10 python3 soft_smile.py
nice -n 10 python3 renders.py color wire
nice -n 10 python3 renders.py more poses details
nice -n 10 python3 renders.py expressions expressions_b
nice -n 10 python3 renders.py shadows
nice -n 10 python3 variants.py compare gaze poses match
```
