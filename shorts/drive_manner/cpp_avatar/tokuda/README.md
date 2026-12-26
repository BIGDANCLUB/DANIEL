# 第12話　得田さん v1.1

**ユーザー決定（2026-12-26）：この見た目で決定（v1.2：もこもこのパーマ、肌の赤みなし）。** 変える時はユーザーに確かめる。

[回転動画](out/turn.mp4)　[VRM 1.0](out/tokuda_v1.vrm)　[動き入り GLB](out/tokuda_v1.glb)　[再生コード](player.mjs)　[利用条件](LICENSES.md)

身長は靴底から髪の先まで約155 cmです。原画は [A 案](../../art/tokuda3d/plain/a.png) と [全身・顔・表情・小物の資料](../../art/tokuda3d/spin/) を使いました。チュニックはくすんだ緑、ズボンはこげ茶、靴はグレーです。髪の房、顔、服、小物を C++ で組み立て、肌の2段影、輪郭、目と髪のつやをキララの画風に合わせました。

![5人の身長と画風](out/compare_cast.jpg)

## 見比べる

v1.1 では、ほおの赤みを目の下にうすく残し、鼻先と生え際の影を弱めました。髪は丸い房を重ね、房ごとに線と弓形のつやを入れました。後頭部は初版より約1.9 cm後ろへ広がっています。斜めから見た目、横顔の鼻とあご、typing と smug の歯、scheme_glint の光も調整しました。モデルのファイル名は初版と同じです。

| 内容 | ファイル |
| --- | --- |
| 初版と v1.1 を同じ条件で比較 | [before_after.jpg](out/before_after.jpg)　正面・45度・90度・180度・typing・smug |
| 全身、上半身、顔を各6秒で1周 | [turn.mp4](out/turn.mp4)　1080×1920、30 fps、18秒、音声なし |
| 原画、モデル、50%重ね合わせ | [全身24方向](out/overlay_body.jpg)　[顔8方向](out/overlay_face.jpg) |
| 標準表情・追加表情・効果・母音との組み合わせ | [expressions.jpg](out/expressions.jpg)　正面と38度、計84枚 |
| 9動作と両腕を上げた姿 | [actions.jpg](out/actions.jpg) |
| 7点の小物とひじ掛け | [props.jpg](out/props.jpg) |
| モブ2の車での運転と停車中の入力 | [driving.jpg](out/driving.jpg) |
| 水無瀬 v6、キララ、得田さん、金森 v2、モブ2 | [compare_cast.jpg](out/compare_cast.jpg) |

正面は0度、90度で鼻が画面右を向きます。全身は床の位置をそろえ、顔は共通の倍率で切り出しました。原画と比べると、斜めから見る奥の目は少し細く、後ろの房の並びにも違いがあります。

## three-vrm で動かす

このフォルダに置いたモジュールからの例です。引数は動きの名前、秒数、表情の上書きです。シーンの座標は m、上は +Y、正面は +Z です。

```js
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { tokudaPlayer } from './player.mjs'

const loader = new GLTFLoader().register(p => new VRMLoaderPlugin(p))
const actor = await loader.loadAsync(new URL('./out/tokuda_v1.vrm', import.meta.url).href)
scene.add(actor.scene)
const player = tokudaPlayer(actor)
player.seek('Fan', 1.1, { smug: 1, aa: 0.4 })
```

描画ごとに `seek` を呼びます。秒数の範囲は 0 から `player.takes[name].frames / player.fps` までです。呼ぶたびにその時刻の骨、表情、小物を復元します。VRM の初期姿勢は T ポーズです。動作データは `extras.tokudaPerformance` に30 fpsで格納しています。GLB は同名の glTF アニメーションを `THREE.AnimationMixer` で再生できます。歩行などで初期位置を離れるので、GLB を使うときも各 SkinnedMesh の `frustumCulled` を false にします。

| 動き | 秒 | 見どころ |
| --- | ---: | --- |
| Stand | 3.0 | 腕を下ろして立ち、呼吸とまばたき |
| Walk | 2.0 | 前へ1.6 m進む。ループ時は親を1.6 mずつ進める |
| Pay | 3.0 | 0.8秒でガムとあめを置き、1.8秒で手のひらを出す。バッグは左手 |
| Fan | 3.0 | 右手でレシートを広げて見せ、左ひじにバッグを掛ける |
| Type | 2.4 | 立って両手でスマホを連打 |
| TypeSeated | 2.4 | 運転席で停車中に連打 |
| Laugh | 2.6 | 目を閉じ、片手を上げてのけぞる |
| Shock | 2.4 | 顔色が変わり、少し遅れて青い線と汗が出る |
| Drive | 3.0 | コンパクトカーのハンドルを握り、視線を動かす |

### 車と歩行

`Drive` と `TypeSeated` は [コンパクトカー](../../exit3d/out/mob2_compact.glb) の World 座標を使います。人物を World の子にし、人物自体の移動、回転、拡大は初期値のままにします。車を移動するときは車ごと動かしてください。

```js
const car = await new GLTFLoader().loadAsync(
  new URL('../../exit3d/out/mob2_compact.glb', import.meta.url).href
)
scene.add(car.scene)
car.scene.getObjectByName('World').add(actor.scene)
player.seek('Drive', 1.2)
```

運転姿勢は [モブの座席計算](../mobs/rig.mjs) の2番を使い、靴底と握りを調整しています。車、撮影用ベルト、レジ台はモデルに含みません。Pay の台の高さは約0.869 mです。

Walk は [sa3d の walker](../../sa3d/walk.mjs) で作りました。任意の距離で直接動かす場合も同じ関数が使えます。立ち姿を毎回復元してから足を運び、移動距離をシーン側に1回だけ加えます。次は車から離れ、人物を直接 scene に入れた状態での例です。

```js
import { walker } from '../../sa3d/walk.mjs'
scene.add(actor.scene)
const bone = name => player.vrm.humanoid.getNormalizedBoneNode(name)
player.seek('Stand', 0)
const walk = walker(actor.scene, bone, { stride: 0.80 })
function walkAt(distance) {
  player.seek('Stand', 0)
  actor.scene.position.z = distance
  walk.step(distance)
  player.vrm.update(0)
  actor.scene.updateMatrixWorld(true)
  player.updateProps()
}
```

### 表情と小物

- 母音は `aa ih ou ee oh`、まばたきは `blink blinkLeft blinkRight`、視線は `lookUp lookDown lookLeft lookRight`。感情は `angry happy sad surprised relaxed` です。
- 追加は `smug`（片まゆと口角を上げて笑う）、`scheme`（目を細め額に影）、`typing`（食いしばる）、`laugh`（大笑い）、`pale`（青ざめる）です。目の光は `scheme_glint`、青い線と汗は `pale_marks` で独立して足せます。
- 上下の唇、歯、口の中は同じ境界を使います。smug、typing、pale と各母音を両方1にした例を一覧に収録しました。
- `lap` は座ったときのすそ、`typeGrip` はスマホを握る手の補正です。収録動作では自動で設定します。独自の着座姿勢では脚の角度に合わせて lap を調整してください。

小物は同じファイル内にあり、通常は非表示です。名前は `Bag`、`Phone`、`Receipts`、`Ticket`、`Gum`、`Sprouts`、`Candy` です。動作に付いている表示は次のように上書きできます。

```js
player.attach('Bag', 'leftLowerArm') // ひじ側
player.attach('Bag', 'leftHand')     // 手に変更
player.attach('Ticket', 'rightHand')
player.seek('Stand', 0.7)
player.attach('Bag', null)           // 非表示
player.attach('Ticket')              // 次の seek から動作の設定に戻す
```

第3引数は骨を基準にした位置 [x,y,z]（m）、第4引数は回転 [x,y,z,w]（クォータニオン）です。持ち替え時の指の形は動きに合わせて別に調整できます。小物自体は `player.props` から参照できます。

## 再出力と検査

ここで `make deps`、`make all` の順に実行します。`make model` は人物、`make check` は検査、`make views` は確認画像、`make movie` は回転動画です。試写は `node render.cjs proof`、重ね合わせは `node render.cjs overlay`、動画の画角は `node render.cjs turnproof` で .tmp に小さく出せます。

修正前との比較を再出力する場合は、初版（`b4a2145`）の VRM を `.tmp/v1/tokuda_v1.vrm` に用意して `node render.cjs views before_after` を実行します。試写は `node render.cjs proof before_after` です。

g++、libpng、Node.js 22、Playwright と Chromium、Python 3 と jsonschema・referencing、FFmpeg、Noto Sans CJK JP を使用します。依存パッケージは [dependencies.cjs](dependencies.cjs) の版を使い、既存の v4 / v3 キャッシュがそろっていれば再利用します。検査に使う VRM スキーマは既存のキャッシュを優先します。

- [モデルの構造](out/structure.json) で VRM 1.0、利用設定、表情の対応、水無瀬 v6・金森・キララと人型52本の名前と親子関係が一致することを確認しました。
- glTF Validator は [VRM](out/validator_vrm.json)、[GLB](out/validator_glb.json) ともエラー0件、警告0件です。
- [再生検査](out/checks.json) では両形式の全9動作を終端込みで各723コマ比較しました。服の検査は各コマでチュニックの表面とズボンの輪郭用メッシュの三角形を照合し、交差は0件でした。全身や車内の全パーツの衝突判定はしていません。
- sa3d の walker を直接使った歩きと収録した Walk で、左右の足首の位置の差は最大0.001 mm未満です。接地中の左足首の前後のずれは約0.012 mm。座ったときの靴底と床は約0.5 mm、膝とハンドルの間は約82 mmです。ハンドルを太さ半径16 mmの円環として近似すると、握った指が約2 mm内側に入ります。服やバッグの揺れは収録した姿勢に合わせたものです。
