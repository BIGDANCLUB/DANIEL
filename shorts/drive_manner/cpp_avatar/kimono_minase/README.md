# DM-024　水無瀬の初詣

[VRM 1.0](out/minase_kimono_v1.vrm)　｜　[全身と表情](out/sheet.jpg)　｜　[所作と歩行](out/poses.jpg)　｜　[台本](../../dm024/script_v1.md)

20代の水無瀬。白から水色にぼかした訪問着に、紅白の梅と松葉を描きました。白い半襟、金と紺の青海波の帯、お太鼓、帯揚げ、帯締め、白足袋、草履を合わせています。後ろ髪は低い位置で一つに巻き、左耳の後ろに梅のつまみ細工と房を付けました。

## 舞台に置く

[巫女版](../shrine/miko.mjs) と同じ HTTP 配信と import map で、`three`、`three/`、`@pixiv/three-vrm` を解決してください。下の相対パスはこのフォルダからです。正面は +Z、単位はメートル。照明は舞台側で [daylight](../../highway3d/studio.mjs) を一度設定します。

```js
import { kimonoMinase } from './kimono.mjs'
import { plan } from '../../omairi3d/gait.mjs'

const m = await kimonoMinase()
scene.add(m.actor)
m.pose('fold', { smile: 0.58 })

// #10　鳥居で会釈。u は 0〜1
function bow(u) {
  m.blend('fold', 'bow', u, { blink: u })
}

// #17　ジト目、#21　柵を指す
m.pose('stand', { angry: 0.28, blink: 0.51, sad: 0.23, press: 0.48 })
m.pose('point', { angry: 0.35, aa: 0.35 })
```

| キー | 動き |
| --- | --- |
| `stand` | 腕を下げて立つ |
| `fold` | おなかの前で右手に左手を重ねる |
| `walk` | 小またで歩く途中の静止姿勢 |
| `bow` | 手を重ね、腰からおじぎする |
| `point` | 右手の人さし指で指す |
| `cover` | 両手を口元へ上げる |
| `spread` | 左右に腕を広げる |

`pose(key, face = {})` と `blend(from, to, u, face = {})` は骨と表情を毎回リセットします。表情には各フレームの値を渡します。笑顔は `{ happy: 1 }`、驚いて話す顔は `{ surprised: 1, aa: 0.6 }`。元の30キーを `m.vrm.expressionManager.expressionMap` で参照できます。旧衣装の着座補正 `seatDrape` は手に対応する部分だけです。

## #6　巾着を持って参道を歩く

```js
const startZ = m.actor.position.z
m.bag(true)

function frame(seconds) {
  const p = plan(seconds, 0, 1.44, 0.72, 0.36)
  m.actor.position.z = startZ + p.d
  m.walk(p, { happy: 0.28 })
  m.light.uTime.value = seconds
}

// 両手を使うカットへ切り替えるとき
function arrive() {
  m.bag(false)
  m.pose('fold')
}
```

- `plan(時刻, 開始秒, 距離, 速さ, 歩幅)` の返り値をそのまま `m.walk` に渡します。移動量 `p.d` は開始位置からの累計です。向きを変えた舞台では、親グループのローカル +Z に沿って配置すると同じ例が使えます。
- [motion.mjs](motion.mjs) 内で [gait.mjs](../../omairi3d/gait.mjs) の `legs` を呼びます。水無瀬の膝と足首の初期角を補い、接地中は足首を指定位置に保って草履を水平にします。足の前後差と高さで裾を動かし、各段の周長に沿って布を配分します。舞台側でさらに `legs.step` を重ねると二重に動きます。
- `m.kinchaku` は独立した通常のメッシュ `Kinchaku`。原点はひもの持ち手中央です。標準では非表示で、`m.bag(true)` は立位・歩行用の右手の握りと追従を有効にします。指さしや両手の演技の前に `m.bag(false)` を呼びます。
- `m.bone('head')` などは生の骨です。姿勢を指定した後に骨を直接動かした場合は、最後に `m.drape()` で裾・袖・巾着を更新します。髪の艶や顔の補助光は [applyLook](../v8/look/look.mjs) と `m.light` で設定しています。

## 作り直しと検査

このディレクトリで `make` を実行すると生成、1カットずつの描画、確認画像とサムネイルの作成、再出力、検査の順に進みます。`make model` はモデル生成、`make verify` は検査、`make clean` は一時ファイルの削除です。Python 3、NumPy、Pillow、jsonschema、referencing、Noto CJK、Node.js、Playwright、Chromium と既存の `../staff/.cache/`、`../../town3d/out/day.hdr` を使います。

- [build.py](build.py) は [水無瀬 v8](../out/minase_v8.vrm) を読み、[巫女版の変換処理](../shrine/miko.py) の骨・手の処理を再利用します。顔の変形と色替えは無効にし、前髪と [横髪の判定](../v8/merge/side.py) に該当する毛束を残します。元の服、ブーツ、耳・首の装飾、揺れ用の補助骨を外しています。利用条件は元モデルから引き継いでいます。
- [tailoring.py](tailoring.py) は身頃、襟、袖、裾と帯、[dye.py](dye.py) は布の柄、[accessories.py](accessories.py) は髪飾りと巾着を生成します。足袋・草履は [robes.py](../shrine/robes.py) を使います。
- [verify.py](verify.py) は VRM スキーマ、人体ボーン52本、表情の割り当て、顔と前髪などの頂点情報、容量、glTF Validator を確認します。[studio.mjs](studio.mjs) で30キーを一つずつ有効にして変形を確認します。
- [check.mjs](check.mjs) では7姿勢と全21組の遷移を20分割して検査します。手・爪と衣服、左右の手、手と顔、左右の袖、袖と帯・腰回り・裾、足袋・草履と裾の三角形を照合します。巾着付き歩行は上の例と同じ条件で発進から停止まで97時点を調べ、巾着と袖・帯・腰回り・裾の交差、接地した足首のずれも確認します。

## 撮影時の注意

VRM 単体の初期姿勢は T ポーズです。布の補正と巾着の追従には [kimono.mjs](kimono.mjs) を使ってください。袂をたたむと柄が細く見え、歩幅が最大のときは脇の柄がやや伸びます。お団子と房は頭に固定しています。補正は上記の演技向けで、任意の動作の布の物理演算や、全フレームの自己交差を保証するものではありません。
