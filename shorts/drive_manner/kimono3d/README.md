# DM-024　着物で 無理に運転する女

[12カットの確認画像](out/overview.jpg)　／　[小物 GLB](out/props.glb)　／　[事実確認と台本の修正案](../dm024/factcheck_v1.md)

単位は m、座標は (X, Y, Z)、上は +Y。角度はラジアン。既存の神社、車、住宅街、人物は小物 GLB に含めていません。Three.js で `three` と `three/` が解決できる環境を使います。照明とカメラは撮影側で用意します。

## #11〜16　竹垣とワゴン

次は [props.mjs](props.mjs) と同じ階層から読む例です。読み込み済みの車があるときは、その車のルートを `wagon` として渡せます。

```js
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { createSet } from '../shrine3d/stage.mjs'
import { createProps, installFence, installDent, press } from './props.mjs'

const p = await createProps()
const { root, get } = p
const stage = await createSet({ mode: 'Open' })
const url = new URL('../pickup3d/out/wagon_empty.glb', import.meta.url)
const wagon = (await new GLTFLoader().loadAsync(url.href)).scene
scene.add(stage.root, wagon, root)
const fence = installFence(stage, p)
const car = installDent(wagon, p)
wagon.rotation.y = -Math.PI / 2

// #14 の最後の直進だけ。t は 0〜1。衝突音のコマで同時に交換。
function crash(t) {
  wagon.position.set(-16.5 - 2.63*t, 0, .91)
  fence.hit(t >= 1)
  car.hit(t >= 1)
}
crash(1)
```

| 部品 | 座標と向き |
|---|---|
| FenceOK / FenceBroken | 左の竹垣。中心 (−21, 0, 0.91)、Z=−0.69〜2.51 の幅3.2。広場側が +X。向きは形に反映済み。追加の回転は不要。 |
| wagon_empty | 衝突後の基準位置 (−19.13, 0, 0.91)、Y回転 −π/2。車の前が −X。左右の白いひもの間。 |
| Dent | 車の原点 (0, 0, 0) と同じ。車の +Z 側の上下グリルの間を交換。板は架空の「〇〇 500 / 00-24」。 |
| LoosePlate | 車基準 (−0.108, 0.479, 1.969) が残ったねじ。傾きは形に反映済み。揺らすなら Z 回転を ±0.04 程度。 |
| Smoke | 車基準 (0.09, 0.917, 1.77)。Wisp1〜3 の半透明の白い板。火はありません。 |

`createProps()` は最初すべての小物を隠します。`installFence` は神社の `Fence` から対象の縦竹24本、支柱2本とその頭を除き、長い横木3本の両側を残します。切り口を同じ太さの横木でつなぎ、最初は `FenceOK` だけを表示します。衝突後は折れた竹とタイヤが乗る枠の奥の白いひも1本も隠します。駐車場の奥（−Z側）には別のロープがあるので、左の枠を選びました。

`installDent` は車の子に Dent と Smoke を移します。衝突時に `Frame` の塗装面の該当部分と `Nose` の白板を隠します。Dent だけ重ねると元の塗装面がへこみをふさぐので、必ずこの処理を通します。`get` は親を変えた後も使えます。両方とも取り付けは1回。巻き戻しは `fence.hit(false)` と `car.hit(false)`、取り外しはそれぞれ `.remove()`。元ファイルには書き込みません。

湯気を動かす場合は `car.hit` の後で、経過秒数に応じて次のようにします。

```js
function mist(seconds) {
  get('Smoke').visible = seconds < 2.5
  for (let i = 0; i < 3; i++) {
    const w = get('Wisp'+(i+1))
    w.position.y = .014 * Math.sin(4*seconds+i)
    w.scale.y = .94 + .11 * Math.sin(5*seconds+i)
  }
}
```

## #4、9、12、13　足もとの大写し

`scene.add(p.root)` 済みの状態で使います。床の基準は (600, 0, 0)。座席から −Z を見ると画面右が +X。右ハンドルのAT車を想定した撮影用の寸法で、左端の斜めの台は足置きです。

| 名前 | 踏む面の中心（初期値） | 幅 × 高さ | 回転軸 |
|---|---|---|---|
| Brake | (599.956, 0.134, −0.021) | 0.112 × 0.063 | (599.956, 0.344, −0.161) |
| Accelerator | (600.096, 0.119, −0.057) | 0.052 × 0.119 | (600.096, 0.344, −0.161) |

```js
press(p, 'Accelerator', 0)    // #9　右足をのせる
press(p, 'Accelerator', .5)   // #13　途中
press(p, 'Accelerator', 1)    // 踏み込み
// 足だけを戻して、ペダルだけ見せる
press(p, 'Accelerator', 0)
get('Foot').visible = false
```

`press` は毎コマ 0〜1 を渡し、使わない側を戻します。ブレーキの見本は `press(p, 'Brake', t)`。ペダルだけなら `get('Accelerator').rotation.x = .175*t`、ブレーキは `.21*t`。Foot は独立した右足で、原点は草履のかかと後端、つま先は −Z。単独の立ち姿は `get('Foot').position.set(600,0,0)`、回転ゼロ、Foot だけ表示。Hem はすそで、足基準 (0, 0.153, −0.05)。#9 でずらす場合は毎回 `press` の後に足の X を右へ 0.02 程度動かせます。

#13 のカメラ例は (599.845, 0.166, 0.378) から (600.022, 0.116, −0.047) に縦38度。接点の横からは (600.301, 0.147, 0.133) から (600.044, 0.095, −0.058) に縦54度。near は 0.004。確認画像は横縦比1.6です。

## #1〜6　住宅街

[既存の道](../pickup3d/out/pickup.glb) を等倍、回転なしで置き、`get('Kadomatsu').visible = get('Shimekazari').visible = true`。門松の底は (−4.94, 0.115, 0.03)、しめ飾りの輪の中心は (−5.36, 1.283, −1.39)。どちらも West0 の前で、Y 回転 +π/2、正面は車道側の +X。GLB を直接開いたときはこの回転を加え、床下の FenceBroken を Y=0 に戻して FenceOK と片方だけ表示します。

## 再生成と確認

このフォルダで以下を実行します。Blender bpy 5.3.1、NumPy、Pillow、Noto Sans CJK、Node、Playwright と既存の Three.js を使用します。

```sh
python3 -B props.py
python3 -B overview.py
```

[形状](props.py) は [town3d のメッシュ関数](../town3d/mesh.py)、神社と共通の [CC0 の木目](../town3d/LICENSES.md)、ワゴンの塗装面の一部を使用。[書き出し](exporter.py) は shrine3d 版をこのフォルダ用に調整しました。[確認用の描画](views.mjs) は両ペダルを各21段階で動かし、かかとの床面とペダルの踏み面が草履の底に接することを検査します。

竹垣とバンパーは衝突前後の二状態です。竹が飛ぶ途中の動き、布の物理演算は入っていません。湯気は薄い板なので、真横や真上からの撮影では細く見えます。既存の車と神社のメッシュ構成に合わせた差し替えです。
