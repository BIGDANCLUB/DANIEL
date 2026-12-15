# DM-002　渋滞がイヤで 路肩を走る男

[確認画像と動画の一覧](out/index.html)　／　[渋滞の全体図](out/overview.jpg)　／　[車種別の一覧](out/fleet.jpg)　／　[小物とパンク](out/parts.jpg)　／　[警察官](../cpp_avatar/police/README.md)

`out/index.html` をブラウザで開くと、確認画像を組み合わせて見られます。各画像を押すと元の大きさになります。[パンクとランプの動画](out/motion.mp4) は9秒、[警察官の演技](../cpp_avatar/police/out/acting.mp4) は約15秒です。どちらも無音の部品テストです。

## 主なファイルと三角形の数

下の GLB はすべて m 単位で、上は +Y、車の前は +Z、進行方向の左は +X です。三角形の数はモデル1つ分で、表示時に足す影の板や発光の効果は含みません。[ノード別の数と検査結果](out/stats.json) もあります。

| モデル | 通常版 | 遠景版 |
| --- | ---: | ---: |
| [高速道路 432 m](out/highway.glb) | 272,632 | — |
| [セダン](out/sedan.glb) | 63,036 | [8,104](out/sedan_far.glb) |
| [コンパクトカー](out/compact.glb) | 61,892 | [8,044](out/compact_far.glb) |
| [ワゴン](out/wagon.glb) | 62,088 | [8,172](out/wagon_far.glb) |
| [小型トラック](out/delivery.glb) | 28,452 | [5,404](out/delivery_far.glb) |
| [大型トラック](out/lorry.glb) | 39,380 | [6,556](out/lorry_far.glb) |
| [パトカー](out/patrol.glb) | 72,522 | — |
| [ボルト付きの落下物](out/debris.glb) | 10,788 | — |
| [ゴルフバッグとクラブ](out/golf.glb) | 32,876 | — |
| [警察官 VRM](../cpp_avatar/police/out/police_v1.vrm) | 362,722 | — |
| [既存の黒いミニバン](../cars3d/out/van.glb) | 623,297 | 警告灯のみ +2 |

道路に車は焼き込んでいません。[queue.mjs](queue.mjs) の `traffic` に色と位置を設定した周囲の車が14台あります。水無瀬と黄色の軽、金森のミニバン、パトカーを足すと18台です。さらに遠方20台と対向車6台を繰り返し配置した確認用の全体では44台です。`distant: false` で後者26台を省けます。`_far` は室内を省き、ガラスを不透明にした軽いモデルです。切り替えは配置表で指定します。

## 場所と光

- [道路の上から](out/views/plan.jpg) 見て、左の走行車線の中心は X = 1.75、右の追越車線は −1.75。X = 0 の白い破線は長さ8 m、周期20 m です。X = 3.5 が路肩側の実線、路肩の中心は X = 5.05 です。
- [左のガードレール](out/views/rail.jpg) の外、X = 7.1〜9.2 付近に平らな草地をとり、その先をのり面にしています。[立ち話の見本](out/views/verge_talk.jpg) では警察官を (8.06, 0.007, 7.77) に置きます。本線の反対側にも車道、防音壁、照明柱があります。
- 主な造形範囲は Z = −216〜216 です。その奥には遠景に道の端が映りにくいよう簡易舗装を延ばし、山並み、町、木々を置きました。[路面の粒](out/views/asphalt.jpg) は法線の細かさを別の縮尺で付け、わだち、補修跡と白線を重ねました。
- [studio.mjs](studio.mjs) で [前作の昼の HDRI](../town3d/out/day.hdr) を読み、空と反射に使用します。太陽光の影は撮影位置に合わせて `focus(注視点, 半幅)` を更新します。影の範囲を絞ると小さな金具の輪郭も出ます。
- 読める文字は案内標識の「出口 2 km」とパトカーの「警察」です。プレート、車名、車のエンブレム、ゴルフバッグに文字やロゴを加えていません。外部の美術素材7点はすべて CC0 です。配布元と各データの利用条件は [LICENSES.md](LICENSES.md) にあります。

## three.js で渋滞を出す

`shorts/drive_manner/` を起点にした ES モジュールの例です。ブラウザから HTTP で開き、`three`、`three/`、`@pixiv/three-vrm` を解決できる環境で使います。[render.cjs](render.cjs) はローカルファイルを Playwright に渡すため、別途サーバーを立てずに動きます。

```js
import * as THREE from 'three'
import { model, finish, daylight } from './highway3d/studio.mjs'
import { queue, stages, angles } from './highway3d/queue.mjs'

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
document.body.append(renderer.domElement)
const scene = new THREE.Scene()
const light = await daylight(scene, renderer)
scene.add(finish(await model('highway')))
const q = await queue({ drivers: true, withOfficer: true, distant: true })
scene.add(q.root)

const name = 'jam'
q.pose(stages[name])
const [eye, at, fov, width, height, near, radius] = angles[name]
renderer.setSize(width, height)
const camera = new THREE.PerspectiveCamera(fov, width / height, near, 1250)
camera.position.fromArray(eye)
camera.lookAt(...at)
light.focus(at, radius)
renderer.render(scene, camera)
```

| 呼び出す場面 | 確認画像 |
| --- | --- |
| `jam`・`overhead`・`crossing` | [斜め上](out/views/jam.png)・[真上](out/views/overhead.jpg)・[白線を越える時](out/views/crossing.jpg) |
| `dash`・`record` | [パトカーのドラレコ縦](out/views/dash.png)・[横](out/views/record.jpg) |
| `mint`・`pass`・`driver` | [水無瀬の車内](out/views/mint.png)・[横長の助手席視点](out/views/pass.jpg)・[金森を横から](out/views/driver.jpg) |
| `shoulder`・`arrive`・`stop` | [路肩](out/views/shoulder.jpg)・[パトカー](out/views/arrive.jpg)・[停車位置](out/views/stop.jpg) |
| `verge_talk`・`after` | [柵の外の警察官](out/views/verge_talk.jpg)・[動き出した軽から](out/views/after.jpg) |

場面は独立した配置例です。`q.pose({ x: 5.05, z: 12.03, flat: 1, seconds: 0.8, response: 1, question: true })` のように変更できます。`x, z, yaw` がミニバンの位置と向き、`flow` が列の移動距離、`seconds` が秒数です。`response` は0で列の中、0を超えると路肩を進むパトカーの位置を指定し、1で停車します。`question` で警察官を草地に出し、運転席の金森を隠します。`showMintDriver: false` は車内視点で水無瀬がカメラにかぶるのを防ぎます。役者を省く場合は `queue({ drivers: false, withOfficer: false })` が使えます。

## 部品を単独で使う

### 車の色、車輪、パトカー

```js
import { vehicle, displayFrame } from './highway3d/traffic.mjs'

const car = await vehicle('wagon', 0x244968)
car.position.set(1.75, 0, 13)
car.travel(2.2)
scene.add(car)

const patrol = await vehicle('patrol')
patrol.position.set(5.05, 0, 2.58)
scene.add(patrol)
patrol.beacon(0.25, true)
const still = await new THREE.TextureLoader().loadAsync('./highway3d/out/views/record.jpg')
still.colorSpace = THREE.SRGBColorSpace
displayFrame(patrol, still)
```

`vehicle` の第1引数は拡張子を省いた車のファイル名です。`travel` は走行距離を m で与えて車輪を回します。車の位置は別に設定します。赤色灯は `patrol.beacon(秒, 点灯するか)` を毎コマ呼び、左右で逆向きに反射板を回します。GLB 単体には赤色灯の形、ドアの文字と `DashCam` があります。必要な動きと光は [traffic.mjs](traffic.mjs) が加えます。`queue` では `q.cameraMount.getWorldPosition(new THREE.Vector3())` でカメラの目の位置を取得できます。

### ミニバンのパンク、金具とバッグ

```js
import { vanKit, metal } from './highway3d/inserts.mjs'

const { van, rig, golf } = await vanKit()
const bracket = await metal()
bracket.position.set(5.859, 0, 7.535)
bracket.rotation.y = -0.19
scene.add(van, bracket)

function setVan(z, seconds, flat) {
  van.position.set(5.05, 0, z)
  rig.set(flat, seconds, { distance: z + 11.71, hazard: flat > 0, alert: flat > 0 })
}
setVan(12.03, 0.81, 1)
```

- X = 5.05、Z = 6 でミニバンの左前輪の軸が金具の中心を通ります。車体の中心と軸の差は X = 0.809、Z = 1.535 です。落下物は1つで、飛び散る動きはありません。
- `rig.set(変形量, 秒, オプション)` の変形量は0〜1です。[通常](out/views/tyre.jpg)・[中間](out/views/tyre_half.jpg)・[空気が抜けた状態](out/views/flat.jpg) を連続して指定できます。左前のゴム部分だけ複製して、タイヤが回ってもつぶれる面を路面に保ちます。最大で車軸が68 mm下がり、車体が左へ約1.44度、前へ約0.71度傾きます。物理シミュレーションを使わず、変形の量を演出側で決める方式です。
- `distance` は累積走行距離です。`hazard` で前後と左右ミラーを0.36秒ごとに点滅、`alert` でメーター中央の警告灯を点灯します。どちらも省略時は変形量が正の時に作動します。
- 既に読み込んだ [van.glb](../cars3d/out/van.glb) には [van.mjs](van.mjs) の `puncture(gltf.scene)` を1度だけ呼びます。元のファイルに変更はありません。元のハンドルとドアの操作は `rig.drive` です。運転手と荷物は `rig.body` に取り付けると車体と一緒に傾きます。
- `vanKit()` は [バッグ](out/views/golf.jpg) を2列目のひじ掛けに渡してあります。単体なら `await model('golf')` で読み、`stowBag(rig.body, bag)` で配置します。

## 書き出しと検査

このフォルダで実行します。配布用 GLB と確認画像を見るだけなら再生成は不要です。

| コマンド | 内容 |
| --- | --- |
| `make models` | 道路、車、金具、バッグ、警察官を生成 |
| `make verify` | glTF Validator、VRM のスキーマ、骨、動き、タイヤ、ランプ、車の間隔を検査 |
| `make views` | 場面、車、部品、人物の静止画を順番に生成 |
| `node render.cjs --quick jam dash mint` | 軽い確認。`.tmp/views/` に幅と高さを52%にした画像を保存 |
| `node render.cjs impact flat warning` | 指定した画角だけ通常サイズで生成 |
| `make bench` | 1080×1920 の PNG で三つの視点を計測 |
| `make motion` | 2本の無音テストを FFmpeg で動画化 |
| `make album` | 画像を一覧にし、ローカルの `out/index.html` を更新 |
| `make all` | 上記の生成、検査、計測、動画、一覧を順に実行 |

造形は [road.py](road.py)、[landscape.py](landscape.py)、[fleet.py](fleet.py)、[props.py](props.py) です。[common.py](common.py) が町のメッシュ出力を共用します。撮影設定は [views.mjs](views.mjs)、[inserts.mjs](inserts.mjs)、[queue.mjs](queue.mjs)、動画は [motion.mjs](motion.mjs) にあります。車種別の横からの写真などでは見通しのために中央分離帯と対向側の柵を隠しています。窓越しの演技テストだけ助手席のガラスを薄め、車内小物の寄りには補助光を入れています。

依存環境は Python 3、NumPy、Pillow、OpenCV、embreex、Noto Sans CJK JP、Node.js 22、Playwright と Chromium、FFmpeg です。人物の C++ と検証の依存関係は [警察官の案内](../cpp_avatar/police/README.md) を参照してください。描画に使う前作の車、人物、ポーズ、HDRI は元の位置から読みます。

- Python の追加パッケージと CC0 素材は `../town3d/.cache/packages` と `../town3d/.cache/polyhaven` を参照します。キャッシュがない時は `make -C ../town3d sources` で準備できます。
- JS は `../cpp_avatar/staff/.cache/node_modules` 内の three 0.180.0、@pixiv/three-vrm 3.4.2、gltf-validator 2.0.0-dev.3.10 を使いました。必要な場合は `make -C ../cpp_avatar/staff deps` で準備できます。
- [自動検査](out/checks.json) では、左前輪を回しつつ101段階を調べ、接地と変形量0での頂点復元を確認しました。全13配置で、車体とミラーを含む外接箱どうしの水平距離は最小約0.42 m です。配置間の任意の移動経路を保証する検査にはしていません。

## 1080×1920 の書き出し時間

[計測の全9回と環境](out/benchmark.json) を記録しました。three.js r180、Chromium 158、SwiftShader のソフトウェア描画、CPU 4並列です。アンチエイリアスを有効にし、太陽の影は3072×3072です。

| 視点 | 描画した三角形 | 1コマの保存時間の中央値 | 3回の範囲 |
| --- | ---: | ---: | ---: |
| 上空 `jam` | 3,588,499 | 2.524秒 | 2.390〜3.296秒 |
| ドラレコ `dash` | 3,428,945 | 2.419秒 | 2.285〜2.519秒 |
| 水無瀬の車内 `mint` | 1,447,914 | 4.110秒 | 2.950〜4.211秒 |

各視点を1回予備描画し、その後3回ずつ測りました。全9回の中央値は **2.524秒** です。モデルと HDRI の初回読み込みは含めず、場面の更新、影と本画面の描画、PNG への変換、ブラウザからの受け渡し、ファイル書き込みを含めています。マシンの混み具合でも時間は変わります。

描画数は three.js の `renderer.info.render.triangles` で、本画面に描いた分です。影用の再描画はこの数に含めません。カメラの外も含む道路と車の配置全体は、人物を読み込まない場合に約290万三角形です。描画数は、カメラの範囲、人物の有無、両面を描く材質などで変わります。

## 使う時の注意

- 通常版の周囲の車は外から見える座席や運転席まで作りました。周囲の運転手は置いていません。遠くの町は外観、木の葉は向きの異なる板を重ねています。遠景に近づく撮影では簡略化が分かります。
- 金具の位置とパンク量は独立しています。衝突による自動変形やタイヤ内の空気圧計算、金具の飛び出しはありません。
- これは部品と配置の例です。警察官の窓越しの演技と画面の提示は単体で確認できます。台本 v2 の会話用には草地の `Talk` を用意しました。屋外での金森との掛け合い、音声との同期、本編のカットつなぎは含めていません。
