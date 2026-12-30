# 水無瀬 v8 頭部

**案 B　F13　[本編用 GLB](head_b.glb) ・ [編集用 Blender](head_b.blend) ・ [元絵・動画・F8・F13](out/outline_cover_b.jpg)**

[なぞった線とモデルの輪郭](out/outline_trace_b.jpg) ・ [正面と左右 32°](out/outline_compare_b.jpg) ・ [全 27 モーフ](out/outline_expressions_b.jpg) ・ [まばたきと笑い目](out/outline_blink_b.jpg) ・ [表情と視線](out/outline_gaze_b.jpg) ・ [5 回の見直し](out/outline_steps_b.jpg) ・ [採寸と調整の記録](EYE_OUTLINE.md) ・ [検査結果](out/outline_check_b.json)

元絵と m6_24 の線に沿って、案 B の目元を作り直しました。瞳の中心は F8 のままです。開きは横 92%、縦 108%。上まぶたの山は目頭から 42% の位置で、目尻の先へ約 5 mm 伸びます。上の毛束は目尻に 4 本、中央に短い 1 本、下は瞳の外側に 5 本です。閉じたときは下向きの弧に 4 本が残ります。

確認画像には組み立て時点の髪と体、顔の補正を反映しています。頭部単体には従来の髪が入っています。案 A は変更していません。

## これまでの比較

**F8　[元動画と F1、F8 の目元](out/eyes_video_b.jpg)** ・ [正面・左右 35°・横の顔と目](out/eyes_angles_b.jpg) ・ [全 27 モーフ](out/eyes_poses_b.jpg) ・ [表情と視線](out/eyes_gaze_b.jpg) ・ [F1 からの変化](out/eyes_steps_b.jpg) ・ [見直しの記録](EYE_REVIEW.md) ・ [目の検査結果](out/eyes_check_b.json)

F8 は案 B の目元だけを修正しました。上まぶたの山を外寄りにして目尻を F1 から 0.23 mm 下げました。瞳の位置で測った目の開きは元絵換算で 25.436 px、F1 は 25.435 px です。片目の上まつ毛は目尻から順に 8 本、5 本、2 本、下まつ毛は目尻に 7 本、中央に 4 本です。

瞳には光を 5 つ入れました。瞳孔の点と両側の短い棒は `Iris.png` に描き、上の 2 粒は `EyeShine` で虹彩の面に沿わせています。`Lash.png` と `EyeWhite_b.png` で目尻の赤茶をなじませました。骨、材質名、UV、表情名、目元以外の形は F1 と同じです。

**F1　[案 B の元絵・旧版・F1 と網目](out/soft_face.jpg)** ・ [まつげ、唇、耳、ほほえみの拡大](out/soft_face_detail.jpg) ・ [5 回の調整](out/soft_face_steps.jpg) ・ [笑顔を 5 方向から比較](out/soft_smile_f1.jpg)

S1 の記録　[以前の笑顔](out/soft_smile.jpg) ・ [調整の経過](out/soft_smile_steps.jpg) ・ 見本の [正面](ref_smile_front.png) と [斜め](ref_smile_34.png) ・ [見本の生成条件](SMILE_PROMPTS.md)

[元絵・A・B の比較](out/compare_ab.jpg) ・ [別担当の髪を組み込んだ状態](out/soft_face_fit.jpg) ・ [元絵の 4 表情と斜めの笑顔](out/reference_poses.jpg) ・ [左右 45° までの視線](out/gaze_ab.jpg) ・ [4 表情を正面と斜めで比較](out/morphs_ab.jpg)

| 案 | アニメーション用 | Blender 編集用 | 形の違い | 表情と集計 |
|---|---|---|---|---|
| A | [head.glb](head.glb) | [head.blend](head.blend) | あご先の丸みの幅は約 15 mm。頭頂からあご先まで 247.52 mm | [表情](out/expressions.jpg) ・ [材質別の面・部品数](out/counts.json) |
| B | [head_b.glb](head_b.glb) | [head_b.blend](head_b.blend) | あご先を 2.5 mm 短くし、丸みを約 18 mm に。口角を少し上げ、瞳の位置での目の開きは元絵換算で 27.44 px | [F13 の目元](out/outline_expressions_b.jpg) ・ [F1 の表情](out/expressions_b.jpg) ・ [材質別の面・部品数](out/counts_b.json) |

両案とも頭部、首、耳飾り、従来の髪と共通骨格を含みます。確認画像の襟と肩は `../body/body.glb` を重ねています。統合時に別担当の髪を使う場合は、材質が `Hair` または `HairInner` のメッシュだけを差し替えます。対象は `Fringe`、`Lengths`、`HairInner` です。`soft_face_fit.jpg` では実際に `../merge/assemble.py` で `../hair/hair.glb` と体を組み込んだ一時 VRM を表示しています。

## F1 の形と表情

顔と首は合計 **20,120 四角**です。S1 の 8,030 四角から 2.51 倍になりました。目と口は外側 16 周と奥へ折り返す 4 周で、まぶたと唇の厚みを作っています。ほかに耳の外輪と内側のひだ、まつげの束、虹彩と光のふちにも面を足しました。

| 部位 | S1 の四角 | F1 の四角 |
|---|---:|---:|
| 顔 | 7,214 | 18,248 |
| 首 | 816 | 1,872 |
| 左右の耳 | 1,408 | 3,360 |
| FaceSkin 合計 | 9,438 | 23,480 |

頬の中央を約 1.6 mm、口の横を約 1 mm 手前に出し、鼻先を小さく丸めました。目尻を約 3 mm 下げ、上まつげの幅を S1 の 80% にして黒に近い焦げ茶にしました。眉と下まぶたの線を細く淡くし、下唇に丸みと桃色のつやを足しました。あご先の高さは両案とも S1 の位置です。

S1 で上げた通常顔の口角と笑顔の動きを保ちました。`smile` を 1 にすると口幅は約 12% 広がり、口角はさらに 2.2 mm 上がります。下まぶたは瞳の位置で約 1.32 mm 上がり、頬もついてきます。上まぶたは下げずに瞳の光を残しました。頬の赤みは `FaceSkin` に薄く描いてあるので、通常顔にも少し見えます。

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
- [案 B の 4 方向](out/soft_face.jpg) は正面、真横、+32°、−32°。右の 2 列は髪と目の部品を外した網目です。斜めの元絵は傾きを戻した笑顔で、−32° の見本だけ左右を反転しました。S1 の比較用画像は [s1_views.jpg](out/s1_views.jpg) に保存しています。
- [F1 の笑顔の 5 方向](out/soft_smile_f1.jpg) は `../look/studio.mjs` の `shots` で撮影しました。距離 2.2 m、高さ 1.5 m、画角 8°、全 30 枚とも同じ切り取りです。左列は画像生成した見本 2 枚と、元絵の傾きを戻したものです。

## 使い方

- Blender 5.1 の `Minase` アーマチュアでカスタムプロパティを 0 から 1 へ動かすと、関係するパーツのシェイプキーが連動します。両目は `blink`、片目は `blinkLeft` と `blinkRight` です。`smile`、母音 1 つ、まばたきは各 1 まで同時に使えます。そのほかの表情間を切り替えるときは、同じ部位のウェイトの和が 1 を超えないように混ぜてください。視線は v7 と同じ名前のモーフで虹彩と光を移動します。
- GLB は Y 上、+Z 前、メートル単位。v7 の初期位置・階層を保つ全 84 骨です。首の下端は y=1.352 m。後ろ髪には head と HairNape、HairMid、HairEnds、HairTip、耳飾りには head と leftPendant、rightPendant を使います。表情 27 種に加え、座位での髪の補正 `seatDrape` が入っています。
- 2048 px のテクスチャを両形式に同梱しています。A は 7 枚、B は 8 枚です。毛束の UV は根元が V=0、先端が V=1 です。`COLOR_0` の R は陰影、G は輪郭線の幅倍率、B は部品ごとのばらつきです。髪の帯のつやと輪郭には共通の `../look/look.mjs` を使います。汎用ビューアでは頂点色の扱いが異なり、見た目が変わります。
- 色つきの 4 方向と A/B の比較には Three.js の PCFShadowMap を使いました。[同じ光での影の比較](out/shadows.jpg) では VSM を使ったときに頬に影の段が見えます。網目の画像は三角化で増えた対角線を除き、元の辺を表示します。

## 検査の範囲

保存した .blend を開き直し、つながっているメッシュごとに部品を数えます。各案 230 部品、48,458 四角、3,484 三角。GLB は同じ材質と動きの部品をまとめ、100,400 三角で描きます。従来の髪を除く頭部は 115 部品、34,420 四角、1,988 三角です。

GLB は A が約 14.70 MB、B が約 14.69 MB です。顔の表情には glTF 2.0 の `sparse` を使い、変化する頂点の位置と法線の差分を float32 のまま収録しました。独自に GLB を読む場合は `check_glb.py` の `read` に展開例があります。

[正面の測点 A](out/alignment.json) と [B](out/alignment_b.json) は、元絵での高さ 364 px を基準に、目頭・目尻・虹彩の中心・眉・鼻・口・あご先の計 11 点と、頬下からあご先を通る半周 181 方向を GLB の正投影で比べています。横顔と斜めは画像で確認します。

[形状検査 A](out/deformation.json) と [B](out/deformation_b.json) では、各案 3,681 通りで目と口を囲む 20 周のうち外側 16 周の投影の向きを確認します。全 351 組で 7 段階の切り替えを試し、笑顔・母音・まばたきを独立に重ねた場合も調べます。歯・舌と唇の距離は個別の口形と、笑顔に母音を重ねた 80 通りで測ります。二重の線の中央が皮膚に隠れないかも、両目で笑顔 4 段階とまばたき 6 段階を組み合わせて調べます。前髪との距離は元絵座標 y=109〜220 の額と毛束の奥行き差です。さらに出力した GLB で各 360 通りの笑顔・母音・まばたきを重ね、目と口の縁の上下と顔の三角形の面積を検査します。

## 再生成

### 案 B の目元

`eye_detail.py` でまぶた、まつ毛、眉、瞳の光の追従を、`eye_paint.py` で虹彩と目尻の色を調整します。案 B だけを生成して確認するときは、このフォルダで順に実行します。

```sh
nice -n 10 python3 build.py --b
nice -n 10 python3 check_glb.py --b
nice -n 10 python3 alignment.py --b
nice -n 10 python3 inspect_form.py --b
nice -n 10 python3 outline_review.py --verify
```

`outline_review.py` は `../merge/assemble.py` で一時 VRM を `.eye/` 内に作り、共通 look で角度別・輪郭・全モーフ・視線・まばたきの 5 枚を順に描きます。`--verify` の指定で、`eye_check.py` が GLB と VRM の両方を検査し、結果を `out/outline_check_b.json` に保存します。GLB の検証には `../../staff/.cache/node_modules/gltf-validator` を使います。

このフォルダに F8 の GLB を別途保管している場合は `--base F8.glb` を追加すると、同じ髪と体で F8 も描き、元絵・動画と並べた正面比較と F8 からの変更範囲の照合を行います。各版の推移は作業時の記録です。以前の `eye_review.py` は頭部単体の F8 確認用です。

### 共通の環境と両案の生成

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
nice -n 10 python3 soft_face.py
nice -n 10 python3 soft_face.py --fit
nice -n 10 python3 soft_smile.py
nice -n 10 python3 renders.py color wire
nice -n 10 python3 renders.py more poses details
nice -n 10 python3 renders.py expressions expressions_b
nice -n 10 python3 renders.py shadows
nice -n 10 python3 variants.py compare gaze poses match
```
