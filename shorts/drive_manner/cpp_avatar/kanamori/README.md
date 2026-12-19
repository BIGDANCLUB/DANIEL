# 金森 3Dアバター

## v2　顔と髪

[VRM 1.0](out/kanamori_v2.vrm)　[GLB](out/kanamori_v2.glb)　[顔の比較](out/v2/compare_overview.jpg)　[表情の比較](out/v2/compare_expressions.jpg)　[動かして比べる](out/v2/preview.html)

金森の太いつり眉、低い金ぶち眼鏡、片方の口角を上げた笑いを残し、[水無瀬 v4](../v4/README.md) と同じ方法で顔と髪を描き直しました。[水無瀬と並べた画像](out/v2/compare_minase.jpg) と [4人の並び](out/v2/compare_cast.jpg) では、足元と縮尺をそろえています。

**確認画面**は `out/v2/preview.html` を保存して、WebGL 2 と gzip 展開に対応したブラウザで開きます。左が v1、右が v2 です。ドラッグで同じ角度に回せます。表情の強さ、姿勢、光、顔のアップと全身を切り替えられます。両方の VRM を入れてあるので、通信は不要です。

### 顔の作り方

- [顔と輪郭](v2/face.h)　顔、まぶた、口の周りに、なめらかな楕円体から取った法線を使いました。ほおに明るい面と影の2段ができ、鼻や唇の小さな凹凸には余分な影が出にくくなります。顔の輪郭は細い茶色で、遠くからもあごの線が読めるように補助線を入れました。
- [目と眉](v2/eyes.h)　上まぶたを目尻に向かって引き、短いまつげ、白目の上の影、琥珀色の瞳に大小の光を描きました。眼鏡の上からにらむ目を細く保ち、表情を混ぜても眉が額に埋もれにくい形にしました。
- [鼻と口](v2/mouth.h)　鼻先は短い線と小さな影で示しました。笑いじわの長さと歯の見え方を左右で変え、口を開けると奥に舌が見えます。あごひげと口ひげも残しています。
- [髪](v2/hair.h)　赤茶色の巻き上げた毛束と刈り上げの形を引き継ぎ、毛束に沿ってつやの帯に切れ目を入れました。外側は濃く、内側は細く縁取りました。

[材質の設定](v2/export.h) は水無瀬 v4 と同じ MToon 1.0 です。肌の影色は線形 RGB で `[0.841, 0.744, 0.782]`、`shadingToonyFactor` は 0.994、`shadingShiftFactor` は 0.733 です。あごの補助線だけに `screenCoordinates` と幅 0.00127 を使います。

### 表情と比較画像

v1 と同じく、操作がすべて 0 の「にやにや」と、名前のある17の操作で基本の18通りです。下の画像はこれに2通りの組み合わせを加えた20通りです。各組で **上が v1、下が v2** です。カメラ、光、背景、表情の値をそろえました。

| 場所 | 角度の一覧 | 正面 | 斜め | 横顔 | 顔のアップ |
| --- | --- | --- | --- | --- | --- |
| 昼の町 | [一覧](out/v2/compare_day_angles.jpg) | [正面](out/v2/compare_day_front.jpg) | [斜め](out/v2/compare_day_angle.jpg) | [横顔](out/v2/compare_day_side.jpg) | [アップ](out/v2/compare_day_close.jpg) |
| 車の中 | [一覧](out/v2/compare_cabin_angles.jpg) | [正面](out/v2/compare_cabin_front.jpg) | [斜め](out/v2/compare_cabin_angle.jpg) | [横顔](out/v2/compare_cabin_side.jpg) | [アップ](out/v2/compare_cabin_close.jpg) |

- [表情の指定](v2/faces.mjs) で、見下し笑いは `happy=1` と `lookDown=0.84`、しょんぼりは `sad=0.81` と `relaxed=0.19` を合わせました。泣き顔は `sad=1` です。涙は強く悲しむと見える絵で、時間とともに流れる動きはありません。
- [下絵との比較](out/v2/compare_reference.jpg) は左から下絵、v1、v2 です。斜めと横の角度は下絵に合わせた目安です。斜め下をにらむと奥の目が眼鏡のふちに重なり、真横では口の開きが小さく見えます。
- 背景は DM-003 の坂の町と金森の車です。[水無瀬 v4 の照明](../v4/light.mjs) を使い、車内は窓からの光を想定しました。[後ろ髪と光の比較](out/v2/compare_hair_light.jpg) では、光を左右から当てるとほおの影が移ります。

### 本編での使い方

各作品で、金森を読み込む名前の `kanamori_v1` を `kanamori_v2` に替えます。[poses.json](out/poses.json) は v1 のまま使います。動きはこれまでと同じく本編側で付けます。モデルにアニメーションクリップは入っていません。

| 作品 | 読み込み箇所 | 顔の影 |
| --- | --- | --- |
| DM-001 | [draft4_r3/film.js](../../draft4_r3/film.js) | three-vrm が MToon を読み、照明に合わせて動きます。 |
| DM-002 | [highway3d/queue.mjs](../../highway3d/queue.mjs) | 通常の GLTFLoader で読み、頂点色に入れた昼の影を使います。 |
| DM-003 | [slope3d/stage.mjs](../../slope3d/stage.mjs) | DM-002 と同じ固定の影です。 |

[本編での比較](out/v2/compare_films.jpg) は各作品から2場面ずつ載せました。[検査記録](out/v2/films.json) のとおり、ブラウザ内で金森のファイルだけを切り替え、DM-001 は6場面、DM-002 は4場面、DM-003 は5場面を各版で 540 × 960 に描画しました。本編のファイルは変更していません。全編の書き出しはしていません。

### v2 の確認結果

- [構造と動き](out/v2/checks.json)　人型の骨52本と、ネックレス・上着の左右のすそにある3本の合計55本です。骨の名前、親子関係、初期姿勢、揺れの設定、表情の名前と対応を v1 と照合しました。体・服・小物・耳・眼鏡の13部品は形、材質、骨への結び付けが一致しました。
- three-vrm で両版を読み、7姿勢と動作中の240コマで55本の骨の位置と向きが一致しました。全17操作の反応は通常の GLTFLoader でも VRM と GLB の両方で確認しました。v2 は25メッシュ、213,196頂点、367,764三角形です。
- VRM のメタ情報は v1 と同じです。作者は「ざまぁドライブ」、利用者は `onlyAuthor`、商用利用は `personalProfit`、再配布は不可、メタ情報の版は `1.0` です。サムネイルは v2 の顔です。
- glTF Validator は [VRM](out/v2/validator_vrm.json) と [GLB](out/v2/validator_glb.json) がそれぞれエラー0件、警告1件でした。警告 `MULTIPLE_EXTENSIONS` は水無瀬 v4 と同じく、肌に `VRMC_materials_mtoon` と `KHR_materials_unlit` を併記したためです。両方の読み方で描画し、[VRM と揺れのスキーマ検査](out/v2/schema_vrm.json) も通りました。

### 1コマの書き出し時間

| 条件 | v1 の中央値 | v2 の中央値 | 増減 |
| --- | ---: | ---: | ---: |
| DM-002 の車内、字幕と合成を含む | 209.15 ms | 213.00 ms | +1.84% |
| 顔、昼の光 | 246.40 ms | 267.40 ms | +8.52% |
| 顔、車内の光 | 238.60 ms | 254.25 ms | +6.56% |

[測定値と平均](out/v2/timing.json) は Chromium のソフトウェア描画（llvmpipe）で、解像度は 1080 × 1920 です。各条件で最初の4コマを除き、各版60コマずつ測りました。同じコマを両方で描き、先に描く版を毎回入れ替えました。姿勢の更新から描画と JPEG 変換までを含み、モデルの読み込み、ファイルの保存、動画の圧縮は含みません。

本編は DM-002 の車内で金森が話す `scheme`（30 fps の240〜299コマ、8.00〜9.97秒）です。顔の2条件は three-vrm を使い、背景を省いて母音と目線を動かしました。カットや端末で時間は変わります。

### v2 を作り直すとき

`shorts/drive_manner/cpp_avatar/kanamori/` で実行します。v1 の [src](src/) から体、服、骨などの生成処理をそのまま使います。v2 の処理は [v2/](v2/)、作業中のデータは `.tmp/v2/`、比較画像と検査結果は [out/v2/](out/v2/) にあります。

| コマンド | 内容 |
| --- | --- |
| `make -f v2/Makefile model` | GLB とサムネイル付き VRM を生成 |
| `make -f v2/Makefile compare` | 昼と車内、下絵、水無瀬 v4 との比較を作成 |
| `make -f v2/Makefile check` | glTF Validator、v1 との照合、表情・姿勢・揺れ・光の確認 |
| `make -f v2/Makefile films` | 3作品を両版で部分的に描画 |
| `make -f v2/Makefile preview` | オフライン確認画面を作り、パソコン幅とスマートフォン幅で検査 |
| `make -f v2/Makefile time` | 1コマの書き出し時間を測定 |
| `make -f v2/Makefile all` | ここまでを順に実行 |
| `make -f v2/Makefile schema` | v1 の `.cache/v2/schemas/` と Python の jsonschema、referencing で VRM と揺れを検査 |
| `make -f v2/Makefile cast` | 店員 v2、警察官 v2 も読み込んで4人を撮影 |

C++17、libpng、make、Node.js、npm、Playwright と Chromium を使います。確認時は Node.js 22、Playwright 1.63.0、Three.js r180、three-vrm 3.4.2、glTF Validator 2.0.0-dev.3.10 です。確認画面の作成には esbuild 0.25.11、比較画像には Noto Sans CJK JP を使います。初回は不足する npm ライブラリを取得します。既存の v1 と姿勢のデータ、比較する人物、町と車、本編の画像やセリフのデータは生成済みのものを使います。

---

## v1　従来のモデル

[VRM 1.0](out/kanamori_v1.vrm)　[GLB](out/kanamori_v1.glb)　[オフライン確認画面](out/kanamori_viewer.html)　[顔のアップ](out/portrait.png)

水無瀬 v2 と同じアニメ調で作った「金森」です。VRMとGLBはどちらも腕を水平に広げたTポーズで、何も操作していないときは歯を見せてにやにやしています。

### すぐに見る

`out/kanamori_viewer.html` を保存してWebGL 2対応のブラウザで開くと、金森を回して見られます。このHTMLには書き出したVRMと表示に必要なデータを入れました。ネット接続やサーバーは不要です。

- 姿勢を選ぶと表情も切り替わります。「顔」「右手」で細部を拡大できます。ドラッグで回転、ホイールで拡大縮小、右ドラッグで移動します。
- 表情や口の形を選び、「強さ」で加減します。「姿勢に合わせる」でその姿勢の表情に戻ります。まばたきは同じボタンをもう一度押すと解除できます。
- 「透過PNGを保存」で、画面内のモデルを透明な背景で保存できます。人物だけを使うときは「座席・ハンドル・窓枠」を外してください。

| 見たいところ | 確認用の画像 |
| --- | --- |
| 全身 | [正面](out/front.png)・[斜め](out/three_quarter.png)・[横](out/side.png)・[後ろ](out/back.png)・[原画と同じく腕を隠した横](out/side_no_arms.png) |
| 顔と髪 | [正面](out/face_front.png)・[斜め](out/face_oblique.png)・[横](out/face_side.png)・[後ろ](out/face_back.png) |
| 原画との比較 | [顔と全身の4方向](out/comparison.jpg)・[笑い、おどろき、しょんぼり](out/expression_comparison.jpg) |
| 表情やポーズ | [表情と目線の一覧](out/expressions.jpg)・[6姿勢の一覧](out/poses.jpg)・[ハンドルや指の拡大](out/pose_details.jpg) |
| 水無瀬との比較 | [水無瀬 v2と同じカメラ、同じ縮尺で撮った全身](out/minase_v2_comparison.png)・[高さの測定値](out/height.json) |

### 作り方と大きさ

水無瀬のC++の曲面生成、骨、ファイル出力の仕組みをこのフォルダにコピーして使いました。金森の全身4方向と髪、体、表情3枚を読み取り、正面の幅と横から見た奥行きを合わせて、頭、胴、手足、服の曲面を作りました。全身図の靴底から髪のてっぺんまでを約180 cmとしています。上は +Y、前は +Z、単位はメートルです。

- 額に巻き込む赤茶色の毛束、刈り上げ、太い眉、あごひげと片側の上がった口元を作りました。薄い琥珀色のレンズと金ぶちは別の部品で、目がレンズの上から見えます。
- 黒いシャツの上に赤い上着を重ね、同じ形のうろこを繰り返しました。光沢やしわは布の面に沿って色を変え、柄にはランダムな斑点を加えていません。ネックレスの輪、左腕の金時計、ベルト、革靴のひもと靴底も立体です。
- 水無瀬 v2 に合わせ、頂点色、5枚の内蔵テクスチャ、輪郭線用の面と `KHR_materials_unlit` を使いました。照明を変えても絵柄が安定します。金属や革の光沢の位置は絵に合わせて固定しています。

| 項目 | 金森 v1 |
| --- | --- |
| 髪と靴を含めた高さ | 約180.1 cm。水無瀬 v2 は約167.9 cmで、差は約12.2 cm |
| 頂点数 | 205,591 |
| 三角形の数 | 354,436。形や模様が214,772、輪郭線が139,664 |
| メッシュ | 25個。描画単位は70個 |
| 人型の骨 | 52本。水無瀬 v2と名前と親子関係が一致。肩、指の各関節、つま先を含む |
| 揺れる部分 | ネックレスと上着の後ろの左右のすそに各1本。骨は合計55本。VRMには揺れの終端を示す3点も収録 |

### 表情

VRMは基本のにやにやに加えて17個の操作があります。左右は本人から見た方向です。頭を少し後ろに倒し、`happy` と `lookDown` を合わせると、見下した笑いになります。

| 使い方 | VRM の名前 |
| --- | --- |
| にやにや | 表情の値をすべて0にする |
| 見下した笑い、おどろき、しょんぼり、怒り、口を閉じる | `happy`、`surprised`、`sad`、`angry`、`relaxed` |
| あ・い・う・え・お | `aa`、`ih`、`ou`、`ee`、`oh` |
| 両目、左目、右目のまばたき | `blink`、`blinkLeft`、`blinkRight` |
| 左、右、上、下の目線 | `lookLeft`、`lookRight`、`lookUp`、`lookDown` |

眉、まぶた、瞳、口の周り、歯と口の中に、形を変えるデータを入れました。目線にはVRMの表情方式を使っています。GLBで両目を閉じるときは `blinkLeft` と `blinkRight` を一緒に動かします。VRMの感情表現は口の形を優先する設定です。セリフを言わせる間は感情の強さを下げると母音が見えやすくなります。

### 動画用の姿勢を使う

[poses.json](out/poses.json) に直立と指定の6姿勢を保存しました。各姿勢に52本の骨の回転と表情があります。静止したポーズのデータです。時間に沿って再生する動画やアニメーションクリップは含めていません。

| キー | 姿勢 |
| --- | --- |
| [stand](out/poses/stand.png) | 腕を下ろした直立 |
| [drive](out/poses/drive.png) | 座席に座って両手でハンドルを握る |
| [window](out/poses/window.png) | 左手でハンドルを握り、右の窓から顔を出す |
| [one](out/poses/one.png) | 右の人さし指を一本立てる |
| [point](out/poses/point.png) | 右手で指さす |
| [recline](out/poses/recline.png) | ふんぞり返って見下す |
| [down](out/poses/down.png) | 肩を落としてうつむく |

`bones` はVRM 1.0の正規化した骨に対するローカル回転で、クォータニオンの並びは x, y, z, w です。three-vrmで読み込んだ `vrm` と、JSONを読み込んだ `data` があれば、次のように姿勢を指定できます。

```js
const pose = data.poses.drive
vrm.humanoid.resetNormalizedPose()
vrm.humanoid.setNormalizedPose(pose.bones)
vrm.expressionManager.resetValues()
for (const [name, value] of Object.entries(pose.expressions)) {
  vrm.expressionManager.setValue(name, value)
}
vrm.update(0)
vrm.scene.updateMatrixWorld(true)
vrm.springBoneManager?.reset()
vrm.update(1 / 60)
```

座席、ハンドル、窓枠は確認用です。VRMとGLBの中には金森だけを入れました。検査時のハンドルの位置、角度、太さは `poses.json` の `steeringWheel` にあります。車内に置くときは、金森を移動した分だけハンドルの基準点も移して合わせます。

### 検査した範囲

- [GLB](out/validator_glb.json) と [VRMのglTF部分](out/validator_vrm.json) を glTF Validator で確認し、エラーと警告はどちらも0件でした。VRM専用の項目については、[VRM 1.0とSpringBoneのスキーマ検査](out/schema_vrm.json) で、骨、表情、揺れの参照先も確認しました。
- [GLBの読み込み](out/test_glb.json) と [VRMの動作テスト](out/test_vrm.json) では、全表情の反応と、頭・腰・胸・脚・まばたき・口を動かす240フレームを調べました。ネックレスと左右のすそはわずかに揺れます。髪は固定です。
- [姿勢ごとの検査](out/pose_checks.json) では、変形後の三角形を使い、手と服、指どうし、指先と手のひら、時計と袖、ネックレスと胸、体と座席・窓枠・ハンドルなどを調べました。記録した検査対象で突き抜けは0件です。袖の付け根と上着、靴とズボンのすそは内側で重ねてあり、別に記録しています。輪郭線や指の付け根など、重ねて作った部分は検査対象外です。
- [確認画面のテスト](out/test_viewer.json) は Chromium をオフラインで実行しました。別のVRMアプリ、別の車の寸法、自由な姿勢の間を補間した動きは未確認です。原画とは、横顔の角度、後ろ髪の分かれ方、靴の先の見え方などに少し差があります。

現在の v1 のメタ情報は [src/vrm.h](src/vrm.h) の `meta` と同じです。作者は「ざまぁドライブ」、利用者は作者本人、商用利用は `personalProfit`、再配布は不可です。

### 再生成

`shorts/drive_manner/cpp_avatar/kanamori/` で実行します。生成物は `out/`、作業中のデータは `.tmp/`、ライブラリと検査用スキーマは `.cache/` に保存します。

| コマンド | 内容 |
| --- | --- |
| `make model` | C++でGLBを作成 |
| `make check` | GLBの作成と形式検査 |
| `make preview` | GLBを読み直して、全身と顔の画像、原画との比較、表情一覧を作成 |
| `make vrm` | 上記に続いてVRMを作り、検査、VRMの表情・姿勢と水無瀬との比較、オフライン確認画面まで生成 |
| `make viewer` | 生成済みのVRM、姿勢と確認画像からオフライン確認画面だけを再作成して検査 |

GLBの生成にはC++17対応のg++、make、libpngを使います。画像の作成と検査にはNode.js、npm、Playwright、Chromium、Python 3、Pillow、jsonschema、referencing、Noto Sans CJKを使います。比較用の原画は `../../art/kanamori3d/`、身長と骨の比較相手は `../out/minase_v2.vrm` です。キャッシュがない初回は、npmのライブラリと公開スキーマを取得します。

| ソース | 担当 |
| --- | --- |
| `src/main.cpp`、`mesh.h`、`paint.h` | 曲面、輪郭、色、模様の生成 |
| `face.h`、`ears.h`、`eyes.h`、`mouth.h`、`morph.h`、`glasses.h`、`hair.h` | 頭、表情、眼鏡、髪 |
| `shirt.h`、`jacket.h`、`sleeves.h`、`hands.h`、`trousers.h`、`shoes.h` | 体と服、手、時計、ネックレス、靴 |
| `rig.h`、`glb.h`、`vrm.h` | 骨、変形の重み、GLBとVRM出力 |
| `render.cjs`、`poses.js`、`fit.js`、`validate_vrm.py`、`compare.py` | 読み込み、ポーズ、交差の検査、比較画像 |
| `viewer.html`、`make_viewer.py`、`test_viewer.cjs` | オフライン確認画面のひな形、組み立て、操作のテスト |
