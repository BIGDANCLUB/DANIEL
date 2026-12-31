# DM-024　初詣の姫野キララ

[振袖のVRM](out/kirara_kimono_v1.vrm)　／　[全身と顔](out/sheet.jpg)　／　[ポーズと運転席](out/poses.jpg)　／　[台本](../../dm024/script_v1.md)

29歳の姫野キララ。元の[キララ](../galmom/README.md)の顔・目元・口・ピアス・手とネイル・スマホを残し、金髪の結い目を大きく盛って花と下がり飾りを付けました。振袖の牡丹・蝶・梅、帯の菱模様は [brocade.py](brocade.py) で描いています。旧衣装、スニーカー、サングラスは外しました。[元の利用設定](../galmom/LICENSES.md)を引き継ぎます。

## 舞台に置く

既存の舞台と共通の import map で `three`、`three/`、`@pixiv/three-vrm` を解決し、HTTP で読み込みます。単位は m、正面は +Z、上は +Y です。以下のパスは drive_manner 直下のモジュールからの例です。

```js
import { kimonoKirara } from './cpp_avatar/kimono_kirara/kimono.mjs'

const k = await kimonoKirara()
scene.add(k.actor)
k.pose('selfie', { happy: 0.9, lookRight: 0.4 })

// カット24。u は 0〜1
function lastCut(u) {
  k.blend('raise', 'fold', u, { rant: 1 - u, sad: u, angry: 0.2, lookRight: 0.7 * u })
}
```

| 姿勢 | 内容 |
| --- | --- |
| `stand` | 立つ。初期姿勢 |
| `hips` | 両手を腰の帯に当てる |
| `fold` | 腕を組み、顔を横にそむける |
| `selfie` | 右手にスマホを持ち上げる。表情の `phone: 0` で端末を隠せる |
| `point` | 右手の人さし指で指す |
| `raise` | 両手を上げる。叫びは `{ rant: 1 }` |
| `walk` | 小またの途中の静止姿勢 |
| `drive` | ワゴン運転席、ハンドル直進 |
| `lean` | 同じ握りで前かがみ |

`pose(key, face = {})`、`blend(from, to, u, face = {})` は毎フレーム骨と表情を設定し直します。表情は 0〜1 で、`happy angry sad surprised relaxed rant`、`aa ih ou ee oh`、`blink blinkLeft blinkRight`、`lookLeft lookRight lookUp lookDown`、`phone` の19種類です。怒りと母音を重ねるときは口が開きすぎないように各値を下げます。`k.vrm` は three-vrm 本体、`k.bone('head')` などは生の骨です。個別の演技を足した後に `k.refit()` で袖と裾を更新できます。

## 運転席

```js
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { wagonRig } from './wagon3d/rig.mjs'

const wagon = (await new GLTFLoader().loadAsync(
  new URL('./pickup3d/out/wagon_empty.glb', import.meta.url).href
)).scene
scene.add(wagon)
const rig = wagonRig(wagon)
rig.car.add(k.actor)
k.actor.position.set(0, 0, 0)
k.actor.rotation.set(0, 0, 0)
rig.steeringWheel(0)
k.pose('drive', { happy: 0.7 })

function leanForward(u) {
  k.blend('drive', 'lean', u, { angry: 0.8, aa: 0.38 })
}
```

既存のワゴンがあれば `rig.car.add(k.actor)` 以降だけ使えます。必ず先に `Car` の直下に置きます。腰位置は [seats.json](../../wagon3d/out/seats.json) の `driver_hip` と同じ `[-0.361, 0.726, 0.115]` です。[galmomPlayer](../galmom/player.mjs) の `Drive` の0秒から姿勢を取り、前傾中は両手首の位置と向きを保つように肘を解き直します。車内では帯結びと後頭部をシートに沿わせ、肩・腰ベルトを表示します。舞台側にベルトがある場合は `await kimonoKirara({ belt: false })` を使います。車外で着座させると、帯と髪は押される前の形で見られます。

## 小またの歩行

```js
// 時刻、歩き始め、移動距離、速さ、表情。歩幅の指定は 0.34 m。
function approach(t) {
  const p = k.walk(t, 0, 2.04, 0.82, { happy: 0.45 })
  k.actor.position.z = p.d
}
```

`walk` は [gait.mjs](../../omairi3d/gait.mjs) の `plan` と `legs` を呼び、振袖用に腕の振りと足の上げ幅を抑えます。進行方向への移動は舞台側が行います。すでに歩行を管理している場合は、次の順で布まで更新します。

```js
import { plan, legs } from './omairi3d/gait.mjs'
k.pose('stand')
const gait = legs(k.actor, k.bone)
function step(t) {
  const p = plan(t, 0, 2.04, 0.82, 0.34)
  k.actor.position.z = p.d
  k.pose('stand')
  gait.step(p)
  k.refit()
}
```

## 再生成と確認

このフォルダで `make` を実行します。`make model` は VRM の生成、`make sheets` は順次描画・一覧とサムネイルの作成、`make verify` は検査、`make clean` は作業用の work/ の削除です。Python 3、NumPy、Pillow、jsonschema、referencing、Noto Sans CJK、Node.js、Playwright と Chromium、既存の ../staff/.cache/ を使います。[shrine](../shrine/) の fabric.py と model.py の曲面・出力処理を共用します。

- [verify.py](verify.py) で VRM スキーマ、52本の骨、逆バインド行列、重み、表情の結び付け、元から残した顔・手などの頂点属性、glTF Validator を確認します。
- [check.mjs](check.mjs) は three-vrm で読み、変形後の三角形を比較します。カット24の両手上げから腕組みまでを61時点で調べます。9姿勢で手と衣装、裾と足袋・草履・すね、たもとと帯・裾などを検査します。運転は通常・前傾と中間7点で車内・ハンドル周辺を、歩行は 2.04 m を 0.82 m/s で進む標準歩行と振袖用歩行の各85時点を調べます。全19表情のモーフ反映も確認します。
- 布は [drape.mjs](drape.mjs) と [seat.mjs](seat.mjs) で姿勢に合わせて変形します。汎用ビューアーでの初期姿勢は T ポーズです。専用補正には kimono.mjs が必要です。腕組みの袖の付け根と膝上で柄が伸び、運転席では後ろ髪と帯結びが薄くなります。任意の骨操作、全姿勢間の中間フレーム、ベルトや小物を含む全パーツ相互の衝突は検査対象外です。
