# DM-025　雪を乗せて 走る男

[現行の台本 v2](../dm025/script_v2.md)　｜　[駐車場](out/review/lot.jpg)　[顔の穴](out/review/hole.jpg)　[走行](out/review/road.jpg)　[赤信号](out/review/stop.jpg)　[ワイパー](out/review/slide.jpg)　[雪の枝](out/review/tree.jpg)

| ファイル | バイト | 三角形（配置数込み） | 内容 |
| --- | ---: | ---: | --- |
| [town.glb](out/town.glb) | 21,635,864 | 1,157,030 | 駐車場、本線、十字路、退避場所、信号4組、枝の雪。繰り返し配置を除くと528,808三角形 |
| [vansnow.glb](out/vansnow.glb) | 3,980,036 | 81,454 | [金森のミニバン](../cars_v2/out/van_v2.glb)用。雪の膜、屋根の雪、残雪、ワイパー、頭と肩の雪 |
| [compactsnow.glb](out/compactsnow.glb) | 862,536 | 21,408 | [水無瀬の小型車](../exit3d/out/mob2_compact.glb)用。屋根の雪 |
| [props.glb](out/props.glb) | 908,212 | 26,994 | ブラシ、飛ぶ雪3個、地面の雪山 |

単位は m、上は +Y。表の位置は読み込んだ GLB シーンの (X, Y, Z)。親のある節は three.js の `getWorldPosition()` で読む。町全体を動かすときは建物の複製も含む `gltf.scene` を使う。車体、人物、光源、カメラ、動作クリップは別。店名と集合住宅名はこの舞台用に作った。

作画と下のカット番号は依頼時の `script_v1.md` に合わせた。作業中に台本が v2 に替わったので、変更点の扱いを[別記](#台本-v2-での使い分け)した。

## 通りと車の配置

車の原点は地面、前はローカル +Z。駐車中は2台とも Y 回転 0、本線では +π/2。金森の進行方向は +X、左が −Z、右が +Z。反対車線は −π/2。ミニバンはミラーを含む幅2.342、高さ1.962、全長5.044。前端はローカル Z=2.545。

| 節・目印 | 位置と向き |
| --- | --- |
| `Apartment` | 正面 (−86.05, 0, −18.46)、前は +Z。1階の外廊下の床は Y=0.170 |
| `ParkingLot` | X=−94.30〜−77.80、Z=−17.00〜−3.30。路面 Y=0。駐車枠の中心 X は −91.00、−87.70、−84.40、−81.10。幅3.30、奥行5.65。車止め Z=−15.47。中央の出口は X=−86.05、Z=−3.30 |
| #1〜4 | 金森 **(−87.70, 0, −13.60)**、水無瀬 **(−84.40, 0, −13.60)**。2台とも +Z。水無瀬が立つ位置の例は (−85.77, 0, −13.74)、顔は +X |
| `MainRoad` | 本線の作り込みは X=−124〜80 の204 m。中心線 Z=0。各幅3.30、Y=0。本線の金森側は **Z=−1.65**、対向は **Z=+1.65**。歩道は通常、中心から3.30〜6.06、雪面 Y≈0.22 |
| #5〜12 | 走行例 (−58.50, 0, −1.65)。後続は X が小さい側に置く。わだちの中心はおよそ Z=±0.9、±2.4 |
| `Junction` | 十字路中心 (20, 0, 0)。横の道は X=16.70〜23.30、Z=−54.30〜54.30。+Z へは X=21.65、−Z へは X=18.35 |
| #13〜19 | 本線の停止線中心 **X=12.50**、幅0.43、Z=−3.30〜0。横断歩道中心 X=14.79。金森の停止例 **(9.63, 0, −1.65)** なら前端 X=12.175、線の手前まで0.11。対向側の停止線は X=27.50、横の道は Z=±7.50 |
| `PullOff` | 左の退避場所は X=−10.50〜6.50、Z=−7.60〜−3.30。幅4.30、Y=0。端に寄せた雪がある。停止線からは場面を切り替えてつなぐ |
| #20〜26 | 車 **(−2.60, 0, −5.43)**、前は +X。警察官の例 (−0.28, 0, −6.95)。雪かき後の `Pile` は (0.84, 0, −5.34)。水無瀬は Z=−1.65 のまま通過 |
| `SnowTree` と `BranchSnow` | 幹は (−3, 0, −8.40)。枝の雪の原点は (−2, 3.417, −5.99)、**真下は (−2, 0, −5.99)**。親からの位置は (1, 3.417, 2.41)。#27 の金森は (−2.00, 0, −6.96) 付近。雪の端が頭に、中央が屋根に来る |

外観の節は `House0`〜`House5`、`Annex0`、`Annex1`、パン屋・洗濯店・喫茶店・青果店の順に `Shop0`〜`Shop3`。電柱は `Pole`、架線は `Wires`、街路樹は `Tree0`〜`Tree2`、遠景は `Horizon`。繰り返し配置には末尾に `_2` などが付く。

## 信号

各レンズは独立した節と材質。初期は本線が赤、交差側が青。金森から見て左から青・黄・赤。本線正面の黄の中心は (24.438, 5.319, −1.647)。

| 車の進行方向 | 青 | 黄 | 赤 |
| --- | --- | --- | --- |
| +X 金森 | `MainGreen` | `MainYellow` | `MainRed` |
| −X 対向 | `OppositeGreen` | `OppositeYellow` | `OppositeRed` |
| +Z | `EastGreen` | `EastYellow` | `EastRed` |
| −Z | `WestGreen` | `WestYellow` | `WestRed` |

[views.mjs](views.mjs) の `lights(town, 本線, 交差側)` で `'Red'`、`'Yellow'`、`'Green'` を指定。交差側の省略時は赤。単灯なら `town.getObjectByName('MainRed').material.emissiveIntensity` を点灯5、消灯0にする。

## 車の雪と小物

車の雪は車体と同じ原点・同じ向きで重ねる。ミニバンの運転席は −X 側。車の仕上げと塗装を済ませたあとで雪を付ける。**各 GLB は操作用の節を全て表示した状態で収録**。最初に使わない物を隠す。2台に同じ名前の節があるので、検索は各雪のルートから行う。

| 節 | 使い方 |
| --- | --- |
| `RoofSnow` ミニバン | 初期は屋根中央で約38 cm。全モーフが0で屋根の上、`slide` だけ1でガラスとボンネットの上。`thin` だけ1で中央に約6 cm残る |
| `GlassFrost` | 両側の `Screen-1`、`Screen1` のガラスに合わせた膜。穴の中心は車体基準で約 (−0.44, 1.52, 1.30)。裏側と穴の厚みもある |
| `SideSnow` | ボンネット、ミラー、窓の下縁。開閉する前ドア分は子の `DoorSnowR` と `DoorSnowL`。下の `mountSnow` で閉じた `Door_R` と `Door_L` に移す |
| `RoofLeft` | 屋根に残る薄い雪。前へ動き始めてから表示 |
| `SnowWiper` | van_v2 の全35節に独立した前ワイパーはない。雪から出る1本を追加。支点 (−0.66, 1.199, 1.508)、先端の子 `WiperTip` の折れ目は支点から (0.474, 0.855, −0.006) |
| `HeadSnow` | 頭と両肩の雪。首の骨が原点、顔の前が +Z。金森 v2 の `neck` で確認。人物の首に複製して使う |
| `RoofSnow` 小型車 | `thin` で約25 cmから約2 cmへ。#4 で仕上げに全体を隠す |
| `Brush` | 握りが原点。毛先が +Y、刃が −Z 側。長さ1.161、幅0.417。手から毛先まで1.038 |
| `ClumpA`、`ClumpB`、`ClumpC` | 中心が原点。最大幅は順に約19、32、37 cm。飛散、落雪に複製して使う |
| `Pile` | 地面が原点。幅2.53、奥行1.87、地上高0.51。下側を地面に埋めて置く |

### three.js の例

`town`、`van`、`compact`、`snow`、`small`、`props` はそれぞれ読み込んで `finish` を通したシーン。下の関数はこのフォルダを起点に読み込む。

```js
import { mountSnow, slide, lights } from './views.mjs'

const showSnow = mountSnow(van, snow) // ドアを閉じた状態で一度だけ
const part = name => snow.getObjectByName(name)
compact.add(small)
const roof = small.getObjectByName('RoofSnow')
function sweep(t) {
  roof.morphTargetInfluences[roof.morphTargetDictionary.thin] = t
  small.visible = t < 1
}

function brake(t) {
  slide(snow, t)
  part('RoofLeft').visible = t > 0.08
  part('GlassFrost').visible = t < 1
  part('SnowWiper').visible = t >= 1
}

lights(town, 'Red', 'Green')
brake(0)  // 駐車中、走行中
// #12 は 0〜0.04 だけ。#14 で停止してから残りを 1 まで送る
// #15 車内だけ part('RoofSnow').material.emissiveIntensity = 1.33、外へ戻す時は 0
// #16 は経過秒 seconds で小刻みに回す
function shiver(seconds) {
  part('SnowWiper').rotation.z = 0.027 * Math.sin(seconds * 56)
}
function snap(scene) {
  const tip = part('WiperTip')
  scene.attach(tip) // 現在の位置と角度で親から離す。以後は scene 基準
  return tip
}
// #18 は交差側を黄、赤にしてから lights(town, 'Green')
// #26 は showSnow(false) で前ドアに移した分も消す
```

`slide(snow, t)` は3段階。各段の中間に接地を補う形を1つずつ入れた。順序は初期形 → `creepContact` → `creep` → `foldContact` → `fold` → `slideContact` → `slide`。t を0〜1で送ると隣同士を混ぜる。直接操作するときも前の重みを0へ、次を1へ送る。`thin` は独立した雪おろし用で、滑らせるときは0に戻す。途中で止めずに前へ滑らせるとガラスの上下の曲がりに沿う。

```js
// #27。落ち始める前に一度だけ呼ぶ。town は動かさない。
const branch = town.getObjectByName('BranchSnow')
const rest = branch.position.clone()
const cap = part('HeadSnow').clone()
neck.add(cap) // 金森の首の骨
const remnant = part('RoofLeft').clone()
van.add(remnant)
function drop(t) {
  branch.position.copy(rest)
  branch.position.y -= 1.32 * t * t
  branch.visible = t < 1
  cap.visible = remnant.visible = t >= 1
}
drop(0)
```

枝の雪は一体。着地で頭と屋根の別の雪に切り替える。飛び散る分は `props.getObjectByName('ClumpA').clone()` などを足す。小物は原点を共有するため、必要な節だけ取り出す。

## 台本 v2 での使い分け

- #6 は `ClumpB` を後続車の手前の路面で消し、窓にかかる分だけ `ClumpA` を小さく複製する。#11 のパトカーは Z=+1.65、前は −X。
- #17 では `snap` を呼ばず、`WiperTip` を親に残して折れ目で回す。例は `part('WiperTip').rotation.x = -0.65 * t`。#20〜23 は停止位置のままにする。
- #24 から別の駐車場として撮るなら、朝の駐車場の右端 (−81.10, 0, −13.60) で車を +Z 向きに置ける。枝も移す場合は `SnowTree` を (−78.13, 0, −14.20) に置き、Y 回転を −π/2 にする。枝の真下は (−80.54, 0, −13.20)。この場合の金森は (−79.65, 0, −13.20) 付近。#27 は枝の雪を隠しながら、小さくした雪を分けて落とす。この差し替え位置は撮影案で、確認画は v1 の配置。

## おすすめのカメラ

位置と注視点は町基準。画角は縦の度数。確認画は 1080 × 720、縦動画では主役の位置を基準に左右を詰める。

| 画 | カメラ | 注視点 | 画角 |
| --- | --- | --- | ---: |
| #1〜2 となりの2台 | (−91.68, 3.30, −6.07) | (−86.46, 1.22, −13.58) | 34 |
| #3 穴の寄り | (−88.93, 2.37, −9.64) | (−87.77, 1.63, −12.18) | 34 |
| #5 走行 | (−51, 2.46, 1.43) | (−58.45, 1.45, −1.91) | 40 |
| #13 赤と停止線 | (3.61, 4.68, 0.97) | (11.30, 2.03, −1.67) | 48 |
| #14 滑る横顔、停止位置用 | (10.99, 2.18, 2.28) | (9.93, 1.58, −1.65) | 37 |
| #15 車内 | (9.95, 1.472, −1.212) | (11.25, 1.586, −1.30) | 39 |
| #16〜17 ワイパー | (13.87, 2.94, −4.50) | (11.16, 1.48, −1.74) | 35 |
| #26〜28 枝と車 | (4.74, 2.73, −1.47) | (−2.81, 2.29, −5.65) | 43 |

## 再生成と確認

このフォルダで順に実行する。町と車は別々に生成できる。

```sh
python -B town.py
python -B snow.py
python -B check.py
node review.cjs
```

- [town.py](town.py) と [common_snow.py](common_snow.py) は [ramen3d](../ramen3d/street.py) の書き出しをもとに、bpy 5.3.1、NumPy、Pillow、OpenCV、[hoso3d](../hoso3d/common.py)、[town3d](../town3d/mesh.py)、embreex を使用。建材・樹皮・確認用の空は [town3d の CC0 素材](../town3d/LICENSES.md)。表示は Noto Sans CJK JP。路面と雪の粒は手続き生成。信号の構造は [slope3d](../slope3d/junction.py) を参照。テクスチャは GLB 内に収録。
- [snow.py](snow.py) と [fit.py](fit.py) は車の GLB を読み、屋根からボンネットまでの高さを測る。[check.py](check.py) は出力側を読み直し、初期の厚み、滑りの途中、最後のガラスの覆い、枝の位置や小物を検査。ミニバンの中央部で厚みの中央値は37.9 cm。滑り終わりにはガラス全2,450頂点から前上方への線が雪に当たる。
- [review.cjs](review.cjs) は glTF Validator と Playwright の Chromium 1台を使用。4ファイルともエラー・警告は0件。[studio.mjs](../highway3d/studio.mjs) の `finish` と `daylight`、[車の塗装](../cars_v2/paint.mjs) を使用。影2048、太陽は注視点から (−0.76, 1.09, 0.49) × 50、霧は `FogExp2(0xd9e9f7, 0.015)`。確認画像は毎回入れ替える。`node review.cjs fold inside compact kit head` で滑りの途中、車内、小型車、小物、金森 v2 との合わせを確認できる。通常の6枚に戻すには引数なしで実行する。

### 見比べて直した所と残り

1. 初回はモーフが全部1で雪が薄かった。書き出し時の初期値を全て0に固定し、ワイパーを雪の上へ出した。
2. 横から見ると雪の粒が縦に伸びた。ふちに沿ってテクスチャを回し、下端のたれを調整した。
3. 町に入れると道の終わりが見えた。霧の奥まで車道を延ばし、黒い舗装を広げた。駐車場の奥に別棟を追加した。
4. 滑りの途中で車体と雪の底が離れたため、ガラスの上下に頂点を増やし中間形を補った。車内からは膜が暗く、窓のすみの雪が車内に出たので、室内用の明るさを設け、雪の位置を前へ動かした。

中央部の検査点で雪の底は車体に最大約3.3 cm入り、最大約2 cm離れる。端と後ろのアンテナはこの測定の対象外。頭と肩の雪は一体なので、大きく首を振ると肩からずれることがある。金森 v3 との合わせは未確認。建物は外観のみ。退避への移動や落雪の物理計算は収録していない。
