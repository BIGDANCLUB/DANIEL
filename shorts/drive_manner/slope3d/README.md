# DM-003　あおり運転で 車を降りた男

[確認ページ](out/index.html)　／　[見本を1枚で見る](out/overview.jpg)　／　[無人で動き出す動画](out/motion.mp4)　／　[素材の出典](LICENSES.md)

確認ページはローカルで開けます。写真を押すと元の大きさで開きます。信号の3色と、ミニバンとガードレールのへこみを切り替えて見比べられます。動画は縦720×1280、24 fps、235コマ、約9.8秒の無音テストです。

## 部品と三角形の数

| 部品 | 三角形 | 使い方 |
| --- | ---: | --- |
| [slope.glb](out/slope.glb) | 426,304 | 坂、住宅、歩道、T字路、3方向の信号、白い波形の柵と空き地 |
| [brake.glb](out/brake.glb) | 2,118 | 右ハンドルのミニバン用。駐車ブレーキのボタンと表示、メーターの N |
| [recorders.glb](out/recorders.glb) | 21,578 | ミントの軽用。前後のドラレコ、赤いランプ、鏡と枠 |
| **新規3点の合計** | **450,000** | [各ノードの内訳と形式検査](out/stats.json) |

ミニバンのへこみは [impact.mjs](impact.mjs) で、読み込んだ車の一部を複製して作ります。三角形数は変わりません。元の [van.glb](../cars3d/out/van.glb) は623,297、[kei_mint.glb](../cars3d/out/kei_mint.glb) は573,547です。車2台と新規部品、[遠景の車3台](out/views/distance.jpg)、接地影を含むセットは **1,671,306** 三角形です。非表示の表示板を含み、人物は除いています。

## 画角を選ぶ

| 場面 | 確認画像 |
| --- | --- |
| 坂と停止位置 | [斜め上](out/views/above.jpg)・[横からT字路まで](out/views/side.jpg)・[2台の真横](out/views/profile.jpg)・[坂の上から](out/views/downhill.jpg)・[赤信号で停止](out/views/stopped.jpg) |
| 交差点 | [停止線と横断歩道](out/views/junction.jpg)・[真上から](out/views/plan.jpg)・[植えこみと空き地](out/views/field.jpg)・[カーブミラー](out/views/corner.jpg) |
| 信号 | [赤](out/views/red.jpg)・[黄](out/views/yellow.jpg)・[青](out/views/green.jpg) |
| ミニバン | [空の運転席](out/views/empty.jpg)・[駐車ブレーキ OFF](out/views/brake.jpg)・[メーターの N](out/views/neutral.jpg) |
| 車の変形 | [0](out/views/dent0.jpg)・[0.5](out/views/dent50.jpg)・[1](out/views/dent100.jpg)・[斜めからの寄り](out/views/crease.jpg) |
| 柵の変形 | [0](out/views/rail0.jpg)・[0.5](out/views/rail50.jpg)・[1](out/views/rail100.jpg) |
| 車と柵を合わせた画 | [接触時の上空](out/views/impactTall.jpg)・[横の寄り](out/views/contact.jpg)・[停止後](out/views/after.jpg) |
| 水無瀬の軽 | [前のドラレコ](out/views/frontUnit.jpg)・[後ろのドラレコ](out/views/rearUnit.jpg)・[レンズ](out/views/optic.jpg)・[ルームミラーの反射](out/views/mirror.jpg) |
| ドラレコから見た画 | [前方](out/views/dash.jpg)・[前方の縦](out/views/dashTall.jpg)・[後方のミニバン](out/views/rear.jpg)・[後方の同じ画角でミニバンなし](out/views/reverseEmpty.jpg) |

[台本 v1](../dm003/script_v1.md) の舞台に合わせ、[v2](../dm003/script_v2.md) のカット7用に N の表示も加えました。信号の手前は停止線と左右折の矢印にして、「止まれ」の文字は重ねていません。家の表札は短い線で表現しました。ロゴ、実在の地名、ナンバーの文字は入れていません。

## 座標

単位は m、上が +Y、坂を下る方向が +Z です。下りの左車線が +X 側、運転席側が −X です。家や塀は段ごとに水平で、歩道と縁石は道に沿います。

| 目印 | 位置 |
| --- | --- |
| 下り車線の中心とセンターライン | X = 1.75 と X = 0 |
| 路面 | Z = −6 まで勾配7.5％。−6〜0 でなめらかに水平になり、交差点は Y = 0 |
| ミニバンと軽の初期位置 | X = 1.75、Z = −9.91 と −16.87。ミニバンの先端から停止線まで約0.74 m |
| 停止線と横断歩道 | Z = −6.4 と −4.85〜−1.73 |
| T字路の横の道 | Z = 0〜8。両側に道が続き、正面には進路がない |
| 柵の手前の山と衝突中心 | Z = 7.94、X = 1.75。柵の奥は低木と空き地 |
| 遠景の車 | 坂の上の Z = −84.5、−111.3、−128.6。交差点には車も人も置いていない |

道路の基準値は GLB 内の `World` の `extras` と `set.layout` にあります。路面高は `set.terrain.height(z)`、前後の車軸で道路に合わせる配置は `set.terrain.place(車, x, z, yaw, 車輪の中心座標)` です。

## three.js で組み立てる

`shorts/drive_manner/` を基準にした ES モジュールの例です。ブラウザ側で `three` と `three/` を解決してください。`make views` と `make motion` は [render.cjs](render.cjs) がローカルファイルを渡すため、サーバーを立てずに実行できます。

```js
import * as THREE from 'three'
import { daylight } from './highway3d/studio.mjs'
import { createSet } from './slope3d/stage.mjs'
import { streetReflection } from './slope3d/streetlight.mjs'

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
renderer.setSize(1080, 1920)
document.body.append(renderer.domElement)
const scene = new THREE.Scene()
const light = await daylight(scene, renderer)
const set = await createSet({ actors: false, distant: true })
scene.add(set.root)
light.focus([0, 2, -8], 34)
const probe = streetReflection(scene, renderer, set)
const camera = new THREE.PerspectiveCamera(61, 9 / 16, 0.06, 650)
camera.position.set(-2.32, 12.38, -8.35)
camera.lookAt(1.26, 0.38, 1.8)
light.focus([1.26, 0.38, 1.8], 28)

function draw(seconds) {
  set.pose(set.motion.sample(seconds))
  renderer.render(scene, camera)
}
draw(set.motion.impact)
```

`sample` は開始からの秒数で位置を決めます。コマ順に依存しません。車は右ドアを約54度開けたまま約15.32 m進み、約7.45秒で柵に当たります。そこから約0.23秒でへこみ、車体とドアが揺れて少し押し戻されます。4輪は坂の曲面に沿った距離で回ります。確認動画と同じカメラの切り替えは [views.mjs](views.mjs) の `frame` にあります。

### 場面を個別に作る

`set.pose` は毎回、省略した項目を初期値に戻します。人物を表示する場合は作成時に `actors: true` を指定します。水無瀬と金森の既存のトゥーン調の運転姿勢を読みます。`distant: false` で遠景車を省けます。

```js
// 後方のミニバンと運転席の金森
set.pose({ keiZ: -36, z: -40.96, driver: true, keiDriver: false, signalColor: 'green' })
const rearCamera = set.recorders.rear
rearCamera.aspect = 16 / 9
rearCamera.fov = 65
rearCamera.updateProjectionMatrix()
renderer.setSize(1600, 900)
renderer.render(scene, rearCamera)

// 駐車ブレーキをかけ忘れた場面
set.pose({ door: THREE.MathUtils.degToRad(54), neutral: true, brake: false })

// 中間までへこませて、柵から離した状態で見比べる
set.pose({ z: 1.97, damage: 0.5, showKei: false })
```

| 操作 | 使い方 |
| --- | --- |
| `set.signal.set('red', 'green')` | 1つ目は坂、2つ目は横の道の両方向。`red`、`yellow`、`green`、`off`。`pose` では `signalColor` と `crossColor`。既定は両方赤 |
| `set.crash.set(0.5)`、`set.rail.set(0.5)` | 個別の変形量。`pose({ damage: 0.5 })` は車と柵を同時に変形。0で元に戻る |
| `set.parking.set(false, true)` | 1つ目は駐車ブレーキ。オフで OFF と消灯、オンで ON と赤いランプ。2つ目は N 表示の有無 |
| `set.recorders.set(true)` | 前後の録画表示と赤いランプ。`pose` では `recording` |
| `set.recorders.front`、`set.recorders.rear` | 軽に追従するカメラ。車両内の座標は前が (0.205, 1.4173, 0.7838)、後ろが (0.06508, 1.4281, −1.4709) |
| `set.recorders.reflect(renderer, scene, camera)` | 車内のカメラを置いた後、本画面の描画前に毎コマ呼ぶ。鏡面に対して視点を反転して描画。終了時に `set.recorders.release()` で反射用バッファを解放 |
| `set.crash.drive`、`set.mint` | 元の [cars3d の操作](../cars3d/rig.js)。`door` はラジアン、`travel` は累積走行距離を m で渡す |

すでに読み込んだ車には [equipment.mjs](equipment.mjs) の `addBrake(van, await part('brake'))`、`addRecorders(kei, await part('recorders'))` と [impact.mjs](impact.mjs) の `dentVan(van)` をそれぞれ1回だけ呼べます。`part` は [stage.mjs](stage.mjs) から読みます。`van` と `kei` は GLTFLoader の `gltf.scene` です。柵には `dentRail(road)`、信号には `signals(road)` を使います。`createSet` で組み立てた場合、これらの取り付けは済んでいます。

## 1080×1920 の書き出し時間

縦の PNG は **1コマあたり中央値2.94秒** でした。4つの画角で1回ずつ予備描画し、その後各3回、合計12回を測りました。各回の値は [benchmark.json](out/benchmark.json) にあります。

| 画角 | 本画面で描いた三角形 | 中央値 | 最短〜最長 |
| --- | ---: | ---: | ---: |
| 坂の上空 | 2,274,282 | 3.685 秒 | 3.266〜3.734 秒 |
| 軽の前方ドラレコ | 1,895,762 | 2.815 秒 | 2.409〜2.953 秒 |
| 信号待ちの2台 | 2,245,400 | 3.145 秒 | 2.745〜3.414 秒 |
| 柵に当たる場面 | 881,507 | 2.778 秒 | 2.585〜2.924 秒 |

three.js r180 と Chromium 158 を使い、CPU 4つで SwiftShader を動かしました。アンチエイリアスあり、影のマップは3072四方です。各回に車とカメラの更新、影と画面の描画、PNG への変換、ブラウザからの受け取りとファイル保存を含めました。モデルと空の読み込み、街の反射の準備は初回に済ませています。動画は別に720×1280で作りました。

表の三角形数は `renderer.info.render.triangles` の値です。画角によって、映る物、人物、透過部分の描画回数が変わります。影用の描画は数に含みません。先頭の部品表はモデル自体の三角形数です。

## 作り直しと検査

見るだけなら `out/` の画像、動画、確認ページをそのまま使えます。再生成はこのディレクトリで実行します。モデルと元画像は既存の保存先から読みます。

| コマンド | 出力・検査 |
| --- | --- |
| `make models` | GLB 3点を作る。路面や家の細かい陰影も計算する |
| `make verify` | glTF の形式と three.js での動きを検査して [stats.json](out/stats.json) と [checks.json](out/checks.json) を更新 |
| `make views` | `out/views/` に34枚の画像を出す |
| `make motion` | `out/motion.mp4` を作り、全コマを読み直して [movie.json](out/movie.json) を更新 |
| `make bench` | 1080×1920 の PNG で時間を測り直す。計測用の画像は `.tmp/bench/` に保存 |
| `make album` | 確認ページと見本を作り、幅390と1400ピクセルで画像と切り替えを検査 |
| `make all` | 上の作業を順に行う |

調整中は `node render.cjs --quick rear dent100` で指定した画像だけ、`node render.cjs --quick --motion` で動きの要所だけを `.tmp/views/` に出せます。画角名は [views.mjs](views.mjs) の `shots` を参照してください。動画の途中で止まった場合、モデルと撮影条件が同じなら `node render.cjs --motion --resume` で `.tmp/frames/` に残ったコマを再利用できます。再開後は `python3 check_movie.py` で動画を検査してください。設定を変えたら `make motion` で全コマを作り直します。

### 使用した環境

- モデル生成には Python 3.13、NumPy、Pillow、OpenCV、requests、embreex を使います。[town3d](../town3d/README.md) の `.cache/packages/` と `.cache/polyhaven/` にある計算ライブラリと元画像を利用します。
- 描画と検査には Node.js 22、Playwright 1.63、Chromium、[既存の環境](../cpp_avatar/staff/) の `.cache/node_modules/` 内の three 0.180.0 と gltf-validator を使います。動画用に libx264 対応の FFmpeg と ffprobe が必要です。
- 昼の空は `../town3d/out/day.hdr`、車は `../cars3d/out/` の2台と `../highway3d/out/` の `compact_far`、`wagon_far`、`sedan_far` を使います。人物を出す画では `../cpp_avatar/out/minase_v3.vrm`、`../cpp_avatar/kanamori/out/kanamori_v1.vrm` と運転姿勢のデータを読みます。

### 確かめたことと撮影上の注意

- 新規 GLB 3点は形式検査でエラー、警告ともに0件でした。信号は消灯を含む16通りを検査しました。駐車ブレーキと録画ランプのオン・オフ、前後カメラの向きも確認しています。
- [動きの検査](checks.mjs)では235コマ分のドアの開き、無人の状態、タイヤの回転と接地を調べました。ドアは約50〜58度の範囲で開いています。車体と柵は変形量を 0 → 0.5 → 1 → 0 と変え、頂点位置と法線が元の値に戻ることを確認しました。
- 変形量1で前後方向に最も動く頂点は車が約32.7 cm、柵が約10.5 cmです。衝突中の31時点で、柵の波形と車の前面の頂点、無地のプレート面を照合しました。サンプル内の最小のすき間は約0.36 mmです。坂に沿った速度と正面衝突の見え方をこの場面用に計算しています。別の角度の衝突や車の物理的な破損を予測する機能はありません。
- 比較用の車と柵は別々に見える位置で撮影しています。横からの2枚は手前の家、庭、カーブミラーと歩道柵を非表示にしました。車内の寄りには補助光を置き、一部の画でガラスの透け方を調整しています。
- 窓や車体、カーブミラーの反射は路上の1地点から作っています。軽のルームミラーは撮影位置に合わせて後方の映像を描きます。家は外観用で、遠くの樹木や車3台は形を簡略化しています。
- [動画の検査](check_movie.py)では MP4 を最後までデコードし、解像度、コマ数、空のコマがないこと、大きく画が変わる位置が予定した3つのカットと合うことを確認しています。
