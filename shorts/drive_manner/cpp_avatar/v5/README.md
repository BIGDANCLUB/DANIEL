# 水無瀬 v5  3回目

[動画・見本と4体の比較](../out/v5/compare_rounds.jpg) では、左から動画または見本、v4、v5の1回目、2回目、3回目を並べています。右の4列は各段で同じカメラと照明です。動画の角度と光は静止画を見て合わせました。v4にない笑顔と悲鳴には、既存の表情と母音を組み合わせています。

[VRM 1.0](../out/minase_v5.vrm) ・ [GLB](../out/minase_v5.glb) ・ [全身の一周](../out/v5/turntable.mp4) ・ [顔の一周](../out/v5/turntable_face.mp4) ・ [オフラインで動かす](../out/v5/preview.html)

回転動画は各1080 × 1920、30 fps、6秒、180コマです。比較用HTMLにはv4と今回のVRMを収めました。保存してWebGL 2とgzip展開に対応したブラウザで開き、左右にドラッグして回せます。v5だけにある表情を選ぶと、左のv4はふつうの顔になります。

## 2回目から変えた所

| 場所 | 調整したこと |
| --- | --- |
| [前髪の分け目](../out/v5/compare_video.jpg) | m6のように、根元から下へ「ハ」の字に開きました。両側の束を外へ曲げ、間に細い毛を3本残しました。 |
| [こめかみ](../out/v5/compare_expressions.jpg) | 左右で毛先の長さを変え、ほおの横の長い髪へつなげました。 |
| [横と後ろの髪](../out/v5/compare_spin_face.jpg) | 青みのある黒を保ち、束ごとに少し明暗をつけました。[昼・車内・夜・逆光](../out/v5/compare_lights.jpg)の8方向で確認できます。 |
| [大きく開けた口](../out/v5/compare_blends.jpg) | 唇と口の開きはそのままに、あごの下がりを抑え、先を丸くしました。[DM-006の420コマ目](../out/v5/compare_films.jpg)と `openSmile` で違いがわかります。 |
| [腰の毛先](../out/v5/compare_rounds.jpg) | 4段目の赤い点は、内側の毛束が早く細くなり、すき間から赤いニットが見えたものです。腰まで内側の束を重ね、その下でばらしました。 |

目、耳、肌の色、衣装、体型、表情の設定、骨、動き、メタ情報は2回目と同じです。額の影は前髪の形に合わせて計算し直しています。三つ編みはありません。

[全体のまとめ](../out/v5/compare_overview.jpg) ・ [昼の町](../out/v5/compare_day_angles.jpg) ・ [車内](../out/v5/compare_cabin_angles.jpg) ・ [金森たちと並んだ姿](../out/v5/compare_cast.jpg) ・ [全身の前半](../out/v5/compare_spin_body1.jpg) ・ [後半](../out/v5/compare_spin_body2.jpg) ・ [口と目の動き](../out/v5/compare_articulation.jpg)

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
- [本編の16コマ](../out/v5/films.json) と [追加の9姿勢](../out/v5/belt_poses.json) で、肩ベルトの上部と髪・首・上着の交差は0件でした。DM-003の538コマ目とDM-006の697コマ目は電話の寄りです。DM-003の566コマ目の肩より上にある細い茶色の線はv4でも見えます。[空の車の検査](../out/v5/belt_seat.json) でも同じ場所で座席の革と縫い目がベルトと重なります。同じ16コマで、髪と顔は肩側と腰側のベルト全長も追加で調べました。交差は0件でした。本編全コマの交差までは調べていません。

| 形式 | v4 | v5 3回目 | v4比 |
| --- | ---: | ---: | ---: |
| VRM | 16,006,592 B | 20,494,116 B | 1.280倍 |
| GLB | 16,102,096 B | 20,646,532 B | 1.282倍 |

### 1コマの書き出し時間

[計測記録](../out/v5/timing.json) はChromiumのWebGL 2をMesaのllvmpipeで動かし、CPUで1080 × 1920の画像を描いた結果です。各モデルを4コマずつ慣らし、同じ時刻のv4とv5を1組にして、描く順番を毎回入れ替えながら場面ごとに60組を測りました。

| 場面 | v4の中央値 | v5 3回目の中央値 | v4比 |
| --- | ---: | ---: | ---: |
| 昼の光で顔のアップ | 249.50 ms | 314.80 ms | 1.262倍 |
| 車内の光で顔のアップ | 251.10 ms | 323.35 ms | 1.288倍 |
| DM-003の551〜610コマ目 | 219.25 ms | 266.75 ms | 1.217倍 |

上の2行は水無瀬の `Vowels` を再生しました。DM-003には車内、外の風景、字幕の描画も含みます。動きを反映してからJPEGに変換するまでを測り、ファイルの保存や動画の圧縮は除きました。ファイルの大きさは上限の1.6倍以内、書き出し時間の中央値も1.4倍以内です。

## 動画とまだ違う所

- m3やm6に比べて前髪の束の輪郭がくっきりしています。モデルは青紫の帯の位置が毛束に固定され、逆光のふちも細く抑えています。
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

`all` は検査、本編の静止画、オフライン表示、比較画像、回転動画、時間計測の順です。v4の両ファイル、1回目の `out/minase_v5_r1.vrm` と2回目の `out/minase_v5_r2.vrm`、見本と本編の素材・フォント、Python 3.10以降、NumPy、Pillow、FFmpegとffprobeを使います。`schema` はjsonschema、referencingと `v3/.cache/schemas/` を使います。字幕などの準備は [prepare.py](prepare.py) が `v5/.tmp/` で行います。本編の作業ファイルと完成動画は書き換えません。
