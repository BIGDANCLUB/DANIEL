# DM-019　高規格救急車

[確認画像24枚と動画の一覧](out/index.html)　／　[3台を同じ縮尺で比較](out/views/lineup.jpg)　／　[走行と制動の動画](out/motion.mp4)（赤色灯の点滅あり、3.25秒、無音）

<a href="out/views/portrait.jpg"><img src="out/views/portrait.jpg" alt="市街地に進入する救急車" width="36%"></a>
<a href="out/views/passing.jpg"><img src="out/views/passing.jpg" alt="後方から見た救急車" width="36%"></a>

右ハンドルのハイルーフ車です。前と左右、後ろの4か所に自作の「救急」を入れました。正面はそのまま読めます。ナンバーは無地で、車名、自治体名、紋章やマークはありません。前席の窓は透明、後ろの窓は上端を残してすりガラス仕上げです。

| 車両 | 三角形 | 画像込みの容量 | 使いどころ |
| --- | ---: | ---: | --- |
| [通常版](out/ambulance.glb) | 374,532 | 9,796,428 B | 前景、車輪や灯具の寄り、窓越しの演技 |
| [遠景版](out/ambulance_far.glb) | 14,854 | 701,532 B | 引きの画。レンズ、足回り、内装を簡略化 |

車両ごとに単独で開ける GLB です。テクスチャは「救急」の透過 PNG 1枚を内蔵しています。シーンに追加する接地影と光は三角形数に含めていません。[部品別の集計](out/stats.json) と [更新履歴](READY.md) も参照できます。

## three.js から使う

`shorts/drive_manner/` を起点に、照明を置いた `scene` に追加する例です。ブラウザでは HTTP で開き、import map かバンドラーで `three` と `three/` を解決してください。[ambulance.mjs](ambulance.mjs) は自身の場所を基準に `out/` の GLB を読み込みます。

```js
import { ambulance } from './ambulance3d/ambulance.mjs'

const car = await ambulance()
scene.add(car)

// シーンの時刻と、開始位置からの累積走行距離を毎フレーム渡す
function frame(seconds, metres) {
  car.position.set(1.75, 0, -12 + metres)
  car.travel(metres).siren(seconds).headlights(true)
  car.signal(seconds >= 2 ? 'left' : false, seconds)
  car.brake(seconds >= 3)
}
frame(0, 0)
```

[highway3d の vehicle](../highway3d/traffic.mjs) と同様に、`travel` は車輪だけを回します。車体の移動は軌道に合わせて設定してください。例えば [jam3d](../jam3d/README.md) の大通りを西に走らせる場合は、`car.rotation.y = -Math.PI / 2` と `car.position.set(32 - metres, 0, 1.75)` を使います。

| 呼び出し | 動き |
| --- | --- |
| `car.travel(metres)` | 4輪を車軸中心で X 軸回転。負の距離で後退。角度は距離 ÷ 0.345 ラジアン |
| `car.siren(seconds, enabled = true)` | 屋根、グリル、側面、後方が片側ずつ2回点滅。0.36秒で左右交代、0.72秒周期。第2引数を `false` にすると消灯。音声なし |
| `car.flash(left, right)` | 左右別の赤色灯の強さを各0〜1で直接指定。`siren` と同じ灯具と周囲光を操作 |
| `car.brake(value)` | 左右と中央上の制動灯。`true`、`false` または0〜1 |
| `car.signal(direction, seconds)` | 前後とミラーの合図灯。`'left'`、`'right'`、`'L'`、`'R'`、`'hazard'`、消灯は `false`。秒数を省くと点灯を保持 |
| `car.headlights(value)` | 前照灯の発光。`true`、`false` または0〜1 |
| `car.door(name, fraction)` | 下表のドアを指定。0で閉、1で全開。例は `car.door('Slide_L', 1).door('Liftgate', 1)` |

すべて車体を返すので続けて呼べます。点滅と車輪には絶対時刻と累積距離を渡すため、撮り直しで同じコマに戻れます。複数台を置くときは毎回 `await ambulance()` を呼びます。読み込んだモデルを共有し、発光用のマテリアルは各車で独立させています。

- `await ambulance({ far: true })` で遠景版を指定できます。切り替えは呼び出し側で行います。
- 赤い光は屋根、前、横、後ろの4個の `PointLight` で、点滅に合わせて周囲の路面や車体を照らします。遠方の負荷を抑えるときは `{ far: true, spill: false, halos: false, shadows: false }` を渡せます。順に遠景版、周囲光なし、光のにじみなし、接地影の板なしです。太陽の影はシーン側で設定します。
- 読み込み済みのデータには同じモジュールの `rigAmbulance(gltf.scene)` を使えます。GLB 単体では静止状態です。

## 向き、座席、可動部

単位は m。車体中央直下の路面が原点で、上は +Y、進行方向は +Z、車両の左は +X、右は −X です。車体の基準寸法は長さ5.60 × 幅1.90 × 高さ2.50 m。閉扉した通常版の外接寸法は、バンパー、ステップ、ミラー、アンテナを含めて約5.712 × 2.402 × 2.604 m です。すれ違いの余白にはミラー込みの幅を使ってください。

[seats.json](out/seats.json) の `cars.ambulance` に着座の目安をまとめました。座標は車体ローカルの XYZ 順です。人物は含みません。腰位置を各座席ノードに合わせ、体格に応じて手足を調整してください。

| 席 | ノード | 腰の中心 | 座面上端 |
| --- | --- | --- | --- |
| 運転席 | `Seat_R` | (−0.454, 0.981, 1.338) | (−0.454, 0.890, 1.398) |
| 助手席 | `Seat_L` | (+0.454, 0.981, 1.338) | (+0.454, 0.890, 1.398) |

ハンドル中心は (−0.454, 1.335, 1.824)、床面は Y = 0.547。`car.getObjectByName('World').userData` にも両席の腰位置、`floor_y`、`steering_center`、`steering_axis`、`steering_radius`、`steering_node` を収録しているので、[driverPlayer](../cpp_avatar/mobs/driver.mjs) の第2引数にそのまま渡せます。ハンドル軸は (0, −0.428, 0.904) で、Y 成分は負です。

既存の VRM ローダーで運転手を読み込んだ例です。

```js
import { driverPlayer } from './cpp_avatar/mobs/driver.mjs'

const world = car.getObjectByName('World')
const driver = driverPlayer(loadedDriver, world.userData)
world.add(driver.group)
driver.pose(0)
```

後室には通常版でベンチ、収納、手すりを設け、開いたドア越しに見える範囲を作っています。

| 部品 | ノードと基準 |
| --- | --- |
| 車輪 | `World.userData.wheelNodes` の4つ。`Wheel_R_1680Front`、`Wheel_L_1680Front`、`Wheel_R_1490Rear`、`Wheel_L_1490Rear`。中心は X = ±0.803、Y = 0.345、前 Z = 1.68、後 Z = −1.49 |
| 前席ドア | `Door_R`、`Door_L`。ヒンジを軸に左右へ各58度 |
| スライドドア | `Slide_R`、`Slide_L`。外に0.144 m、後ろへ1.43 m |
| バックドア | `Liftgate`。上端のヒンジで86度上げる |
| 屋根前端 | `Lightbar` の下に `Speaker`、`BeaconRoof_L`、`BeaconRoof_R` |
| ほかの赤色灯 | `BeaconGrille`、`BeaconSide`、`BeaconRear` にそれぞれ `_L` と `_R` |
| 前照灯、制動灯 | `Headlight_L`、`Headlight_R`、`Brake_L`、`Brake_R`、`Brake_C` |
| 合図灯 | `SignalFront`、`SignalSide`、`SignalRear` にそれぞれ `_L` と `_R`。ミラーは前席ドアに追従 |

## 確認画像と再生成

[一覧](out/index.html) はローカルで直接開けます。正方形の画像は各1200 × 1200、縦画と動画は1080 × 1920です。動画は24 fps、全78コマ。接近、通過後の左合図、制動の順です。

- [前](out/views/front.jpg)・[右](out/views/side.jpg)・[左](out/views/left.jpg)・[後ろ](out/views/rear.jpg)・[斜め前](out/views/angle.jpg)・[斜め後ろ](out/views/back.jpg)・[真上](out/views/top.jpg)
- [グリル](out/views/grille.jpg)・[警光灯](out/views/beacon.jpg)・[スピーカー](out/views/speaker.jpg)・[バックドア](out/views/hatch.jpg)・[側面後部](out/views/closeSide.jpg)・[前輪](out/views/arch.jpg)・[屋根](out/views/roof.jpg)
- [運転席](out/views/driver.jpg)・[開扉](out/views/doors.jpg)・[後室](out/views/bay.jpg)・[点灯](out/views/lights.jpg)・[制動と左合図](out/views/brake.jpg)
- [遠景版](out/views/far.jpg)・[ミニバン、救急車、パトカーの順で比較](out/views/lineup.jpg)・[市街地](out/views/street.jpg)・[縦画の前](out/views/portrait.jpg)・[縦画の後ろ](out/views/passing.jpg)

このディレクトリで `make all` を実行すると、以下を順に1つずつ実行します。単独での実行もできます。

```sh
nice -n 10 python -B build.py
nice -n 10 node validate.cjs
nice -n 10 node render.cjs --check
nice -n 10 node render.cjs
nice -n 10 node render.cjs --motion
nice -n 10 python -B verify.py
```

- [build.py](build.py) はヘッドレスの Blender Python（`bpy`）、NumPy、Pillow、g++ と OpenMP を使います。[cars3d の計算処理](../cars3d/shade.cpp) で頂点に陰を焼き込みます。既定は通常版256、遠景版64サンプルです。両モデルを検証してから差し替えます。公開時は `--ready '変更内容'` で [READY.md](READY.md) に1行追記できます。
- [render.cjs](render.cjs) は Node.js と Playwright の Chromium を使い、プロジェクト内の `../cpp_avatar/staff/.cache/node_modules` から three.js と glTF Validator を参照します。動画はフレームを FFmpeg に直接送り、最後に ffprobe で検査します。
- `nice -n 10 node render.cjs --quick angle rear` で選んだ画角を60%に縮めて `.tmp/views/` に保存します。`--normals` を付けると透明部を除いて裏面を赤く示し、`.tmp/normals/` に保存します。画角名は [views.mjs](views.mjs) にあります。
- [Chromium の検査結果](out/checks.json) には、65通りの走行距離での車軸と接地、座席位置、ドア開閉、左右の点滅、周囲光、複数台の灯火の独立性を記録しています。通常版と遠景版ともに glTF Validator のエラーと警告は0件です。

[運転手3体](../cpp_avatar/mobs/README.md)を使う任意の着座検査は `nice -n 10 node fit.mjs` です。両モデルのデータから腕と脚の姿勢を計算し、左右の手首が目標に届くこと、握る位置がハンドルの円周上にあること、足首が床上にあることを確認します。

## 素材

救急車の形状と[文字の原画](marking.py)はこのディレクトリで生成します。車両に外部モデルやフォントを使っていません。確認用の空と路面には取得済みの Poly Haven の CC0 素材 [Kloofendal 48d Partly Cloudy](../town3d/LICENSES.md)（Greg Zaal）と [Asphalt 02](../cars3d/LICENSES.md)（Rob Tuytel）を使用しました。比較車は既存の [van](../cars3d/README.md) と [patrol](../highway3d/README.md)、市街地は [jam3d の交差点](../jam3d/LICENSES.md) です。これらの背景と比較車は救急車の GLB に含まれません。
