# DM-002　高速道路の警察官

[v2 の顔を比べる](out/v2/compare_overview.jpg)　／　[水無瀬 v4 と並べる](out/v2/compare_minase.jpg)　／　[4人の顔](out/v2/compare_cast.jpg)　／　[本編での比較](out/v2/compare_films.jpg)　／　[素材と利用条件](LICENSES.md)

40代後半の落ち着いた男性を想定しました。短い髪のこめかみに白髪を混ぜ、目の下と頬に薄い線を入れています。制帽と反射ベストの印は架空のひし形です。実在の記章、県名、組織名は入れていません。

## v2　水無瀬 v4 に合わせた顔と髪

**[police_v2.vrm](out/police_v2.vrm)** は three-vrm と [player.mjs](player.mjs) で再生します。**[police_v2.glb](out/police_v2.glb)** は GLTFLoader と AnimationMixer で演技を再生できます。v1 と本編のファイルはそのままです。

- [写真で比べる](v2/compare.html) では、光2通り、角度4通り、表情3通りを選んで左に v1、右に v2 を表示できます。このページは `../out/v2/` の比較用 JPEG を読み込みます。
- [3D で動かして比べる](out/v2/preview.html) には v1 と v2 の VRM が入っています。ファイルを保存し、WebGL 2 と gzip 展開に対応したブラウザで開くと、通信なしで使えます。左右にドラッグすると同じ角度で回り、再生すると同じ時刻の演技が見られます。顔や全身、昼の町と車内の光を切り替えられます。

### 本編に入れるとき

DM-002 と DM-003 は、どちらも [shots.mjs](shots.mjs) の `officer()` を使います。ここで読み込む `./out/police_v1.vrm` を `./out/police_v2.vrm` に替えるだけです。DM-001 は警察官を読み込まないので変更はありません。確認用の GLB を直接使う場合は、同様にファイル名の `v1` を `v2` に替えます。

### 変えたところ

- **ほおの影と輪郭**　[水無瀬 v4](../v4/README.md) と同じように、[顔とまぶた](v2/face.h) に少し平らな楕円体の法線を使いました。明るい面と影の2段に分け、鼻や唇の凹凸で影が細かく割れにくくしています。顔の外側には茶色の細い輪郭をつけ、遠くであごの線が消えにくいよう内側の面で補います。
- **目と眉**　[まぶたの線](v2/eyes.h) に強弱をつけ、短いまつげと、まぶたに沿って動く白目の影を加えました。茶色い瞳に大小の光と下からの照り返しを描きました。笑うと下まぶたと口角が少し上がり、きびしい顔では眉頭が下がります。
- **鼻と口**　鼻先には短い線と光を置き、目の下とほおに年齢を感じさせる細い線を残しました。[閉じた口](v2/mouth.h) は中央までつながる細い線です。話すと歯、口の奥、舌が見えます。真横では口の開きや表情の差が正面より小さく見えます。
- **髪**　[短髪](v2/hair.h) はこめかみの白髪を残し、毛の流れに沿って、幅が少しずつ変わるつやを入れました。

[書き出し処理](v2/pack.cjs) は水無瀬 v4 の VRM から顔とあごの MToon 設定を読み、警察官の肌の画像に適用します。影色は線形 RGB で `[0.841, 0.744, 0.782]`、`shadingToonyFactor` は 0.994、`shadingShiftFactor` は 0.733 です。three-vrm では光の向きに応じて影が移ります。通常の GLTFLoader では頂点色による薄い固定の影になります。新しい場面で光を当てる場合は [水無瀬の照明例](../v4/light.mjs) を参照してください。

### 比較画像

下の表から開く画像は、上段が v1、下段が v2 です。左から「まじめ」「少し笑う」「きびしい」で、各演技の 0.62 秒を同じカメラ、照明、背景で撮りました。水無瀬 v4 と同じ [坂の町と軽自動車](../v4/location.mjs) を背景に使っています。

| 光 | 正面 | 斜め | 横顔 | 顔のアップ |
| --- | --- | --- | --- | --- |
| 昼の町 | [正面](out/v2/compare_day_front.jpg) | [斜め](out/v2/compare_day_angle.jpg) | [横顔](out/v2/compare_day_side.jpg) | [アップ](out/v2/compare_day_close.jpg) |
| 車内 | [正面](out/v2/compare_cabin_front.jpg) | [斜め](out/v2/compare_cabin_angle.jpg) | [横顔](out/v2/compare_cabin_side.jpg) | [アップ](out/v2/compare_cabin_close.jpg) |

[髪と左右の光](out/v2/compare_hair_light.jpg)　／　[母音とまばたき](out/v2/compare_vowels.jpg)　／　[全身と演技](out/v2/compare_body.jpg)

[水無瀬と警察官](out/v2/compare_minase.jpg) と [4人の比較](out/v2/compare_cast.jpg) は、上段が昼の町、下段が車内です。実寸を保ち、人物に合わせて撮影の高さを変えています。

### 確認結果

- [構造の照合](out/v2/structure.json) で、骨52本の名前と親子関係、初期姿勢、表情22個の名前と割り当て、演技8本が v1 と一致しました。ゆれ用の追加の骨や設定は両版ともありません。GLB のアニメーションは303個のサンプラーの時刻と値が一致しました。
- 耳、制帽、首から下の体、制服、反射ベスト、靴の11部品は、頂点、色、骨への結び付け、材質と画像が v1 と一致しました。v2 は21部品、194,317頂点、348,710三角形です。
- VRM 1.0 のスキーマ検査に合格しました。メタ情報は作者「ざまぁドライブ」、商用利用 `personalProfit`、版 `1.0` を含め v1 と同じです。サムネイルには v2 の顔を使いました。
- [再生の確認](out/v2/checks.json) では three-vrm で VRM を読み、22個の表情を一つずつ作動させました。VRM と GLB でそれぞれ533コマを再生し、タブレットの表示切り替えと、左右の光でほおの明るさが入れ替わることも確認しました。
- glTF Validator は [VRM](out/v2/validator_vrm.json) と [GLB](out/v2/validator_glb.json) の両方でエラー0件、警告1件です。水無瀬 v4 と同じく、顔の材質に `KHR_materials_unlit` と `VRMC_materials_mtoon` を併記したための警告 `MULTIPLE_EXTENSIONS` です。両方の読み込み方で描画しました。
- [本編の比較](out/v2/compare_films.jpg) では、ブラウザ内で警察官の VRM だけを差し替え、各コマを 540 × 960 で描きました。[確認した時刻](out/v2/films.json) は DM-002 が各版4か所、DM-003 が各版5か所です。DM-001 も2か所を描画しました。全編の動画の再出力はしていません。
- 3D 比較ページは、通信を切った Chromium でパソコン幅とスマートフォン幅の表示、ドラッグ、光と表情の切り替え、8本の演技、再生と一時停止を確認しました。

### 1コマの書き出し時間

単位はミリ秒で、それぞれ60コマの中央値です。同じ端末でほかの描画も動いていたため、[初回](out/v2/timing_shared.json) と [2回目](out/v2/timing.json) の両方を残しました。字幕付きの本編では、v1 と v2 の差はどちらの回も4ミリ秒以内でした。端末の負荷で時間が変わります。

| 場面 | 初回 v1 | 初回 v2 | 2回目 v1 | 2回目 v2 |
| --- | ---: | ---: | ---: | ---: |
| 昼の光で話す | 320.45 | 340.50 | 262.15 | 275.15 |
| 車内の光で話す | 333.55 | 364.05 | 205.10 | 207.30 |
| DM-003 の警察官、背景と字幕込み | 285.50 | 283.40 | 254.40 | 250.80 |

Chromium のソフトウェア描画（llvmpipe）で 1080 × 1920、30 fps の連続したコマを使いました。最初の4コマは各版とも集計から外し、v1 と v2 の描画順を1コマごとに入れ替えました。上の2行は背景なしの `Talk`、最後の行は本編の 39.47〜41.43 秒です。姿勢の更新から描画、JPEG 変換（品質 0.975）までを測りました。モデルの読み込み、ディスクへの保存、動画への変換は含みません。

### v2 を作り直すとき

この `police/` フォルダで実行します。C++17、libpng、Python 3、jsonschema、referencing、Node.js、Playwright、Chromium、日本語表示には Noto Sans CJK JP を使います。JS ライブラリは店員のキャッシュ、モデル作成には [水無瀬 v4 の VRM](../out/minase_v4.vrm) を使います。スキーマ検査は `../staff/.cache/schemas/` を参照します。

```sh
make -f v2/Makefile model
make -f v2/Makefile compare
make -f v2/Makefile check
make -f v2/Makefile films
make -f v2/Makefile preview
make -f v2/Makefile time
```

`make -f v2/Makefile all` で上の処理をまとめて実行できます。中間ファイルは `v2/.tmp/` に置きます。比較は v1 の出力と町・車の素材を使います。金森と店員の v2 がそろっていると4人の画像も作ります。本編の確認と時間測定には各作品の出力済みの素材や字幕が必要です。

## v1 のファイル

[全身・表情・動きの一覧](out/overview.jpg)　／　[演技の動画 15.3秒・無音](out/acting.mp4)　／　[草地での会話](../../highway3d/out/views/verge_talk.jpg)

| ファイル | 使い方 |
| --- | --- |
| [police_v1.vrm](out/police_v1.vrm) | VRM 1.0。初期姿勢は T ポーズ。普段はこちらと [player.mjs](player.mjs) で再生 |
| [police_v1.glb](out/police_v1.glb) | glTF 2.0。通常のアニメーション8本を収録。GLTFLoader で読み、`AnimationMixer` でも再生できる |
| [shots.mjs](shots.mjs) | VRM の読み込み、姿勢の呼び出し、確認用カメラ |
| [player.mjs](player.mjs) | `extras.policePerformance` の再生、表情の上書き、タブレットの生成 |
| [src/](src/) | C++17 の造形と書き出し。演技は [acting.h](src/acting.h)、表情と骨の記録は [tracks.inc](src/tracks.inc) |
| [外形と動きの検査](out/checks.json)・[ファイルの検査](out/validation.json) | 骨の親子関係、靴底、手の位置、三角形の内訳、glTF Validator の結果 |

どちらも **362,722 三角形** です。うち 119,108 は輪郭線用です。21部品、204,069頂点で、靴底から帽子の上まで約175.5 cm です。タブレットを出した時は別に606三角形を加えます。単位は m、上は +Y、顔の正面は +Z です。

水無瀬、金森、店員の VRM と **Humanoid の骨52本の名前と親子関係** が一致します。店員のエプロンのひも用の補助骨は外してあります。陰影は色と輪郭の形で付け、材質は `KHR_materials_unlit` を使用しています。高速道路の照明と組み合わせる時は人物の材質を `toneMapped = false` にすると色が安定します。

## three.js で演技を出す

`shorts/drive_manner/` を起点にしたブラウザ用の例です。`scene` は呼び出し側の `THREE.Scene` です。ライブラリの設定は [高速道路の案内](../../highway3d/README.md) と共通です。

```js
import * as THREE from 'three'
import { officer } from './cpp_avatar/police/shots.mjs'

const photo = await new THREE.TextureLoader().loadAsync('./highway3d/out/views/record.jpg')
photo.colorSpace = THREE.SRGBColorSpace
const actor = await officer(photo)
scene.add(actor.root)
actor.root.position.set(8.06, 0.007, 7.77)
actor.root.rotation.y = -2.53
actor.player.seek('Tablet', 1.4)
```

写真を使わない場面は `await officer()` で読み込めます。既に `VRMLoaderPlugin` で取得した glTF には `policePlayer(gltf, photo)` を使います。`seek(名前, 秒, 表情)` は絶対時刻です。毎コマ呼ぶと30 fpsのサンプル間を補間し、範囲を超えた時は両端で止まります。`release()` で表情と姿勢を戻します。

| 呼び出す名前 | 長さ | 見どころ |
| --- | ---: | --- |
| `Stand` | 1.5秒 | [まじめ](out/serious.jpg) |
| `Smile` | 1.5秒 | [少し笑う](out/smile.jpg) |
| `Stern` | 1.5秒 | [きびしい](out/stern.jpg) |
| `Walk` | 2.8秒 | [4歩で約1.04 m前進](out/step.jpg)。腰が +Z に動くため、連続再生時は前進分を親に引き継ぐ |
| `Window` | 2.9秒 | [窓の高さまでかがんで話す](out/lean.jpg)。1.04秒の[車内からの見え方](../../highway3d/out/views/window_lean.jpg) |
| `Tablet` | 2.6秒 | [両手で画面を見せる](out/tablet.jpg)。[手元の寄り](out/hands.jpg)と[車内からの見え方](../../highway3d/out/views/window_tablet.jpg) |
| `Signal` | 2.3秒 | [手のひらで合図](out/signal.jpg) |
| `Talk` | 2.4秒 | [立って話す](out/talk.jpg)。台本 v2 の草地での会話用 |

`Window` と `Tablet` は単体でも使えるように残しました。台本 v2 向けの全体配置では `Talk` を使います。口の動きは仮の母音です。例えば `actor.player.seek('Talk', t, { aa: 0.36, ih: 0, ou: 0, ee: 0, oh: 0, firm: 0.7 })` で音声に合わせて調整できます。

タブレットは `TabletMount` という補助ノードに取り付けます。VRM 用プレイヤーは `Tablet` の時だけ自動で表示します。GLB で使う時は `gltf.scene.getObjectByName('TabletMount').add(tabletProp(photo))` で追加し、表示を切り替えてください。一般の VRM ビューアでは独自の演技一覧が出ない場合があります。

## v1 を作り直す時

このフォルダから実行します。C++17、libpng、Python 3、NumPy、jsonschema、referencing、Node.js、Playwright と Chromium を使用します。動画には FFmpeg も使います。

- `make model` で GLB を生成し、確認用の顔を描画して VRM に入れます。
- `make preview` で正面・上・横・後ろ・顔と演技の画像15枚を `out/` に作ります。ドラレコ画像を先に作るとタブレットにも表示されます。
- `make verify` で VRM 1.0 スキーマ、52本の骨、表情と両形式のファイルを調べます。8本の演技を始点と終点も含め533コマ調べ、接地側の靴底の高さのずれは最大0.212 mm でした。タブレットは両手の頂点と外接箱の距離を79コマで確認しています。
- `make motion` で確認動画を作ります。`make -C ../../highway3d album` で全体の画像一覧を更新します。

店員の [src/](../staff/src/) から骨格、スキニング、ポーズ、手などを共用しています。JS ライブラリは `../staff/.cache/node_modules`、スキーマは `../staff/.cache/schemas` を参照します。キャッシュがない環境では `make -C ../staff deps` と `make -C ../staff out/height.json` で準備できます。比較対象はプロジェクト内の水無瀬 V3、金森 V1、店員 V1 です。使用するファイルと VRM の利用設定は [LICENSES.md](LICENSES.md) に記載しました。
