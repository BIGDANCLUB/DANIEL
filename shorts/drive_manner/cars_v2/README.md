# 車の v2

元の GLB の読み込み先だけを次のファイルに替えても、これまでの操作が使える。黒いミニバンと同じ街の映りこみやタイヤの接地影を使うときは、下の `loadCar` か `applyCarLook` を使う。

| 読み込み名 | 元のファイル | 新しい GLB | 前後の番号 | 本番と比較 | 両方に塗装 |
| --- | --- | --- | --- | --- | --- |
| `wagon` | `wagon3d/out/galmom_wagon.glb` | [ワゴン](out/wagon_v2.glb) | 白・い 56-78 | [比較](out/review/wagon.jpg) | [比較](out/review/wagon-look.jpg) |
| `wagon_empty` | `pickup3d/out/wagon_empty.glb` | [空席のワゴン](out/wagon_empty_v2.glb) | 白・い 56-78 | [比較](out/review/wagon_empty.jpg) | [比較](out/review/wagon_empty-look.jpg) |
| `sedan` | `merge3d/out/luxury_sedan.glb` | [セダン](out/sedan_v2.glb) | 白・う 24-68 | [比較](out/review/sedan.jpg) | [比較](out/review/sedan-look.jpg) |
| `kei_mint` | `cars3d/out/kei_mint.glb` | [ミントの軽](out/kei_mint_v2.glb) | 黄・え 31-45 | [比較](out/review/kei_mint.jpg) | [比較](out/review/kei_mint-look.jpg) |
| `kei_yellow` | `cars3d/out/kei_yellow.glb` | [黄色の軽](out/kei_yellow_v2.glb) | 黄・お 70-12 | [比較](out/review/kei_yellow.jpg) | [比較](out/review/kei_yellow-look.jpg) |

各画像は上から斜め前、真横、斜め後ろ、前の大写し。左が元の車、右が v2。「本番と比較」は左に従来の `finish`、右に `finish` と `applyCarLook` を適用。「両方に塗装」は左にも同じ `applyCarLook` を適用した。右の絵は共通。車ごとに同じカメラと車体下の影を使い、光源、床、露出は `quality/board.mjs` の `look()` にそろえた。個別の場面で加える着色や窓の変更は含まない。

## 場面に入れる

**読み込み → finish → applyCarLook → lamps または wagonRig** の順にする。先にライト用に材質を分けると、その部分に塗装がかからない。

`drive_manner` 直下の各場面からは、[load.mjs](load.mjs) で読み込み、仕上げ、塗装、車体下とタイヤ直下の影までをまとめられる。返り値は Three.js のルートオブジェクト。既存の黒いミニバンは `van` で読める。

```js
import { loadCar } from '../cars_v2/load.mjs'
import { controls } from '../cars3d/rig.js'
import { lamps } from '../merge3d/lights.mjs'
import { wagonRig } from '../wagon3d/rig.mjs'

const sedan = await loadCar('sedan', { color: 0x090b10 })
const drive = controls(sedan)
const lights = lamps(sedan, 'sedan')
scene.add(sedan)

const wagon = await loadCar('wagon_empty')
const rig = wagonRig(wagon)
rig.window(0.5)
rig.lights({ seconds: 0, brake: true })
scene.add(wagon)
```

- 軽は `lamps(root, 'kei')`、ミニバンは `lamps(root, 'van')`。ワゴン2台は `wagonRig(root)` が窓、助手席のドア、点灯も扱う。へこみは元と同じ `installDent(wagon, props)` を使う。
- `color` を省くと元の色。指定するとセダンの Body と Paint、ワゴンとミニバンの屋根もそろう。軽の白い屋根とホイールは `roof` で別に指定できる。`contact: 0` で追加の影を両方省ける。既存の場面の影と重ねない。
- すでに読み込みと接地影がある場面では、下のように既存の処理に1回だけ追加する。運転者や小物を車に付ける前に呼ぶ。ワゴン2台の札、チャイルドシート、乗車版の子どもや空席版のベルトはそれぞれ元の GLB に含まれる。

```js
import { loadModel, finish } from '../highway3d/studio.mjs'
import { applyCarLook } from '../cars_v2/paint.mjs'
import { lamps } from '../merge3d/lights.mjs'

const root = finish((await loadModel('../cars_v2/out/kei_mint_v2.glb')).scene)
await applyCarLook(root)
const lights = lamps(root, 'kei')
```

## 5台の再生成と確認

`cars_v2` から順に実行する。生成対象はこの5台だけ。末尾に `sedan` などの読み込み名を並べると対象を絞れる。元のモデル、黒いミニバン、[街の画像](out/avenue.jpg)、[paint.mjs](paint.mjs) はそのまま使う。

```sh
python -B fleet.py
python -B check_fleet.py
node validate_fleet.cjs
node fleet.cjs test
node fleet.cjs review
```

- [panels.py](panels.py) は側面の丸み、窓のゴム、取っ手、給油口を調整。[optics.py](optics.py) は反射板、丸いレンズと光の線を元の部品に加える。[fleet.py](fleet.py) は前後の文字、塗装の粒、タイヤの刻印、溝の陰、ブレーキ円板の削り跡を入れる。元の溝の深さとタイヤ径を維持した。
- 初回の大写しでワゴンのライトの角に下地が見えたため、縁に合わせてカバーと下地を丸めた。セダンはバンパーと側面の反射をつなぎ、ホイールの重なりも調整。次の真横の絵で柱の先が見えたため、白い屋根の縁を巻き込み、後ろの柱も覆った。
- 5台とも外寸、原点、全ノード、親子関係、付加情報、材質名と順番、窓や座席を元と照合。前輪は直進と左右15度、25度、後輪は直進で車体との食い込みを近似検査した。glTF Validator のエラーと警告は各0件。
- ブラウザで元の車、GLB だけ交換した車、`loadCar` で色を変えた車のドア、操舵、車輪の回転、左右の合図、ハザード、ブレーキを比較。ワゴンは窓、助手席のドア、前照灯、へこみの表示と復元も確認した。各話の全カットの再生はしていない。
- 寄るとフェンダーの縁で反射の線がまだ曲がる。タイヤの文字は明暗で厚みを表したので、遠景では読みにくい。形を整えた部分の焼き込み済みの陰は元のまま。

---

# 金森の黒いミニバン v2

[車体 GLB](out/van_v2.glb) は 18,192,524 バイト。4輪を含めた三角形数は 623,297 から 628,225 に増えた。前後とも地名なしの「あ 12-34」。DM-021 の係員の画面と数字をそろえた。

## 目で比べる

左が v1、右が v2。同じ画角、車の向き、地面、太陽、露出で、1台ずつ描いた。照明は `highway3d/studio.mjs` の `daylight`。次の5枚では右の車の材質だけに [自作の街並み](out/avenue.jpg) を使った。

[斜め前](out/review/front.jpg) ／ [真横](out/review/side.jpg) ／ [斜め後ろ](out/review/rear.jpg) ／ [グリル](out/review/grille.jpg) ／ [ホイール](out/review/wheel.jpg)

| fumi3d の出口で確認したもの | GLB の交換だけ | 交換後に共通の材質を適用 |
| --- | --- | --- |
| 街の中の車 | [外観](out/review/fumi3d.jpg) | [外観](out/review/fumi3d-look.jpg) |
| 前のガラス越しに見る金森とベルト | [運転席](out/review/driver.jpg) | [運転席](out/review/driver-look.jpg) |

fumi3d の第27カットの演技を使い、比較用にカメラを車の外に置いた。両側とも本番の `hero()` が指定する前ガラスの不透明度 0.215 と横窓の 0.26 を維持。運転席側の開いた窓も元の場面どおり。

## 使い方

既存の場面では `../cars3d/out/van.glb` の読み込み先を `../cars_v2/out/van_v2.glb` に替えれば動く。GLB に形状、ナンバー、塗装の粒、クリア層、ガラス、タイヤの文字を収録。ファイル交換だけのときは場面側の環境光が映る。元の車や場面のファイルは変更していない。

街並みとタイヤ直下の影も使う場合は、車だけを読み込んだ時点で一度 `applyCarLook` を呼ぶ。下は cars_v2 からの相対パス。

```js
import { finish, loadModel } from '../highway3d/studio.mjs'
import { controls } from '../cars3d/rig.js'
import { lamps } from '../merge3d/lights.mjs'
import { applyCarLook } from './paint.mjs'

const root = finish((await loadModel('../cars_v2/out/van_v2.glb')).scene)
await applyCarLook(root, { color: 0x0d1119, roof: 0x0d1119, flake: 1 })
const drive = controls(root)
const lights = lamps(root, 'van')
```

- 車の原点は地面の中央。単位は m、上が +Y、前が +Z、運転席側が −X。ミラーを含む幅 2.342119、高さ 1.962360、全長 5.043910。腰の基準点は `[-0.438, 0.759, 0.175]`、ハンドル中心は `[-0.438, 1.114882, 0.660294]`。
- `color` と `roof` は省略時に元の色を維持。屋根が別色の軽にも使える。`flake` は 0 で粒なし、1 で標準、最大 2。車体に固定した模様で金属度と粗さを変え、遠景ではミップマップで平均する。
- `glass: { Windshield: 0.215, Glass: 0.26, Privacy: 0.92 }` のように不透明度を指定できる。省略すると場面や GLB の値を引き継ぐ。
- `intensity` で反射の強さ、`rotation` で向き（Y軸まわり、ラジアン）を調整。標準は 1 と 0.38。建物、街路樹、路面と白線を描いた 2048 × 1024 の JPEG を共有する。反射は視点と面の向きで変わる。車が直進しても近くの人や看板が窓を横切るようには映らない。`environment` に場面の環境テクスチャを渡せる。sa3d では後から場面側の反射設定が優先される。
- `contact` はタイヤ直下の影の濃さ。平らな路面用に車輪中心から4か所をまとめて1メッシュで追加する。場面側に十分な影がある場合や坂道では 0 にする。
- `lamps()` がすでに点灯用に分けた材質の配列には触れない。街の比較では `hero()` の後に適用したため、点灯中の材質は場面側のものを維持している。

## 材質の対応表

| 用途 | GLB の名前 | 扱い |
| --- | --- | --- |
| 塗装 | Body, Paint, Roof | クリア層と粒。屋根は反射を控えめにする |
| ガラス | Windshield, Glass, Privacy | 前、横、後席で色と反射を分ける |
| 金属 | Chrome, Bright edge, Black nickel, Machine, Shadow chrome, Mirror, Rotor | 磨いた辺、暗い格子、削り出した面、鏡、ブレーキ円板の粗さを分ける |
| 樹脂とゴム | Piano, Graphite, Seal, Rubber, Sidewall, Tread | 光沢のある柱、樹脂、窓枠、タイヤで反射を変える |
| ライト | Lamp shell, Lens, Optical glass, Projector, Crystal, Garnet, Ruby | 外のカバー、反射板、内部のレンズ、後部の色ガラスを分ける |
| 番号と発光 | Plate, LED, Ribbon, TailLED | GLB 内の絵と光を使用。ウインカー、ブレーキは従来の制御を使用 |
| そのほか | Well, Void, Satin, Plinth, Liner, Trim, Hide, Fascia, Thread, Fabric, Tick, Indicator, LCD | 既存の材質と陰を維持 |

## 再生成と検査

このフォルダで順に実行する。Python 3、NumPy、Pillow、Noto Sans CJK Bold と DejaVu Sans Bold、Node.js、Playwright の Chromium を使用。three.js 0.180 と three-vrm は `../cpp_avatar/staff/.cache/node_modules`、glTF Validator は `../cpp_avatar/.cache/view/node_modules` から読む。既存の車、人物、街、昼の HDR が必要。

```sh
python -B build.py
python -B check.py
node validate.cjs
node review.cjs smoke
node review.cjs materials
node review.cjs
node review.cjs street
WIDTH=800 node review.cjs motion
```

`build.py` が元の GLB を読み、`form.py` が cars3d の断面から外板と縁を作り直す。元の頂点順を確かめて、焼き込まれた陰を引き継ぐ。`details.py` は塗装、タイヤ、ライトを加工。6個のレンズと上の光る線を既存の部品に足し、点滅用の高さの境界を維持した。形が変わった所の陰は再計算していない。

- 全35ノードの名前、階層、座標、回転、付加情報、材質の順、車内と窓の形、外寸を比較。前輪を左右15度と25度、直進時は4輪とも近似検査して食い込みは0。glTF Validator はエラー0、警告0。
- 外観を描く前にドアを62度開き、前輪、車輪の回転、ハンドル、左右の合図、ハザードとブレーキの切り替えを v1 と比較する。
- `smoke` は Playwright 内だけで van.glb の要求を v2 に向け、sa3d、gas3d、evac3d、omairi3d、fumi3d の舞台を順に読み込む。人物なしで各3時点を検査。人物を含む描画は fumi3d で確認した。
- `materials` はワゴン、セダン、黄色の軽、v2 にメモリ上で材質を適用し、塗装の粒、窓、レンズが選ばれ、複製元の色が変わらないことを調べる。新しい5台の確認手順は冒頭に記載。

## 見比べて直した所

1. 初版は路面が明るく、黒い車が銀色に見えた。白線の反射を抑え、前後の番号の左右反転を修正。
2. 側面が暗く、後席の窓に水平の縞が出た。建物の窓の間隔と反射の向きを変え、ドア下部に薄く光が残るようにした。
3. ライトの中が線に見えた。反射板、丸い発光部、上の細い光を追加。タイヤの下の影も狭い範囲で濃くした。
4. 低い視点でボンネットが白くなり、バンパー下のメッキがまだらに見えた。空の明るさを抑え、重なっていた飾りを 1.4〜2.2 mm 前に出した。フェンダー周辺は斜めから近づくと反射の曲がりがまだ強い。タイヤの文字は明暗で浮き出して見せている。

## 1コマの時間と動き

| 800 × 472、10コマの中央値 | 1コマ | v1 比 |
| --- | ---: | ---: |
| v1 | 1,644 ms | 1.00 |
| v2 ＋ applyCarLook | 1,749 ms | 1.06 |

Chromium のソフトウェア描画（Mesa llvmpipe、3スレッド）で車1台と地面を描いた。影は 1536 × 1536。両方とも初回の読み込みと準備描画を除外し、同じカメラ位置で描く順番を交互に入れ替えた。描画開始から 1 ピクセルを読み戻すまでの時間。JPEG 保存や街と人物は含まない。共有環境での測定なので実機の速度は変わる。

[動きを抜き出した4枚](out/review/motion.jpg) ／ [全10コマの測定値](out/review/timing.json)

カメラを1コマあたり約0.52度ずつ動かした。ドア中央の範囲で、隣り合うコマの画素の明るさの差は平均 0.50〜0.65（0〜255の値）。この範囲では反射が急に明滅する様子は見られなかった。遠くから見たグリルの細いメッキなど、全角度でのちらつきは未確認。
