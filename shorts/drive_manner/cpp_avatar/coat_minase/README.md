# DM-025　水無瀬の冬のコート

[VRM 1.0](out/coat_minase_v1.vrm)（29,587,528 バイト） ｜ [look.mjs](look.mjs) ｜ [台本 v2](../../dm025/script_v2.md)

[正面](out/review/front.jpg) ｜ [斜め](out/review/angle.jpg) ｜ [横](out/review/side.jpg) ｜ [雪おろし](out/review/raise.jpg) ｜ [運転席](out/review/drive.jpg) ｜ [歩き](out/review/walk.jpg)

生成りのダッフルコートは、木のトグルを3つ留めたひざ上丈です。肩の二重になった布、革の当て布とひも、ふたつきポケット、袖口、フードを立体にしました。赤いリブニットの上に、赤と紺のマフラーを1周巻いています。手は素手です。紺のデニムの裾は v8 の茶色のショートブーツに入れています。

## 屋外で使う

このフォルダからの相対パスです。着物版と同じく HTTP で配信し、import map で `three`、`three/`、`@pixiv/three-vrm` を解決します。[render.cjs](render.cjs) に設定例があります。正面は +Z、上は +Y、単位は m です。舞台側の照明には [daylight](../../highway3d/studio.mjs) を使えます。

```js
import { coatMinase } from './look.mjs'
import { plan } from '../../omairi3d/gait.mjs'

const m = await coatMinase()
scene.add(m.actor)
m.pose('stand', { smile: 0.25 })

// #2　u は 0 で立ち姿、1 で両手が頭より高くなる
function snow(t, u) {
  m.light.uTime.value = t
  m.pose('raise', { notice: 0.38 }, null, u)
}

// #4　両腕を前に伸ばす
function reach() {
  m.pose('reach', { happy: 0.35 })
}

const startZ = m.actor.position.z
function walk(t) {
  const p = plan(t, 0, 1.8, 0.9, 0.45)
  m.actor.position.z = startZ + p.d
  m.walk(p, { smile: 0.5 })
  m.light.uTime.value = t
}
```

- `pose` と `walk` は毎回、骨と表情を戻してから動かします。表情はその時点の値を渡します。ブラシは舞台側の小物です。手首は `m.bone('rightHand')`、`m.bone('leftHand')` で参照できます。
- 歩行には [着物版の stride](../kimono_minase/motion.mjs) を使い、左右のひざの位置から前後の裾とポケットの動きを決めます。VRM 単体の初期姿勢は T ポーズです。歩くときは上の `m.walk` で裾の補正をかけてください。
- すでに GLTFLoader と VRMLoaderPlugin で読んだモデルに質感だけを加える場合は、`import { applyLook } from './look.mjs'` で読み、`const { light } = applyLook(g.scene)` を一度呼びます。上記の `coatMinase()` と下記の `coatDriver(car)` には適用済みです。顔と髪には [v8 の光](../v8/look/look.mjs) を使い、ウールとチェックは光沢を抑えて、ふちの色と影を調整しています。

## 運転席とシートベルト

```js
import { coatDriver } from './look.mjs'

// car は World に driver_hip とハンドルの寸法を持つ車
const mi = await coatDriver(car)
function drive(t, voice) {
  mi.pose({ t, voice, face: { notice: 0.15 } })
}
```

[水無瀬 v8 の運転処理](../minase8.mjs) を呼び、元の運転姿勢、両手の握り、口の動き、車内の補助光を使います。車に追加済みのため、人物をもう一度 scene に置く必要はありません。`car.userData.minaseLight` は読み込み前に指定できます。確認には [mob2_compact](../../exit3d/out/mob2_compact.glb) を使い、座席とハンドルが見えるように車体の一部を非表示にしました。

`seatDrape` が 1 のとき、前身頃はひざの上、後ろ身頃は座面側へ回ります。肩ベルトには [fitBelt](../fitted_belt.mjs) をもう一度使います。着座時にひざの布を拾わないよう、身頃と前立てのうち初期姿勢で高さ 1.046 m より上の部分と、マフラーや留め具を採寸します。腰ベルトは元の両端を残し、ポケットの上を通します。コートを車に載せるときは、この補正を含む `coatDriver(car)` を使ってください。

### 胸の面とベルトの位置

車の `World` 座標で `driver_hip` を原点とした相対値です。表の単位は **mm**。+X は水無瀬の左、+Y は上、+Z は車の前です。胸の面は各点で前から測った衣装のいちばん外側です。ベルト中央は幅 42 mm の帯の中心線で、くぼみをまたぐところは布より前に来ます。

| X | Y | 胸の面 Z | ベルト中央 Z |
| ---: | ---: | ---: | ---: |
| -61 | 383 | 38 | 84 |
| -31 | 351 | 115 | 122 |
| -1 | 318 | 114 | 144 |
| 28 | 285 | 155 | 160 |
| 55 | 251 | 152 | 161 |
| 82 | 216 | 137 | 143 |
| 108 | 181 | 107 | 122 |

例えば X が 28、Y が 285 の点では、`driver_hip` に `[0.028, 0.285, 0.160]` m を足した所がベルト中央です。上の固定端は `[-222, 644, -304]` mm、留め具は `[235, 3, 44]` mm です。

## 作り直しと検査

このフォルダで `make` を実行すると、生成、検査、6枚の描画を順に行います。個別には `make model`、`make verify`、`make review` を使います。描画は1枚ずつです。腕を前に伸ばした絵は `make work && TMPDIR="$PWD/work" XDG_CACHE_HOME="$PWD/work" XDG_CONFIG_HOME="$PWD/work" node render.cjs 6` で `work/view6.jpg` に出ます。`make clean` は work だけを消します。

Python 3.10 以降、NumPy、Pillow、jsonschema、referencing、Node.js、Playwright、Chromium、既存の `../staff/.cache/` と `../../town3d/out/day.hdr` を使います。

- [build.py](build.py) は [minase_v8.vrm](../out/minase_v8.vrm) を読みます。顔、首、髪、手、爪の頂点と変形、84本の骨、揺れの設定、30個の表情の割り当て、演技データ、利用条件を継承します。袖の中の裸の腕は三角形だけを外し、手の頂点と変形は残しました。旧衣装の着座用の変形先にデニム、身頃、前立てとポケットを割り当てています。
- [textile.py](textile.py) がウールの毛羽、チェック、デニムの綾、木目などの色と法線の画像を作ります。ひだの影は形と頂点色にも入れています。
- [verify.py](verify.py) で元データとの一致、容量、VRM スキーマ、glTF Validator を調べます。[studio.mjs](studio.mjs) で表情を1つずつ動かします。
- [check.mjs](check.mjs) は立位1回、腕上げと前伸ばし各16段階、歩き始めから停止まで49時点、運転席で髪の揺れ16時点を調べます。手・爪と衣装、デニムと裾、髪・顔とマフラーやフード、ベルトと服の三角形の交差を調べ、左右の袖の付け根が身頃に重なることも確かめます。胸の座標もここで出力します。

## 撮影時の注意

横から見ると、髪を避けたフードが背中から少し浮きます。大股になるとポケットと前立てが少し伸びます。布の補正は上の動きに合わせています。大きく振り向く場合や、髪の揺れを強めた場合の接触は未確認です。
