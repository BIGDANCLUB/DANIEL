# DM-004　合流で 入れない男

[確認ページ](out/index.html)　／　[見本を1枚で見る](out/overview.jpg)　／　[合流と追突の動画](out/motion.mp4)　／　[素材の出典](LICENSES.md)

確認ページはそのままブラウザで開けます。動画は縦720×1280、24 fps、14.25秒、無音です。合流、ブレーキ、追突、後続車が空けた間への合流、軽のハザード2回を順に見られます。ページのボタンで再生位置と速さを選べます。へこみの比較は2台を同時に 0、0.5、1 に切り替えます。

[台本 v1](../dm004/script_v1.md) と依頼に合わせて、見本では「合流注意」の標識とお礼の点滅を使いました。加速車線から右へ移るので、軽の合流時は右ウインカーです。[台本 v2](../dm004/script_v2.md) に合わせる時は `createSet({ lettering: false, thanks: false })` で文字のない警戒標識に替え、お礼の点滅を省けます。事故車2台のハザードは残ります。

## 部品と三角形の数

| ファイル | 三角形 | 用途 |
| --- | ---: | --- |
| [merge.glb](out/merge.glb) | 277,137 | 本線2車線、加速車線、路肩、分離帯、対向側、柵、標識、草地と周囲の景色 |
| [driver.glb](out/driver.glb) | 1,940 | 周囲の車に乗せる運転手1人。窓越しの遠目用 |
| [triangle.glb](out/triangle.glb) | 1,968 | 路肩に置く三角表示板。脚の下が Y = 0、赤い面は −Z 向き |
| 新規3点の合計 | **281,045** | [部品別の数と glTF の形式検査](out/stats.json) |

道路と車は分けています。[金森のミニバン](../cars3d/out/van.glb) は623,297、[水無瀬の軽](../cars3d/out/kei_mint.glb) は573,547、[白く塗ったセダン](../highway3d/out/sedan.glb) は63,036三角形です。色、変形、ランプの変更は読み込み後のその車だけに加えます。

[stage.mjs](stage.mjs) で主な5台、周囲の18台、遠景と対向側の71台を置きます。計94台のセットは **3,275,456三角形** です。車体の下の影、傷、窓越しの運転手21人、非表示の三角表示板と標識も数えています。水無瀬、金森、警察官の VRM と発光用のスプライトはこの数に含みません。遠い車には内装を省いた `_far` を使います。

## 画像を選ぶ

| 場面 | 確認画像 |
| --- | --- |
| 合流部 | [上空](out/views/above.jpg)・[真上](out/views/plan.jpg)・[左から近づく車線](out/views/entry.jpg)・[車線の終わり](out/views/taper.jpg) |
| 標識 | [合流注意](out/views/sign.jpg)・[図柄だけ](out/views/pictogram.jpg)・[文字のない全景](out/views/plain.jpg) |
| 横から | [3台の位置](out/views/profile.jpg)・[詰まった車間](out/views/side.jpg)・[接触の横長](out/views/touch.jpg)・[接触の縦長](out/views/contact.jpg) |
| 水無瀬 | [右の窓](out/views/minase.jpg)・[右ミラー](out/views/mirror.jpg)・[水無瀬 v4](out/views/mintDriver.jpg) |
| 金森 | [運転席](out/views/kanamori.jpg)・[金森 v2](out/views/vanDriver.jpg)・[ブレーキの前](out/views/before.jpg)・[点灯](out/views/brake.jpg) |
| ミニバンの前 | [0](out/views/dent0.jpg)・[0.5](out/views/dent50.jpg)・[1](out/views/dent100.jpg)・[正面から見た位置](out/views/front.jpg) |
| セダンの後ろ | [0](out/views/rear0.jpg)・[0.5](out/views/rear50.jpg)・[1](out/views/rear100.jpg) |
| ハザード | [ミニバン](out/views/vanLamps.jpg)・[セダン](out/views/sedanLamps.jpg)・[お礼の1回目](out/views/thanks1.jpg)・[消灯](out/views/off.jpg)・[2回目](out/views/thanks2.jpg) |
| 合流と路肩 | [空いた間](out/views/gap.jpg)・[合流中](out/views/merge.jpg)・[左へ寄せる](out/views/pull.jpg)・[停車](out/views/parked.jpg) |
| 停車後 | [三角表示板](out/views/triangle.jpg)・[金森と警察官 v2](out/views/verge.jpg)・[軽の車内から](out/views/driveBy.jpg)・[横を通過](out/views/pass.jpg) |

## 道路の座標

単位は m です。正面が +Z、左が +X、上が +Y、路面が Y = 0 です。詳しい区間は Z = −216〜216 です。両端は遠くまで舗装を延ばしました。

| 目印 | 位置 |
| --- | --- |
| 本線 | 左車線の中央が X = 1.75、右が −1.75。X = 0 に長さ8 m、周期20 mの破線 |
| 加速車線 | 左から近づき、斜線の区間を経て Z = −16 で本線と並ぶ。平行部の中心は X = 5.25 |
| 破線と絞り込み | X = 3.5 の太い破線は Z = −15〜23.15。左の実線と柵は Z = 8〜40 で本線に近づき、加速車線が終わる |
| 左の路肩 | Z = 40 以降は X = 3.5〜6.45。停車したミニバンとセダンの中心は X = 5.05、Z = 48.00 と 55.81 |
| 柵の外 | 平らな草地は終端以降で X = 7.1〜9.2。金森は (8.23, 0.007, 42.19)、警察官は (7.71, 0.007, 43.88) |

道路の `World` の `extras` は `set.layout` から読めます。左側がどれだけ広がっているかは `widening(set.layout, z)` で取得します。この値を通常の路肩、柵、草地の X に足すと、合流区間の位置になります。

## three.js で動かす

`shorts/drive_manner/` を起点にした例です。ブラウザの import map で `three`、`three/`、`@pixiv/three-vrm` を解決してください。[render.cjs](render.cjs) にローカルの読み込み例があります。

```js
import * as T from 'three'
import { daylight } from './highway3d/studio.mjs'
import { createSet } from './merge3d/stage.mjs'

const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true })
renderer.setSize(1080, 1920)
document.body.append(renderer.domElement)
const scene = new T.Scene()
const light = await daylight(scene, renderer)
const set = await createSet()
scene.add(set.root)
const camera = new T.PerspectiveCamera(65, 9/16, 0.45, 1250)
camera.position.set(9.1, 22.4, -29.41)
camera.lookAt(2.32, 0, -1.4)
light.focus([2.32, 0, -1.4], 54)

function draw(seconds) {
  set.pose(seconds)
  renderer.render(scene, camera)
}
draw(1.77)
```

[動き](motion.mjs) は秒数で決まります。見本の配置を部分的に変える時は、`const s = set.sample(6.9)` で状態を作り、`s.damage = 0.5` のように変えて `set.pose(s)` を呼びます。個別の車は `s.van`、`s.sedan`、`s.kei`、`s.give`（青い後続車）、`s.lead`（先に入る赤い車）です。位置は `x, z`、向きと前輪の角度は `yaw, turn`（ラジアン）、タイヤを回す走行距離は `distance` です。

| セット内の秒数 | 見える動き |
| --- | --- |
| 0〜5.82 | 赤い車が白いセダンの前へ。金森は左を見ながら車間を詰め、水無瀬は減速 |
| 4.88〜5.52 | セダンがブレーキを踏んで停止 |
| 6.00 | ミニバンが時速4.5 kmで1回接触。ベルトを着けた金森の上体が揺れる |
| 6.56、6.80 | セダン、ミニバンの順にハザード開始 |
| 9〜14.31 | 後続車が空けた間へ、軽が右ウインカーを出して入る |
| 15.10〜15.46、15.82〜16.18 | 軽の左右が同時に点灯。2回目のあと消灯 |
| 23.5〜24 | 2台とも左の路肩に停止。24秒から柵の外の人物と三角表示板に切り替える |

動画はセットの0.6秒から始まり、動画の6.5秒でセットの9.08秒へ進みます。接触は動画の5.4秒付近です。停車と草地の場面は静止画で確認できます。カメラの位置は [views.mjs](views.mjs) にあります。

### 部品だけを使う

- 道路だけなら `await part('merge')` で読みます。`part` は [stage.mjs](stage.mjs) の書き出しです。組み立て済みなら `set.showText(false)` で文字入り標識を隠せます。
- [バンパー](impact.mjs) は `set.damage.set(0.5)` で押し込みと2台の傷を同時に変えます。単独では `bumpers(van, sedan)` に読み込み済みの2台を渡し、戻り値の `.set(量)` を呼びます。取り付けは1回です。元の GLB は変わりません。
- [ランプ](lights.mjs) は `set.lights.van.set({ brake: true, signal: 'both', phase: 秒数 })` で使えます。`signal` は `off`、`left`、`right`、`both` の4通りです。`phase` は点滅開始からの秒数です。`count: 2` で2回に限ります。ブレーキとハザードは同時にも点きます。手動の指定は毎回 `set.pose` のあとに行います。
- 車内から見る時は `set.pose(t, { pov: 'kei' })` か `{ pov: 'van' }` で、その車の運転手とベルトだけを隠せます。カメラを置いたあと、本画面を描く前に `set.mirrors.reflect(renderer, scene, 'kei', ['center', 'right'])` を呼ぶと、指定した鏡に後方の車列が映ります。`left` も使えます。撮影後は `set.mirrors.dispose()` で解放します。
- 台本 v2 のように先に2台を路肩に置くカットは、`createSet({ thanks: false, lettering: false })` で作り、合流には `set.pose(set.cleared(12.2))`、通過には `set.pose(set.cleared(22.1), { pov: 'kei' })` を使います。`s.triangle = false` で三角表示板だけ隠せます。
- 人を省く時は `actors: false`、警察官だけ省く時は `withOfficer: false`、遠景と対向側を省く時は `distant: false` です。周囲の運転手は通常版の車内に残ります。
