# 水無瀬 v5  2回目

[動画・見本と3体の比較](../out/v5/compare_rounds.jpg) では、左から動画または見本、v4、v5の1回目、今回のv5を並べています。右の3列は各段で同じカメラと照明です。動画の角度と光は静止画を見て合わせました。v4にない笑顔と悲鳴には、既存の表情と母音を組み合わせています。

[VRM 1.0](../out/minase_v5.vrm) ・ [GLB](../out/minase_v5.glb) ・ [全身の一周](../out/v5/turntable.mp4) ・ [顔の一周](../out/v5/turntable_face.mp4) ・ [オフラインで動かす](../out/v5/preview.html)

回転動画は各1080 × 1920、30 fps、6秒、180コマです。比較用HTMLにはv4と今回のVRMを収めました。保存してWebGL 2とgzip展開に対応したブラウザで開き、左右にドラッグして回せます。v5だけにある表情を選ぶと、左のv4はふつうの顔になります。

## どこを見比べるか

| 見たい所 | 画像と変更点 |
| --- | --- |
| 顔と全身 | [全体のまとめ](../out/v5/compare_overview.jpg) ・ [動画の6場面](../out/v5/compare_video.jpg)。顔はm3とm6、横顔はm1とm4、髪の長さと立ち姿はm5とm2を基準にしました。 |
| 髪の色 | [昼・車内・夜・逆光の8方向](../out/v5/compare_lights.jpg)。前髪と頭全体の地色を青みの黒にそろえ、青紫の帯を毛束に描きました。暖色の反射は輪郭の細い部分に絞りました。 |
| 髪の形 | [顔の8方向と重ね合わせ](../out/v5/compare_spin_face.jpg) ・ [全身の前半](../out/v5/compare_spin_body1.jpg) ・ [後半](../out/v5/compare_spin_body2.jpg)。頭の横幅を抑え、分け目に透ける細い毛を置きました。耳の上から後ろへ流し、背中では束ごとに太さ、向き、長さを変えました。三つ編みはありません。 |
| 肌 | [昼の町](../out/v5/compare_day_angles.jpg) ・ [車内](../out/v5/compare_cabin_angles.jpg) ・ [金森たちと並んだ姿](../out/v5/compare_cast.jpg)。顔と首、肩、腕に同じ光を当て、赤みを目の下に絞り、首の影を薄くしました。 |
| 横顔と口 | [母音・目線・まばたき](../out/v5/compare_articulation.jpg) ・ [口が開く途中](../out/v5/compare_blends.jpg)。耳と鼻を小さくし、ほおからあごを細く短くしました。開きに合わせて下唇を丸め、あごも下げます。 |
| 目と表情 | [8つの表情](../out/v5/compare_expressions.jpg) ・ [斜めから横顔までの目](../out/v5/compare_eyes.jpg)。目を少し下げ、灰紫の瞳を縦横に広げました。上まぶたを丸くし、目尻を細く延ばしました。何も指定しないと口角が少し上がります。 |
| 運転席 | [DM-003とDM-006の16コマ](../out/v5/compare_films.jpg) ・ [肩ベルトの拡大](../out/v5/compare_belt.jpg)。本編の読み込み時に水無瀬のVRMだけを差し替えました。カメラ、動き、字幕、車は本編のままです。 |

赤いリブニット、紺のスカート、黒いベルト、茶色のブーツ、青いイヤリング、体型は1回目と同じです。見本の浴衣、帽子、花飾りや小道具は付けていません。

## モデルを使う

VRM 1.0 は `GLTFLoader` に `VRMLoaderPlugin` を登録して読み込みます。11 本の動きは v4 と同じ `extras.minasePerformance` にあります。[v3/player.mjs](../v3/player.mjs) をそのまま使えます。次は `cpp_avatar/` を基準にした例です。Three.js のシーン `scene` に昼の光を置きます。

```js
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { minasePlayer } from './v3/player.mjs'
import { illuminate } from './v5/light.mjs'

const sun = new T.DirectionalLight()
const sky = new T.HemisphereLight()
illuminate(sun, sky, 'day')
scene.add(sun, sun.target, sky)
const loader = new GLTFLoader().register(p => new VRMLoaderPlugin(p))
const asset = await loader.loadAsync('./out/minase_v5.vrm')
scene.add(asset.scene)
const actor = minasePlayer(asset)
actor.seek('Drive', 36 / actor.fps)
```

`seek` が骨と表情とゆれを反映します。同じコマで続けて `vrm.update()` を呼ぶと、再生した姿勢を上書きすることがあります。表情を足す場合は `seek` の後に `asset.userData.vrm.expressionManager` の `setValue` と `update` を使います。次の `seek` で動きに記録された値に戻ります。GLB は通常の glTF アニメーション 11 本を持ち、`AnimationMixer` で再生できます。

11 本は `Drive`、`Notice`、`Waiting`、`StepBack`、`CallStaff`、`Itadakimasu`、`Turn`、`RaiseHand`、`Walk`、`WalkToCafe`、`Vowels` です。

v4の24種の名前に加え、次の6種を使えます。

| 微笑み | 歯を見せた笑顔 | 目を閉じた笑顔 | 口を開けた笑顔 | 困り顔 | 悲鳴 |
| --- | --- | --- | --- | --- | --- |
| `smile` | `grin` | `closedSmile` | `openSmile` | `worried` | `scream` |

おどろきは従来の `surprised`、怒り顔は `angry` です。髪の輪郭の光や肌の影はthree-vrmのMToonで変化します。通常のGLTFLoaderでは固定色を使います。

## 検査と大きさ

- [v4との照合結果](../out/v5/checks.json) では、身長は両方とも約168.04 cm、人体の骨52本、ゆれの骨21本です。骨の名前と初期姿勢、11の動き、ゆれの設定、VRMのメタ情報は一致しました。メタ情報のバージョンは `3.0` のままで、サムネイルの絵は更新しました。
- Three.js r180とthree-vrm 3.4.2を使い、VRMとGLBをそれぞれ734コマ再生しました。GLBのアニメーションサンプラー548個と既存の表情の値27,679個を照合しました。
- glTF Validatorは[VRM](../out/v5/validator_vrm.json)・[GLB](../out/v5/validator_glb.json)ともエラー0件、警告4件です。警告は肌と髪の4素材で `KHR_materials_unlit` と `VRMC_materials_mtoon` を併記したためです。[VRMとSpring Boneのスキーマ検査](../out/v5/schema_vrm.json)も通りました。
- [本編の16コマ](../out/v5/films.json) と [追加の9姿勢](../out/v5/belt_poses.json) で、肩ベルトの上部と髪・首・上着の交差は0件でした。DM-003の538コマ目とDM-006の697コマ目は電話の寄りです。DM-003の566コマ目の肩より上にある細い茶色の線はv4でも見えます。[空の車の検査](../out/v5/belt_seat.json) でも同じ場所で座席の革と縫い目がベルトと重なります。腰のベルトや本編全コマの交差までは調べていません。

| 形式 | v4 | v5 2回目 | v4比 |
| --- | ---: | ---: | ---: |
| VRM | 16,006,592 B | 20,354,804 B | 1.272倍 |
| GLB | 16,102,096 B | 20,509,336 B | 1.274倍 |

### 1コマの書き出し時間

[計測記録](../out/v5/timing.json) はChromiumのWebGL 2をMesaのllvmpipeで動かし、CPUで1080 × 1920の画像を描いた結果です。各モデルを4コマずつ慣らし、同じ時刻のv4とv5を1組にして、描く順番を毎回入れ替えながら場面ごとに60組を測りました。

| 場面 | v4の中央値 | v5 2回目の中央値 | v4比 |
| --- | ---: | ---: | ---: |
| 昼の光で顔のアップ | 256.65 ms | 322.90 ms | 1.258倍 |
| 車内の光で顔のアップ | 252.75 ms | 327.05 ms | 1.294倍 |
| DM-003の551〜610コマ目 | 227.65 ms | 278.40 ms | 1.223倍 |

上の2行は水無瀬の `Vowels` を再生しました。DM-003には車内、外の風景、字幕の描画も含みます。動きを反映してからJPEGに変換するまでを測り、ファイルの保存や動画の圧縮は除きました。ファイルの大きさは上限の1.6倍以内、書き出し時間の中央値も1.4倍以内です。

## 動画とまだ違う所

- m3やm6の光が透ける髪や、ほおに返る灯りは動画の方がやわらかです。モデルは青紫の帯の位置が毛束に固定され、逆光のふちも細く抑えています。
- m5の風に散る毛先に比べると、後ろ髪は大きな束ごとにまとまっています。横から見ると耳にかかる髪が多く、斜め後ろではイヤリングが隠れやすくなります。
- m1より唇とあごの曲がり方に少し角が残ります。真横の「う」は開きが小さくなります。瞳の反射とまつげは動画よりくっきりしています。
- 本編の悲鳴は作品側でおどろきや母音を重ねます。見本の `scream` 単独に比べ、瞳が大きく、涙も控えめです。

## 作り直すとき

リポジトリの `shorts/drive_manner/cpp_avatar/` で実行します。配布ZIPのソースを使うときも、リポジトリ内の共通ファイルと素材が必要です。

```sh
make -f v5/Makefile model
make -f v5/Makefile all schema
```

`model` はC++17、libpng、Node.js、PlaywrightのChromiumを使います。共通の形や動きは `v3/` から読みます。[deps.cjs](deps.cjs) は既存の依存パッケージを探し、必要に応じて `v5/.cache/` に入れます。

`all` は検査、本編の静止画、オフライン表示、比較画像、回転動画、時間計測の順です。v4の両ファイル、1回目の `out/minase_v5_r1.vrm`、見本と本編の素材・フォント、Python 3.10以降、NumPy、Pillow、FFmpegとffprobeを使います。`schema` はjsonschema、referencingと `v3/.cache/schemas/` を使います。字幕などの準備は [prepare.py](prepare.py) が `v5/.tmp/` で行います。本編の作業ファイルと完成動画は書き換えません。
