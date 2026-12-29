# 水無瀬 v8　体・服・靴

[頭部との組み合わせ](out/together.jpg)　[元絵との重ね合わせ](out/overlay.jpg)　[網目](out/wire.jpg)　[姿勢](out/poses.jpg)　[手](out/hands.jpg)

- **[body.blend](body.blend)** に編集用の四角形、UV、骨、ウェイト、シェイプキー、画像12枚を収録。材質と部位で14オブジェクトにまとめています。編集モードでカーソルを合わせて `L` を押すと、ひと続きの部品を選べます。部品名と頂点・面の範囲は各オブジェクトの `islands`、通し番号は面属性 `part_id` に記録しました。
- **[body.glb](body.glb)** はメートル単位、Yが上、+Zが前のTポーズです。v7の84骨を親子関係と初期位置ごと引き継ぎ、初期回転はすべて恒等です。衣服から見える分の肌を作っています。顔・髪・首は頭部担当のデータに含まれます。
- [実測値](out/counts.json) はBlender 5.1.2でファイルを開き直し、辺でつながった頂点の集合を部品として集計しています。24,987四角、三角8枚、221部品。三角は左右の靴底とヒール底の端だけです。GLBでは49,982三角、12,261,872バイトです。
- 立ち姿は [正面](out/front.jpg)・[斜め](out/34.jpg)・[横](out/side.jpg)・[後ろ](out/back.jpg)。[Tポーズ](out/T.jpg)、[襟・腰](out/cloth.jpg)、[ブーツ](out/boots.jpg) もあります。各方向の `*_wire.jpg` と `wire.jpg` では元の四角の辺を表示しています。
- `overlay.jpg` の水色は体の外形です。元絵の頭頂から靴底を1.657 mにそろえ、同じ倍率で3方向を重ねました。元絵の正面と背面は指先が少し下まで届きます。v7の骨と承認済みの手の長さを優先しました。

## 造形と材質

手は `../../v7hands/hand.py` の曲面上で、指の関節を横切る輪と指の股の共有辺を残しながら、片手1,432四角に再配置。手首から中指先まで132.092 mmです。親指の付け根をならし、爪10枚は指と同じ重みを面上で補間しています。

[ニットの前身頃](out/knit.jpg) には12本のリブが通り、紺の丸い袖ぐり、赤い襟と紺の上下の折り返しが別々の部品です。襟の赤い帯は正面約28本、全周56本の細いリブで、編み目は色と法線で表現しています。襟上は約1.400〜1.408 m。14本のひだは、深さと裾の幅を場所によって変えています。腰から10 cm下で、両隣の山の平均と谷の奥行きの差は約8〜12 mmです。ひざの下でひだの流れがゆるく曲がり、裾での山と谷の奥行きの差は前中央が約25 mm、横は約39〜42 mmです。裾に約6 mmの折り返しがあり、内側に裏布を重ねています。ベルトは穴4か所と金具、針と軸、通し6個、前2個の通しに糸36本を配置。ブーツは片足にファスナーの歯48個、引き手、つま先に沿う浅い縫い線、積み上げたヒールと底の層があります。

`textures/` は2048角PNGです。Yarnは編み目、Twillは布目、Hideは革のしぼを色・法線・粗さに分けています。Porcelainは肌、Pearlは爪、Hardwareは金具です。左右同型の部品でUVを共有しています。`COLOR_0` のRは陰影、Gは輪郭幅、Bは部品ごとの変化を表します。確認画像では `../look/look.mjs` がこれを解釈します。一般的なglTFビューアでは頂点色が直接乗り、見え方が変わります。

## 動かし方と検査

- `seatDrape` を座る時に1にします。腰からひざにかけて布を前に送り、両脇と裾を下へ落とします。着席の途中でひざの前に布を送るため、前側の布は太ももの骨にも最大22.3%追従します。立位で揺らす骨は `Skirt0`〜`Skirt7` とそれぞれの `Hem` です。
- 運転では `pose.mjs` が実車GLBのハンドル位置を使い、v7handsの `wheelGoal`、`reachHand`、`applyShape(...,'wheel')` で両手を置きます。これに `seatDrape` と `wheelGrip` を重ねます。`spoonHold` は食事用です。指を曲げる角度は骨で決め、モーフで肩・関節・親指の付け根を補正します。袖ぐりの裏・表とニットと肌は同じ範囲を上腕に追従させています。
- [姿勢の検査](out/checks.json) はT、立ち、片腕上げと反対のひじ曲げ、両ひじ90度、着席、運転、食事の7姿勢です。各部品の自己交差、四肢同士、四肢と身頃・スカート・裏布・靴、爪と指、裾と裏布、運転時のリムとの交差を三角形で調べます。袖ぐりの縫い付けやベルト下の布など、意図して接合した部品同士は判定から外しています。さらに5通りの移行を各20分割し、端点を除く合計95姿勢でも検査しています。[着席の経過](out/motion.jpg) と [肩の動き](out/fit.jpg) を参照してください。ハンドルは運転姿勢で検査します。未検査の角度や別の車両での無干渉は保証していません。
- [glTF Validatorの結果](out/validator.json) と骨の照合はGLBを対象にしています。GLBとBlenderで形状と各モーフを比較した最大の差は0.0001802 mmです。埋め込みPNG全12枚は両ファイルと `textures/` でバイト単位で一致しています。`together.jpg` は描画時に別ファイルの頭を合わせた確認用です。椅子とハンドルも姿勢確認用です。

## 古い立ち動作を再生する場合

[legacy.mjs](legacy.mjs) から `adjustStandingTake` を読み込み、旧v7のキーフレームを骨に適用した直後に毎フレーム1回 `adjustStandingTake(scene, takeName)` を呼びます。

v7のVRMに収録された古い待機・振り向き・挙手などをそのまま再生すると、下ろした手とスカート、指同士に重なりが出ます。既存の動画やVRMは変更していません。

`scene` は骨名で検索できるモデルのルートです。`Waiting`、`Notice`、`Turn`、`RaiseHand`、`CallStaff`、`Vowels` の6本で、下ろした腕をわずかに開き、v7handsの指の角度に置き換えます。挙手の深いひじ曲げは肩にも配分します。歩行の角度、揺れ骨の動き、運転・食事の姿勢は変更しません。

[待機・歩行・振り向き・挙手](out/takes.jpg) と [立ち動作の検査](out/standing_takes.json) ではこの補助を使用しました。9本の動作で、記録された全507フレームの検査対象に交差はありませんでした。

## 再生成

このディレクトリで順に実行します。Python 3、bpy 5.1.2、NumPy、Pillow、OpenCV、Node.js 22以降、Playwright Chromiumを使用します。threeとglTF Validatorはリポジトリ内の既存のものを読みます。

```sh
mkdir -p .work
export TMPDIR="$PWD/.work" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
# 既定のbpyの版が異なる場合だけ、ここで専用の5.1.2を準備
nice -n 10 python3 -m pip --disable-pip-version-check --no-cache-dir install --no-deps --no-compile --target .work/b51 bpy==5.1.2
nice -n 10 python3 build.py
nice -n 10 python3 verify.py
nice -n 10 python3 check_takes.py
nice -n 10 node validate.cjs
nice -n 10 node render.cjs cloth T together
nice -n 10 node render.cjs knit
nice -n 10 node render.cjs poses
nice -n 10 node render.cjs takes
nice -n 10 node render.cjs motion
nice -n 10 node render.cjs fit
nice -n 10 node render.cjs wire
```

同梱の `out/pose_params.json` があれば、描画はモデルの再生成なしでも実行できます。頭部が未出力なら描画コマンドから `together` を外せます。形の試作には `build.py --fast` と `render.cjs quick` が使えます。試作では既存のPNGを再利用し、GLBと描画設定だけを更新します。
