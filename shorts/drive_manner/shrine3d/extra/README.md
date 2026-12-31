# DM-023 v3　初詣の追加小物と出張先

[確認画像 8カット](out/overview.jpg)　／　[追加 GLB](out/extra.glb)　／　[既存の舞台](../README.md)

単位は m、上が +Y。下表は初期状態の World 座標 (X, Y, Z) です。既存の舞台と同じ scene に等倍、回転なしで追加します。各物の正面は +Z です。

| 名前 | 原点 | 配置・寸法 |
|---|---|---|
| Offering | (12.6, 0, −12.5) | 人の足元。人は −Z 向き。賽銭箱は幅1.50、中心線は Z=−13.48。箱の奥端 Z=−13.8315 と階段手前 Z=−13.95 の間は約11.8 cm。 |
| Bell | (12.6, 3.36, −12.91) | 鈴のつり元。Offering の子。 |
| Rope | (12.6, 2.615, −12.91) | 綱のつり元。Bell の子。太さ約14 cm。静止時の両手の目安は中心線上の Y=1.31 と 1.44。房の下端は Y≈0.746。 |
| Lock | (0, 0, 11) | 閉めた門の中央。鎖は左右の縦木を囲み、外側の南京錠は高さ約14 cm。鍵穴の中心は (0, 0.764, 11.166)。 |
| StationSign | (8.58, 0, 14.3) | 鳥居脇の石だたみ。柱の真下が原点。高さ2.002、板の中心 Y=1.664。両面とも「駅 徒歩3分」で矢印は +X 方向。 |
| Trip | (600, 0, 0) | 神主の足元。人は +Z 向き。幅16、奥行き約8.4。ホームは Z=−2.29〜2.58、黄色い点字ブロックの中心は Z=−1.61。 |
| KeyBox | (0, 0, 0) | 底の中央。幅0.436、高さ0.35、取っ手込みの奥行き0.409。置き場所に合わせて移動。確認画像の台は撮影用。 |

## Three.js での切り替え

`extra/` からの相対パスです。照明とカメラは呼び出し側で用意します。初期状態では5点とも表示されます。元の舞台と追加分それぞれに World があるので、追加分は返り値の `get` で選びます。

```js
import { createSet } from '../stage.mjs'
import { createExtra } from './extra.mjs'

const stage = await createSet()
const { root, get } = await createExtra()
scene.add(stage.root, root)

function shot(mode, gate = mode === 'Open' ? 1 : 0) {
  const shrine = mode === 'Open' || mode === 'Closed'
  stage.root.visible = shrine
  if (shrine) stage.pose({ mode, gate })
  get('Offering').visible = shrine
  get('StationSign').visible = shrine
  get('Lock').visible = mode === 'Closed' && gate === 0
  get('Trip').visible = mode === 'Trip'
  get('KeyBox').visible = mode === 'KeyBox'
}

shot('Open')    // #1〜2
// shot('Closed')   // #19
// shot('KeyBox')   // #21
// shot('Trip')     // #23
```

鎖と錠は1つの固定物です。扉を開くときは先に非表示にします。案内板は `get('StationSign').position.set(x, 0, z)` で移動できます。金庫は `get('KeyBox').position.set(x, tableHeight, z)` で台の上面に合わせます。列車は停車状態、金庫は閉じた状態で固定です。

鈴を回すと綱も追従します。綱だけを揺らすには Rope のみ回します。次の例は t を0〜1の範囲で進め、最後に静止位置へ戻します。手を追従させる場合は回転後に `rope.localToWorld(new THREE.Vector3(0, -1.305, 0))` などで握る点を取得します。

```js
const bell = get('Bell'), rope = get('Rope')
function ring(t) {
  const a = Math.sin(Math.PI * t) ** 2 * Math.sin(4 * Math.PI * t)
  bell.rotation.z = 0.045 * a
  rope.rotation.z = 0.085 * a
}
```

## カメラの目安

| カット | カメラ位置 | 注視点 | 縦画角 |
|---|---|---|---|
| 社殿側から人の顔と参道・鳥居、縦 9:16 | (12.05, 1.61, −13.93) | (12.38, 1.45, −12.5) | 68° |
| 確認画像 02、横 16:10 | (12.05, 1.61, −13.93) | (12.54, 1.51, −12.5) | 44° |
| 鍵穴の寄り、横 16:10 | (0.128, 0.91, 11.81) | (0, 0.816, 11.13) | 30° |
| ホームの人物、+Z 側から | (602.5, 1.53, 4.75) | (600, 1.56, −1.77) | 48° |

社殿側のカメラは箱の少し奥で X を参道の中心からずらし、綱と顔の重なりを減らします。確認画像は人物を置かずに撮影しています。既存の Hall には階段上の小さな鈴・綱・賽銭箱が一体で残り、参道側の斜めからは両方が見えます。Trip はホーム側から撮影する背景で、車両後部は X=592 で切れます。

## 再生成と検査

このフォルダで `python3 -B extra.py` を実行すると `out/extra.glb` を再生成します。bpy、NumPy、Pillow、Noto Sans CJK JP Black、[既存のメッシュ生成](../../town3d/mesh.py) と [CC0 の木・コンクリート素材](../../town3d/LICENSES.md) を使用。親フォルダへの書き込みを避けるため、[exporter.py](../exporter.py) をこのフォルダ内の一時ディレクトリにコピーして実行します。

GLB は 6,038,016 バイト、全ノード合計 158,798 三角形。glTF Validator のエラー・警告は0件。案内板の画像寸法について情報2件。Three.js で既存の shrine.glb と合成し、閉門時の GateL・GateR と Lock、Hall・石灯籠と Offering の三角形が交差しないことも確認しました。
