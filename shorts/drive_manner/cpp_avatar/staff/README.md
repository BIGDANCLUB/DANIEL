# 喫茶 葉あかり の店員

「傷を嫌って２台分とめる男」に登場する、28歳の男性店員です。短い黒髪で、口角を少し上げています。白いシャツと深緑のエプロンを着て、黒のスラックスに茶色の革靴を合わせました。胸の刺繍は小さな葉が１枚です。

**[店員 v2 の説明](#店員-v2)**　・　[VRM](out/staff_v2.vrm)　・　[GLB](out/staff_v2.glb)　・　[顔の比較](out/v2/compare_overview.jpg)　・　[動かして比べる](out/v2/preview.html)

## 店員 v1

**[縦長の動画を見る](out/service.mp4)**　・　**[ブラウザで動かす](out/preview.html)**　・　[VRMを開く](out/staff_v1.vrm)　・　[GLBを開く](out/staff_v1.glb)

`out/preview.html` は、モデルと表示に必要なコードを含む１つのファイルです。パソコンに保存し、WebGL 2 が使える Chrome などで開けます。ネット接続は不要です。動作を選ぶと見どころで止まります。ドラッグで角度を変え、再生位置や表情を選べます。背景を「透明」にして PNG を保存すると、縦長の素材を切り出せます。

動画は 1080 × 1920、毎秒30コマ、11.5秒、音声なしです。接客の動作を続けて見られます。単体の動作では台本に合わせて口の開き方と時刻を手でつけました。

## 画像で確かめる

| 画像 | 見どころ |
| --- | --- |
| [ショートの画角](out/scenes.jpg) | 窓の案内、お辞儀、首振り、皿を運んで置く場面 |
| [４方向](out/views.jpg) | 立ち姿と顔を正面、斜め前、横、後ろから撮影 |
| [全身の原画と３Ｄ](out/comparison.jpg) | Tポーズの原画と、同じ角度から撮ったVRM |
| [顔の原画と３Ｄ](out/face_comparison.jpg) | 前髪、眉、目尻、口元と襟を比較 |
| [表情と口の形](out/expressions.jpg) | 基本の笑顔、こまり笑い、目線、まばたきと母音 |
| [接客の動き](out/motion.jpg) | 左から右に時刻を追い、首と手の動きを確認 |
| [配膳](out/service.jpg) | ２歩進み、皿を置き、両手を離す。真横からの姿と手元の寄り |
| [水無瀬、店員、金森](out/lineup.jpg) | ３人のVRMを同じ床、同じ縮尺、同じカメラで撮影 |
| [本編の２カット](out/draft2.jpg) | 元の背景・字幕・カメラで、店員の読み込みだけを替えた６枚 |

個別の画像もあります。[正面](out/front.png)　[斜め前](out/oblique.png)　[横](out/side.png)　[後ろ](out/back.png)　[顔](out/portrait.png)　[葉の刺繍](out/leaf.png)　[背中の結び目](out/bow_detail.png)　[革靴](out/shoes.png)　[皿と指](out/plate_close.png)

## モデルと動作

- 水無瀬 V3、金森 V1 と同じ方式で、C++17 で曲面、髪束、服、顔のパーツ、指、輪郭線、色、骨の重みと動作を作り、バイナリを書き出します。原画は形や色の参考です。顔や服はどの角度からでも見られます。
- [身長の実測](out/height.json) は靴底から髪の先までです。水無瀬 167.9 cm、店員 171.9 cm、金森 180.1 cm でした。３人の VRM Humanoid の骨は52本で、名前と親子関係はすべて同じです。店員のスキンはエプロンの結びひも用に２本加えて54本です。
- VRM 1.0 の初期姿勢は T ポーズです。通常の VRM アプリから表情や人型の骨を使えます。付属の演技データは水無瀬と同様に独自形式です。`extras.staffPerformance` を [player.mjs](player.mjs) で読みます。一般的な VRM アプリには７つの動作が一覧に出ない場合があります。
- GLB は腕を下ろして立った姿から始まります。７つの動作が glTF 標準のアニメーションに入っています。両形式とも単位はメートル、上は +Y、正面は +Z です。色と影を描き込んだ `KHR_materials_unlit` のモデルです。24パーツ、239,024頂点、418,168三角形で、うち155,952三角形が輪郭線です。
- 皿、プリン、テーブルは [cafe.mjs](cafe.mjs) に分けています。モデル内の `ServingPlate` は皿の底の位置を示す空のノードです。運ぶときは両手について動き、テーブルに置いたら止まります。皿の大きさを変えると指との位置関係が変わります。

| 動作名 | 秒数 | [台本](../../scripts_v2.md)の場面 |
| --- | ---: | --- |
| Stand | 1.6 | 微笑んで立つ静止ポーズ |
| Window | 2.5 | 10「あの、白線の上の黒いお車…」と窓を示す |
| Bow | 2.4 | 12「先に停め直しをお願いします」とお辞儀 |
| No | 2.1 | 14「お取り置きは、できません」と笑顔で首を横に振る |
| Carry | 2.0 | 17の前に、両手で皿を運ぶ |
| Place | 2.5 | 17「お待たせしました〜」とテーブルに置く |
| Vowels | 2.5 | あ・い・う・え・おを0.5秒ずつ |

基本の笑顔は表情の値をすべて0にした状態です。VRMには標準17種と追加５種の表情があります。[読み込み時の全名称](out/loaded_vrm.json)も確認できます。

| 表現 | 指定する名前 |
| --- | --- |
| お辞儀、こまり笑い、きっぱり、目を閉じて笑う、唇を合わせる | bow、troubled、firm、smilingEyes、press |
| まばたき、左目、右目 | blink、blinkLeft、blinkRight |
| あ、い、う、え、お | aa、ih、ou、ee、oh |
| 本人の左、右、上、下を見る | lookLeft、lookRight、lookUp、lookDown |

GLB で両目を閉じるときは `blinkLeft` と `blinkRight` の両方を使います。

### Three.js での再生

`three` と `@pixiv/three-vrm` を読み込める環境で、店員とテーブルを同じ座標系に置きます。この例では、皿がテーブルに着いた直後の姿を表示します。

```js
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { staffPlayer } from './player.mjs'
import { makeDish, makeTable } from './cafe.mjs'

const gltf = await new GLTFLoader().register(p => new VRMLoaderPlugin(p))
  .loadAsync('./out/staff_v1.vrm')
const player = staffPlayer(gltf)
const dish = makeDish()
const table = makeTable()
const mount = gltf.scene.getObjectByName('ServingPlate')
mount.add(dish)
scene.add(gltf.scene, table)

function pose(name, seconds) {
  dish.visible = name === 'Carry' || name === 'Place'
  table.visible = name === 'Place'
  player.seek(name, seconds)
  if (table.visible) table.updateShadow(mount.position.y)
}
pose('Place', 1.65)
```

再生中は毎コマ `pose` を呼びます。時刻は各動作の先頭からの秒数です。`seek` の中で VRM を更新します。外から重ねて `vrm.update()` を呼ぶ必要はありません。通常の姿勢制御に戻すときは皿とテーブルを非表示にして `player.release()` を呼びます。GLB の場合は Three.js の `AnimationMixer` で動作を選び、同じ名前のノードに皿を付けられます。

### 既存のショートでの確認

[draft2_staff.mjs](draft2_staff.mjs) は既存の `barista()` と `act(t,s,id,w,blink)` に合わせた差し替え用モジュールです。既存のカット番号15と21は台本の10と14に対応します。カット15では、開いた手と顔が一緒に映るように立ち位置と体の向きを調整しています。口とまばたきには既存の時刻データを使います。

`make draft2` は [test_draft.cjs](test_draft.cjs) のブラウザ内だけで、`/draft2/staff.js` の読み込み先をこのモジュールに替えます。手元の本編のファイル、描画済みのコマ、動画には変更を加えません。元の本編で店員が映らないお辞儀と配膳は、単体の確認動画と確認画面で見られます。

## 原画と作り直し

水無瀬の [scenes.jpg](../out/v3/scenes.jpg) を絵柄の参考に、内蔵の画像生成を使いました。５枚はそれぞれ新しい `codex exec` プロセスで１枚ずつ作りました。正面を先に作り、残り４枚は正面も参照しています。実際の指示文は同じ名前のテキストに保存しました。

| 原画 | 画像生成に渡した指示 |
| --- | --- |
| [正面](ref/front.png) | [front.txt](ref/front.txt) |
| [斜め前](ref/oblique.png) | [oblique.txt](ref/oblique.txt) |
| [横](ref/side.png) | [side.txt](ref/side.txt) |
| [後ろ](ref/back.png) | [back.txt](ref/back.txt) |
| [顔](ref/face.png) | [face.txt](ref/face.txt) |

この環境の CLI では、画像パスと指示文の区切りに `--` を入れました。以下はリポジトリの先頭から正面１枚を作るときの形です。モデルのビルドでは原画を作り直しません。

```bash
codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox \
  -i shorts/drive_manner/cpp_avatar/out/v3/scenes.jpg -- \
  "$(cat shorts/drive_manner/cpp_avatar/staff/ref/front.txt)"
```

モデル本体は [src/main.cpp](src/main.cpp) から生成します。[骨](src/rig.h)、[姿勢](src/pose.h)、[表情](src/morph.h)、[接客の動き](src/acting.h)、[出力するトラック](src/tracks.inc)、[VRM設定](src/vrm.h) を分けています。Blender は使いません。

| staff ディレクトリで実行 | 内容 |
| --- | --- |
| `make model` | C++17 と libpng で GLB を生成 |
| `make out/staff_v1.vrm` | サムネイルを撮影し、VRM を生成 |
| `make preview` | ２形式と既存の２人を読み直し、確認画像を出力 |
| `make verify` | 形式、身長、骨、表情、全動作と接触を検査 |
| `make viewer` | オフライン画面を作り、表示と保存を検査 |
| `make movie` | ５動作の縦動画を出力 |
| `make draft2` | 既存の本編で６枚撮影 |
| `make package` | 手元にある完成ファイルから ZIP を作成 |

生成と検査には g++、libpng、GNU Make、Node.js、npm、Playwright と Chromium、Python 3、Pillow、jsonschema、referencing、Noto Sans CJK JP、FFmpeg を使いました。JavaScript の表示用ライブラリは Makefile が `.cache` に準備します。初回にローカルにない検査用スキーマは VRM と glTF の公式リポジトリから取得します。３人の比較と検査には元のプロジェクトの水無瀬・金森のモデルとポーズ、本編での確認には既存の背景や字幕なども必要です。

## 検査の範囲と公開設定

- [検査のまとめ](out/checks.json) と [VRM拡張の検査](out/schema_vrm.json) に結果を保存しました。glTF Validator で両形式を確認し、VRM と揺れ物の拡張は別にスキーマ検査しました。
- [VRM](out/check_vrm.json) と [GLB](out/check_glb.json) をそれぞれ読み直し、７つの動作の始点と終点を含む475コマずつを検査しました。手と皿、手とテーブル、両手、エプロンと脚など、[検査対象](contact.mjs) は動作により12〜22組です。輪郭用の面は除きます。外部の動作やすべての衣服の重なりは対象外です。
- [確認画面](out/test_viewer.json) は Chromium をオフラインにして、幅1360と390ピクセルでの表示、再生、コマ戻し、透過PNGの保存を試しました。
- 現在の v1 の [VRM 設定](src/vrm.h) は作者「ざまぁドライブ」、利用者は本人のみ、商用利用は `personalProfit`、再配布不可です。v2 も同じです。

## 店員 v2

水無瀬 [v4](../v4/README.md) と同じ方法で、店員の顔と髪を作り直しました。穏やかな目元と、ほんの少し上がった口角が基本の笑顔です。こまり笑いでは眉尻を下げて片方の口角を上げ、おわびのときは視線を下げて口を結びます。v1 のモデル、生成コード、本編のファイルは残しています。

### 表情を見比べる

[笑顔の一覧](out/v2/compare_overview.jpg)　・　[水無瀬 v4 と店員 v2](out/v2/compare_minase_v4.jpg)　・　[金森、水無瀬、店員、警察官の４人](out/v2/compare_lineup.jpg)

表情の比較は上が v1、下が v2 です。左から基本の笑顔、目を閉じた笑顔、こまり笑い、申し訳なさそうな顔、お辞儀のときの顔です。カメラ、光、背景、姿勢と表情の値をそろえました。昼の町と車内には、水無瀬 v4 と同じ [背景](../v4/location.mjs) と [照明](../v4/light.mjs) を使いました。

| 光 | 正面 | 斜め | 横顔 | 顔のアップ |
| --- | --- | --- | --- | --- |
| 昼の町 | [正面](out/v2/compare_day_front.jpg) | [斜め](out/v2/compare_day_angle.jpg) | [横顔](out/v2/compare_day_side.jpg) | [アップ](out/v2/compare_day_close.jpg) |
| 車内 | [正面](out/v2/compare_cabin_front.jpg) | [斜め](out/v2/compare_cabin_angle.jpg) | [横顔](out/v2/compare_cabin_side.jpg) | [アップ](out/v2/compare_cabin_close.jpg) |

[ブラウザで動かして比べる](out/v2/preview.html)には両方の VRM が入っています。保存して WebGL 2 と gzip 展開に対応する Chrome などで開くと、通信なしで使えます。左が v1、右が v2 です。左右にドラッグして回転し、光と表情を選べます。動きを選び、再生位置を動かすと、同じコマで２人が止まります。配膳は「全身」で見ると手と皿まで見えます。

### 顔と髪で変えたところ

| 部分 | 作り方 |
| --- | --- |
| [ほおの影と輪郭](v2/face.h) | 顔とまぶたに共通のなめらかな楕円体の法線を当て、鼻や唇の周りの細かい影を抑えました。ほおは明るい面と影の２段です。顔の外側には茶色い線を引き、遠くでもあごの線が残るよう MToon で補いました。 |
| [目と眉](v2/eyes.h) | 上まぶたの線に強弱をつけ、短いまつげと、まぶたと一緒に動く白目の影を加えました。茶色の瞳には大小の光を入れています。こまり笑いとおわびで、眉と目尻の傾きが変わります。 |
| [鼻と口](v2/mouth.h) | 鼻筋の先に短い線を置き、横顔は鼻先とあごを少し丸めました。閉じた口には細い線を使い、話すと歯と舌、口の奥の色が見えます。 |
| [髪](v2/hair.h) | 黒髪の分け目と長さは保ち、毛束に沿ってつやの幅を変えました。前髪の先を少し上げ、こめかみと襟足に細い束を加えています。 |

基本の笑顔はすべての表情が 0 の状態です。目を閉じた笑顔は `smilingEyes=1` と `happy=0.8`、こまり笑いは `troubled=1`、おわびは `sad=0.86` と `lookDown=0.46` の組み合わせです。最後の列は顔だけを比べるために、まっすぐ立ったまま `bow=1` にしました。上体を倒す動きは従来の `Bow` です。

[下絵との比較](out/v2/compare_reference.jpg)では頭頂とあごを目安に大きさを合わせました。斜めでは前髪で奥の目が少し隠れ、真横では下絵より口の線が短く見えます。[あいうえお](out/v2/compare_vowels.jpg)、[後ろ髪と左右からの光](out/v2/compare_hair_light.jpg)、[全身の４方向](out/v2/compare_body.jpg)も確認できます。

### 本編で使うとき

- DM-001 は [draft4_r3/film.js](../../draft4_r3/film.js) の `vrm('staff/out/staff_v1')` を `vrm('staff/out/staff_v2')` に替えます。[本編の比較](out/v2/compare_films.jpg)ではブラウザ内で店員の読み込み先だけを替え、窓の案内、首振り、お辞儀、配膳を計６コマずつ描きました。
- DM-002 と DM-003 は現在、店員を読み込みません。元の組み立てのままそれぞれ２コマ、３コマを描きました。[検査記録](out/v2/films.json)は 540 × 960 です。３作品とも全編の動画は書き出していません。
- [VRM](out/staff_v2.vrm) は `VRMLoaderPlugin` と [player.mjs](player.mjs) を使います。上の Three.js の例でもファイル名だけを替えられます。新しい場面では水無瀬 v4 の `illuminate(sun, hemi, 'day')` または `'cabin'` を使うと、比較画像と同じ光で確認できます。
- [材質の設定](v2/finish.cjs)は水無瀬 v4 と同じ MToon 1.0 の `shadingToonyFactor=0.994`、`shadingShiftFactor=0.733`、あごの補助線の幅は `0.00127` です。配膳でテーブルの照明が顔に強く当たるため、VRM の顔とまぶたは肌色の一部を発光色に分け、明るくなりすぎるのを抑えました。光の向きを逆にすると、影の付くほおも入れ替わります。
- 通常の `GLTFLoader` だけで表示する場合は [GLB](out/staff_v2.glb) を使ってください。薄い影を固定で入れています。プラグインなしで VRM を開くと肌色や影の出方が変わります。

### 検査結果

- [構造と再生](out/v2/checks.json)を v1 と照合しました。骨54本（人体52本とエプロンのひも２本）、表情22種の名前と対応、初期姿勢、ひもの揺れ２系統が一致しています。耳、首、体、服、靴の12パーツは頂点、色、材質、骨への重みも同じです。
- three-vrm 3.4.2 で VRM を読み、全表情を一つずつ動かしました。VRM の `extras.staffPerformance` と GLB のアニメーションデータ309組を v1 と照合し、７つの動きを各形式475コマずつ再生しました。VRM は全コマで v1 と v2 の骨と皿の位置、向きが一致しました。
- VRM のメタ情報は v1 と同一です。作者「ざまぁドライブ」、商用利用 `personalProfit`、メタ情報内の版も `1.0` のままです。サムネイルは v2 の顔です。
- glTF Validator は [VRM](out/v2/validator_vrm.json) がエラー０・警告０、[GLB](out/v2/validator_glb.json) がエラー０・警告１でした。GLB の `MULTIPLE_EXTENSIONS` は顔の材質に `KHR_materials_unlit` と `VRMC_materials_mtoon` を併記したためです。[VRM と揺れの拡張](out/v2/schema_vrm.json)もスキーマ検査に通りました。MToon は three-vrm の描画結果で確認しました。

### １コマの書き出し時間

| 条件 | 各版のコマ数 | v1 の中央値 | v2 の中央値 | 増減 |
| --- | ---: | ---: | ---: | ---: |
| DM-001 の窓の案内、背景と字幕込み | 36 | 211.30 ms | 230.35 ms | +9.02% |
| 顔のみ、昼の光 | 60 | 225.20 ms | 247.45 ms | +9.88% |
| 顔のみ、車内の光 | 60 | 227.05 ms | 254.60 ms | +12.13% |

[全コマの時間と平均値](out/v2/timing.json)も保存しました。1080 × 1920、Chromium のソフトウェア描画（llvmpipe）で、各版の最初の４コマを除き、同じコマを描く順番を交互に入れ替えて測りました。姿勢の更新、WebGL 描画、JPEG への変換を含みます。モデルの読み込み、ファイルの保存と動画圧縮は含みません。

本編は毎秒30コマの714〜749コマ目（約23.80〜24.97秒、JPEG 品質0.97）です。顔だけの２条件では背景なしで `Vowels` を再生しました（JPEG 品質0.975）。所要時間は場面や端末、ほかの処理の負荷で変わります。

### v2 を作り直すとき

`shorts/drive_manner/cpp_avatar/staff/` で実行します。[v2 の生成コード](v2/main.cpp)から v1 の体、服、骨、動作、書き出し処理を使います。必要なライブラリは v1 と共通です。確認環境は Node.js 22、Playwright 1.63.0、Three.js r180、three-vrm 3.4.2 です。

| コマンド | 内容 |
| --- | --- |
| `make -f v2/Makefile model` | `out/staff_v2.glb` と `out/staff_v2.vrm` を作成 |
| `make -f v2/Makefile preview` | 通信不要の比較画面を作り、幅1380と392ピクセルで検査 |
| `make -f v2/Makefile compare` | 昼と車内の顔、下絵、全身、母音、髪と影、水無瀬との比較 |
| `make -f v2/Makefile check` | glTF Validator、v1 との照合、表情と全動作の再生 |
| `make -f v2/Makefile films` | 本編の確認と DM-001 の比較 |
| `make -f v2/Makefile time` | １コマの時間を測定 |
| `make -f v2/Makefile lineup` | 金森 v2・水無瀬 v4・店員 v2・警察官 v2 を並べて撮影 |
| `make -f v2/Makefile schema` | v1 の `.cache/schemas` と Python の jsonschema、referencing で VRM と揺れの拡張を検査 |

`make -f v2/Makefile all` は `model` から `time` までを順に実行します。`lineup` と `schema` は別に実行します。比較と検査には v1 の出力、下絵、水無瀬 v4、DM-003 の町と車、本編の字幕などの素材を使います。生成物は `out/` と `out/v2/`、中間ファイルは `v2/.tmp/` に置きます。
