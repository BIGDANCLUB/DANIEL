# 水無瀬 v5

最初に[比較のまとめ](../out/v5/compare_overview.jpg)を見ると、動画の m3・m6、新旧の顔、8 つの表情、立ち姿と運転席を一度に比べられます。

- モデルは [minase_v5.vrm](../out/minase_v5.vrm) と [minase_v5.glb](../out/minase_v5.glb) です。
- [全身を一周](../out/v5/turntable.mp4)と[顔を一周](../out/v5/turntable_face.mp4)は、どちらも 1080 × 1920、30 fps、180 コマの 6 秒です。カメラを毎コマ 2 度ずつ動かしました。音はありません。
- [v4 と v5 を動かして比べる](../out/v5/preview.html)には 2 体の VRM が入っています。保存して WebGL 2 と gzip の展開に対応するブラウザで開くと、通信なしで使えます。左右にドラッグして回し、顔・全身と光を切り替えられます。新しい表情を選んだとき、左の v4 はふつうの顔です。

## 今の作り方で使う

VRM 1.0 は `GLTFLoader` に `VRMLoaderPlugin` を登録して読み込みます。11 本の動きは v4 と同じ `extras.minasePerformance` にあります。[v3/player.mjs](../v3/player.mjs) をそのまま使えます。次は `cpp_avatar/` を基準にした例です。Three.js のシーン `scene` に昼の光を置きます。

```js
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { minasePlayer } from './v3/player.mjs'
import { illuminate } from './v5/light.mjs'

const sun = new T.DirectionalLight()
const sky = new T.HemisphereLight()
illuminate(sun, sky, 'day')
scene.add(sun, sun.target, sky)
const loader = new GLTFLoader().register(p => new VRMLoaderPlugin(p))
const asset = await loader.loadAsync('./out/minase_v5.vrm')
scene.add(asset.scene)
const actor = minasePlayer(asset)
actor.seek('Drive', 36 / actor.fps)
```

`seek` が骨と表情とゆれを反映します。同じコマで続けて `vrm.update()` を呼ぶと、再生した姿勢を上書きすることがあります。表情を足す場合は `seek` の後に `asset.userData.vrm.expressionManager` の `setValue` と `update` を使います。次の `seek` で動きに記録された値に戻ります。GLB は通常の glTF アニメーション 11 本を持ち、`AnimationMixer` で再生できます。

11 本は `Drive`、`Notice`、`Waiting`、`StepBack`、`CallStaff`、`Itadakimasu`、`Turn`、`RaiseHand`、`Walk`、`WalkToCafe`、`Vowels` です。

DM-003 は [dm003/film/film.mjs](../../dm003/film/film.mjs)、DM-006 は [aori3d/cast.mjs](../../aori3d/cast.mjs) にある水無瀬の読み込み先を `out/minase_v4.vrm` から `out/minase_v5.vrm` に変えると使えます。元の読み込み先は変更していません。

### 表情

[8 種の見本と v5](../out/v5/compare_expressions.jpg) は同じカメラと光で、下の名前を一つずつ強さ 1 にしました。何も指定しないと、口を閉じたおだやかな顔になります。

| 表情 | 名前 | v4 との関係 |
| --- | --- | --- |
| 微笑み | `smile` | 追加 |
| 歯を見せた笑顔 | `grin` | 追加 |
| 目を閉じた笑顔 | `closedSmile` | 追加 |
| 口を開けた笑顔 | `openSmile` | 追加 |
| おどろき | `surprised` | 既存 |
| 困り顔 | `worried` | 追加 |
| 怒り顔 | `angry` | 既存 |
| 悲鳴 | `scream` | 追加 |

v4 の 24 種をすべて残し、6 種を `custom` に追加しました。合わせて 30 種です。

| 用途 | 既存の名前 |
| --- | --- |
| あいうえお | `aa` `ih` `ou` `ee` `oh` |
| まばたき | `blink` `blinkLeft` `blinkRight` |
| 目線 | `lookUp` `lookDown` `lookLeft` `lookRight` |
| 顔の表情 | `happy` `angry` `sad` `surprised` `relaxed` |
| 演技と姿勢 | `notice` `delight` `smilingEyes` `press` `seatDrape` `wheelGrip` `spoonHold` |

[目元を 15〜90 度で比較](../out/v5/compare_eyes.jpg) ・ [あいうえお](../out/v5/compare_vowels.jpg) ・ [横顔の口、目線、まばたき](../out/v5/compare_articulation.jpg) ・ [口が開く途中](../out/v5/compare_blends.jpg) ・ [表情を重ねたとき](../out/v5/compare_stress.jpg)

## 形と色を合わせた所

- [顔](face.h)と[目](eyes.h)は、斜めから見ても奥の瞳が早く隠れないように目の周りの丸みを変えました。瞳の上は濃い灰紫、下には淡い反射と小さな光を描いています。上のまつげは目尻を長く、下は 1 本ずつまぶたに沿って先細りにしました。鼻先の小さな光と短い影、ほおの赤みを顔とまぶたで共有します。
- [口](mouth.h)は口角まで面を回し、横からも開きと舌が見えるようにしました。笑顔になる途中で唇が肌に隠れないように面の丸みを調整しました。歯の見える面は「い」と歯を見せる笑顔の強さに合わせて広がります。
- [前髪](fringe.h)は中央の少し横に分け目を作り、長さの違う細い束を目の上でばらけさせました。[後ろ髪](hair.h)は m5 に合わせ、耳の後ろから腰へまっすぐに下ろしました。耳の下で髪の幅が急に狭くならないように、左右 4 束ずつ重ねました。三つ編みも結び目もありません。つやの帯は青紫、光を受ける毛先は茶色です。
- [服と肌](finish.h)は紺のふちの赤いリブニット、黒いベルトと金のバックル、紺のロングフレアスカート、茶色のショートブーツです。襟と身ごろで同じ編み目を使い、肩に細い光を置きました。青いイヤリングは金の留め具を耳たぶに合わせました。
- [書き出し](export.h)では顔と髪に MToon を使います。平行光と半球光の例は [light.mjs](light.mjs) にあります。普通の `GLTFLoader` からも見えるよう、光を焼き込んだ色を併記しました。この読み方では影や髪のふちの反射は固定です。

### 比べ方

| 確認した所 | 画像 |
| --- | --- |
| 動画の静止画と v5 | [m3・m6・m1・m4・m5・m2](../out/v5/compare_video.jpg) |
| 全身の回転見本と 50% の重ね合わせ | [0〜165 度](../out/v5/compare_spin_body1.jpg) ・ [180〜345 度](../out/v5/compare_spin_body2.jpg) |
| 顔の回転見本と 50% の重ね合わせ | [基本の 8 方向](../out/v5/compare_spin_face.jpg) ・ [15 度から 45 度おき](../out/v5/compare_spin_face15.jpg) ・ [30 度から 45 度おき](../out/v5/compare_spin_face30.jpg) |
| v4 と v5、昼の町 | [一覧](../out/v5/compare_day_angles.jpg) ・ [正面](../out/v5/compare_day_front.jpg) ・ [斜め](../out/v5/compare_day_angle.jpg) ・ [横](../out/v5/compare_day_side.jpg) ・ [顔の寄り](../out/v5/compare_day_close.jpg) |
| v4 と v5、車内 | [一覧](../out/v5/compare_cabin_angles.jpg) ・ [正面](../out/v5/compare_cabin_front.jpg) ・ [斜め](../out/v5/compare_cabin_angle.jpg) ・ [横](../out/v5/compare_cabin_side.jpg) ・ [顔の寄り](../out/v5/compare_cabin_close.jpg) |
| ほかの人物と同じ縮尺の全身 | [金森 v2・水無瀬 v5・キララ v1・警察官 v2](../out/v5/compare_cast.jpg) |
| v3 のプレーヤーで再生 | [立ち姿と 11 の動き](../out/v5/compare_movements.jpg) |

回転見本は [spin_v5](../../art/minase3d/spin_v5/) の角度に合わせ、全身も顔も 15 度刻みで 24 方向を確認しました。顔は見本の構図に合わせて横位置を調整しています。動画との比較は [frames](../../art/minase_ref/frames/) の静止画から顔の向き、傾き、光を目で見て合わせています。右側の背景には同じ静止画をぼかして使いました。昼の町と車内の新旧比較では、坂の町と軽自動車を描いた同じ背景を両モデルに使います。

### 本編の運転席

[16 枚を並べた画像](../out/v5/compare_films.jpg) ・ [元の大きさの静止画](../out/v5/films/) ・ [コマ番号と検査結果](../out/v5/films.json)

| 場面 | DM-003 | DM-006 |
| --- | --- | --- |
| 顔、目線 | [ミラーを見る](../out/v5/films/DM-003_0117.jpg) ・ [まばたき](../out/v5/films/DM-003_0130.jpg) | [振り向く](../out/v5/films/DM-006_0630.jpg) ・ [顔の寄り](../out/v5/films/DM-006_1648.jpg) |
| 運転席 | [前を見る](../out/v5/films/DM-003_1206.jpg) | [運転中](../out/v5/films/DM-006_0049.jpg) |
| 悲鳴 | [245 コマ目](../out/v5/films/DM-003_0245.jpg) | [420 コマ目](../out/v5/films/DM-006_0420.jpg) |
| ベルト | [手元を見る](../out/v5/films/DM-003_0550.jpg) ・ [目線を上げる](../out/v5/films/DM-003_0610.jpg) | [ドアをロック](../out/v5/films/DM-006_0495.jpg) ・ [うなずき](../out/v5/films/DM-006_1038.jpg) |
| 110 番 | [電話画面](../out/v5/films/DM-003_0538.jpg) ・ [通報中](../out/v5/films/DM-003_0566.jpg) | [電話画面](../out/v5/films/DM-006_0697.jpg) ・ [通報中](../out/v5/films/DM-006_0721.jpg) |

[films.cjs](films.cjs) では、確認用ブラウザが v4 を読み込むときだけ v5 を返します。2 本とも本編のカメラ、照明、表情の指定、字幕を使いました。悲鳴も各作品の元の口と目の動きです。新しい `scream` 単体の見え方は表情の比較画像にあります。110 番の電話画面は場面のつながりを示すために入れました。水無瀬の顔は続く通報中のコマで確認できます。

- 本編の `frame.audit()` で DM-003 の 1,628 コマと DM-006 の 1,698 コマを調べました。DM-003 では水無瀬の声がない 1,389 コマすべてであごと唇が閉じています。大きく開いた 7 コマはすべて悲鳴の中です。
- 髪の先がベルトの中に隠れたため、着席時は既存の `seatDrape` で横髪をベルトの上に載せ、後ろ髪を肩の内側へ寄せました。横を向いたときに髪が引っ張られすぎないよう、耳の下から徐々に首の後ろの骨に重みを移しました。
- [contact.mjs](contact.mjs) で肩ベルトの上部と、姿勢を反映した髪・肩・襟・ニット・袖ぐりの面を調べました。[9 通りの姿勢](../out/v5/belt_poses.json) と本編の 16 コマで交差は 0 です。対象は肩側の帯の面です。縁の細い管、輪郭線、腰ベルト、座席の中まで含む全コマの衝突検査はしていません。

[同じコマの v4 と v5 を拡大した画像](../out/v5/compare_belt.jpg)の右端を見ると、DM-003 の 566 コマ目で肩より上のベルトに短い茶色の線が見えます。v4 と v5 の両方にあります。[水無瀬がいない車での検査](../out/v5/belt_seat.json)でも、背もたれの革（`Hide`）と縫い目（`Thread`）が上の帯と交差しました。車とベルトの形はそのままです。

## 互換性と検査結果

| 項目 | v4 | v5 |
| --- | ---: | ---: |
| VRM | 16,006,592 バイト | 21,840,928 バイト（1.364 倍） |
| GLB | 16,102,096 バイト | 21,967,584 バイト（1.364 倍） |
| 輪郭を含む高さ | 1.680376 m | 1.680376 m |
| 人体の骨 / スキンの骨 | 52 / 73 | 52 / 73 |
| 表情などの名前 | 24 | 30 |
| 動き / ゆれの骨 | 11 / 21 | 11 / 21 |

- [検査記録](../out/v5/checks.json)で骨の名前、初期姿勢、身長、表情の対応、動き、VRM のメタ情報とゆれの設定を v4 と照合しました。作者は「ざまぁドライブ」、商用利用は `personalProfit`、利用者は `onlyAuthor`、再配布は `false` です。メタ情報の `version` も v4 と同じ `3.0` に保ち、サムネイルの絵は v5 に更新しました。
- [glTF Validator の VRM 結果](../out/v5/validator_vrm.json)と[GLB 結果](../out/v5/validator_glb.json)は各 0 エラー、2 警告です。警告は髪と顔に `KHR_materials_unlit` と `VRMC_materials_mtoon` を併記したことに対する `MULTIPLE_EXTENSIONS` です。通常のローダーでの表示と、three-vrm で光の向きに応じて影が移ることを別々に確かめました。[VRM と Spring Bone のスキーマ検査](../out/v5/schema_vrm.json)も通りました。
- Three.js r180 と three-vrm 3.4.2 で VRM を読み込みました。11 の動きは VRM と GLB でそれぞれ両端を含め 734 コマを再生しました。GLB は v4 の 548 個のアニメーションサンプラーと 27,679 個の表情の値を照合しています。歩くときに髪 3 本、左右のイヤリング 2 本、スカート 16 本が動きます。
- [回転動画の記録](../out/v5/turntables.json)にはフレーム数、長さ、解像度と映像形式を残しています。

### 1 コマの書き出し時間

[計測記録](../out/v5/timing.json)は、1080 × 1920 の画像を 30 fps の時間軸に沿って書き出した結果です。読み込みの後、両モデルをそれぞれ 4 コマずつ慣らしました。同じ時刻の v4 と v5 を 1 組にして、毎回順番を入れ替えながら各 60 コマを計測しています。

| 測った場面 | v4 の中央値 | v5 の中央値 | v5 の増加率 |
| --- | ---: | ---: | ---: |
| 昼の光、人物のみ | 230.55 ms | 315.70 ms | +36.93% |
| 車内の光、人物のみ | 227.00 ms | 306.50 ms | +35.02% |
| DM-003、通報の場面 | 198.60 ms | 249.95 ms | +25.86% |

Chromium の WebGL 2 を Mesa の llvmpipe で動かしたときの値です。CPU で描いているので、ほかのパソコンや GPU では所要時間が変わります。

- 昼の光と車内の光では背景を省いて上半身を写し、`Vowels` の姿勢を反映してから WebGL で描画し、JPEG に変換するまでを測りました。
- DM-003 は 110 番の場面で、551〜610 コマ目の車内、外の風景、字幕、JPEG への変換までを含めました。ファイルの保存と動画の圧縮にかかる時間は含めていません。

## 動画とまだ違う所

- m3 のほおに返る明かりや、m6 の屋台の光が髪を透かす感じは動画の方がやわらかく見えます。v5 はまつげ、鼻先、瞳の光の輪郭がよりくっきりしています。ほおの赤みも常に少し残ります。
- 髪のふちの光は視点で変わります。青紫の帯と毛先の茶色は毛束の色として描いたので、外の明かりが移動しても同じ毛束に残ります。m5 で風を受ける毛先と比べると、後ろ髪の流れはそろっています。
- 斜めから見た奥の目は v4 より長く見えます。横に近づくと鼻側から隠れます。真横の「あ」は下唇まで開きますが、幅の狭い「う」は正面ほど形が伝わりません。[横からの比較](../out/v5/compare_articulation.jpg)で確認できます。
- 動画との比較では衣装を指定の赤いニットと紺のスカートに統一しました。浴衣、帽子、花飾り、手に持った物、風や手に触れて変形する髪までは再現していません。

## 作り直すとき

このリポジトリの `shorts/drive_manner/cpp_avatar/` で実行します。モデルと確認画像だけを使う場合はビルド不要です。ZIP のソースを使う場合も、同じ階層の `v3/` と作品の素材が必要です。

```sh
cd shorts/drive_manner/cpp_avatar
make -f v5/Makefile model
make -f v5/Makefile check
make -f v5/Makefile schema
make -f v5/Makefile all
```

- `model` は C++17、make、libpng、Node.js と Playwright の Chromium を使います。先に GLB を作り、ブラウザでサムネイルを描いて VRM に入れます。共通の骨、動き、服の基礎形状は v3 のヘッダーを読み込みます。v5 のモデルは輪郭を含めて頂点が 230,005 個、三角形が 402,032 枚です。
- [deps.cjs](deps.cjs) が指定の Three.js、three-vrm、glTF Validator、esbuild を `v5/.cache` と `v3/.cache` の順に探します。そろっていない場合は npm で `v5/.cache` に入れます。Playwright と WebGL 2 が動く Chromium は別途使える状態にします。
- `check` は v4 と比較するため、元の `out/minase_v4.vrm` と `out/minase_v4.glb` を読みます。任意の `schema` は Python の jsonschema と referencing、`v3/.cache/schemas/` にある VRM 1.0 の定義を使います。
- `films` は Python 3.10 以降、NumPy、Pillow、Noto Sans CJK、リポジトリのフォント、音声、台本、シーンの素材を使います。[prepare.py](prepare.py) は `v5/.tmp/` で 2 作品の字幕と口の動きを準備し、カット表と字幕の指定が元の JSON と一致することを確かめます。完成済みの動画や本編の作業ファイルに書き込みません。
- `preview` でブラウザ用の比較ファイルを作れます。`test` は `check`、`films`、`preview` を行い、通信を切った状態でパソコンとスマートフォンの画面幅で表示と操作を確かめます。
- `compare` は本編の静止画も含めて比較画像を作ります。`movies` は FFmpeg の libx264 と ffprobe を使います。`time` は書き出し時間を測ります。`all` は `test`、`compare`、`movies`、`time` を順番に実行します。`schema` は別に実行します。
