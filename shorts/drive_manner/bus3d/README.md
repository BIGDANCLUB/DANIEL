# DM-022 渋滞の列に入る路線バス

[bus.glb](out/bus.glb) は白地に緑の帯を巻いた架空の中型バス。正面と左側に「ひなた町 経由 駅前」、前後に「か 13-57」を表示する。車名、社名、ロゴは入れていない。乗客5人と運転者1人、座席、手すり、つり革、行先や番号の画像は GLB に含まれる。

[確認画像](out/review.jpg) の上段は左から斜め前、扉側の真横。下段は斜め後ろ、正面の大写し。4枚とも共通の昼光と `applyCarLook` を適用した。

## 渋滞の列に置く

`drive_manner` の各場面のディレクトリから使う例。`loadCar` の登録対象外なので、GLB のパスを直接指定する。

```js
import { finish, loadModel } from '../highway3d/studio.mjs'
import { applyCarLook } from '../cars_v2/paint.mjs'
import { chassisShadow } from '../cars_v2/load.mjs'
import { controls } from '../cars3d/rig.js'
import { lamps } from '../merge3d/lights.mjs'

const bus = finish((await loadModel('../bus3d/out/bus.glb')).scene)
await applyCarLook(bus, { color: 0xf4f5ed })
chassisShadow(bus)
const drive = controls(bus)
const lights = lamps(bus, 'bus')
scene.add(bus)

bus.position.set(0, 0, 0)
drive.turn(0)
drive.travel(0)
lights.set({ brake: true, signal: 'off' })
```

- 単位は m。前が +Z、上が +Y、運転席が −X、乗降口が +X。原点は車体中心の真下の地面。直進時の外寸はバンパー間 9.00、ミラー込み幅 2.30、屋上の空調機込み高さ 2.95。前後端は原点からそれぞれ 4.50。
- `color` で白い外板、`roof` で屋根の色が変わる。引数を省略すると元の白。緑の帯の `Jade` と `Leaf` は固定。路面に接地影がある場合は `chassisShadow` を省き、`applyCarLook` に `contact: 0` を渡す。
- `bus.getObjectByName('Car').userData.wheels` に中心、半径 0.415、操舵と回転のノード名を収録。前軸 Z は 2.32、後軸は −2.27。移動に合わせて `drive.travel(累積走行距離)` を呼ぶ。車体の位置は場面側で更新する。前輪の `drive.turn(右角, 左角)` とハンドルの `drive.steeringWheel(角度)` はラジアン指定。
- 後部レンズの材質は `Brake`、`Turn_L`、`Turn_R`。共通の `lamps` が操作する発光部は `Fascia` 内の `Brake strip` と `Indicator`。塗装後に一度だけ `lamps` を呼ぶ。合図は毎フレーム `lights.set({ brake: true, signal: 'left', phase: seconds })` のように秒を渡す。`right`、`both`、`off` にも対応。

## 再生成と確認

このディレクトリで実行。Python 3.13、bpy 5.3.1、NumPy、Pillow、Noto Sans CJK Bold、g++ と OpenMP を使用。`bus.py` は `../cars3d/mesh.py` の曲面と `shade.py` の陰の計算を使い、Blender で階層とメッシュを組んで書き出す。陰の計算用の共有ライブラリはこのディレクトリ内で一時的に作る。

```sh
python -B bus.py
node review.cjs check
node review.cjs
```

- 確認には Node.js、Playwright の Chromium、既存の `cpp_avatar` 配下の Three.js と glTF Validator、`cars_v2/out/avenue.jpg`、`town3d/out/day.hdr` を使う。`check` は描画を省き、通常実行は同じ検査後に1枚ずつ描いて4枚を合成する。`node review.cjs detail` は制動灯と左合図、車内、前輪、俯瞰の拡大確認を `.work/` に出す。
- 出力は 5,444,848 バイト。glTF Validator のエラーと警告はともに0件。ブラウザで外寸、外板の色替え、前輪操舵、4輪の回転、ブレーキと左右の合図を確認。生成時には直進と前輪の左右15度・25度で、車体や人の頂点がタイヤを近似した円筒に入らないかを調べる。
- 拡大して、番号を隠していたバンパーと行先表示にかかる屋根を修正。次に窓の隅、泥よけ、扉や空調機の面の重なりを直し、最後に車輪上の足元、後席の配置と補助灯の位置を調整した。

## 残る粗

- 乗降用の前扉・中扉は閉じた状態で固定。`controls().door` が動かすのは運転席脇の小さな仕切り。人物は固定ポーズで、ハンドルを回しても手は追従しない。乗客は `Passenger_1` ～ `Passenger_5`、運転者は `Driver`。
- 車外から見るカット向け。顔や手、座席の裏、足元は簡略化してあり、寄ると車輪上の外板の継ぎ目で明るさに差が出る。ミラーや窓の映り込みは共通の環境画像を使う。DM-022 の本番カメラでの再生は未確認。
