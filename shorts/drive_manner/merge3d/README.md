# DM-004　合流で 入れない男

## v2.1　黒い高級セダンとこわもての男

[確認ページを開く](luxury.html)　／　[セダンの GLB](out/luxury_sedan.glb)　／　[座席・車輪・ドアの位置](out/luxury_seats.json)　／　[人物の使い方](../cpp_avatar/kowamote/README.md)　／　[素材と利用条件](LICENSES.md)

[台本の「v2.1 の変更」](../dm004/script_v2.md) に合わせて作った4ドアの架空の車です。ボンネット、低い屋根、独立したトランクの三つが真上から分かる形です。深い黒のクリア塗装、窓枠とグリルのメッキ、幅265 mmのタイヤと太いスポークを組み合わせました。ロゴ、エンブレム、車名は付けず、前後のプレートを無地にしました。

| 見たいところ | 画像 |
| --- | --- |
| 車体 | [一覧](out/luxury/overview.jpg)・[上](out/luxury/top.jpg)・[横](out/luxury/side.jpg)・[後ろ](out/luxury/rear.jpg)・[斜め前](out/luxury/front.jpg)・[斜め後ろ](out/luxury/back.jpg) |
| 金森のミニバンと比較 | [真上から同じ縮尺で2台](out/luxury/pair.jpg)・[合流部](out/luxury/road.jpg)・[停車後](out/luxury/parked.jpg) |
| 傷 | [一覧](out/luxury/damage.jpg)・[0](out/luxury/scuff0.jpg)・[0.5](out/luxury/scuff50.jpg)・[1](out/luxury/scuff100.jpg)・[接触面](out/luxury/touch.jpg)・[追突](out/luxury/impact.jpg) |
| ランプ | [ブレーキ](out/luxury/brake.jpg)・[ハザードとブレーキ](out/luxury/hazard.jpg)・[前のハザード](out/luxury/signal.jpg) |
| 運転手 | [右前ドア](out/luxury/door.jpg)・[着座](../cpp_avatar/kowamote/out/cabin.jpg)・[降車などの動画](../cpp_avatar/kowamote/out/acting.mp4)・[金森との比較](../cpp_avatar/kowamote/out/compare_kanamori.jpg) |
| 柵の外 | [#13a 見下ろす](out/luxury/verge.jpg)・[#13b 目を見せる](out/luxury/question.jpg) |

### 合流の場面に入れる

下の「three.js で動かす」と同じ照明とシーンを用意して、`createSet` に `luxury: true` を渡します。標識は図柄だけになり、軽のお礼の点滅は省きます。前の車にベルトを着けた男が乗り、24秒から柵の外へ場面が切り替わります。下の秒数は確認用のセット内の時間です。

```js
import { createSet } from './merge3d/stage.mjs'

const set = await createSet({ luxury: true })
scene.add(set.root)
set.pose(6.045)  // 追突
// 別のコマを見る時は set.pose(25.49) で #13a、set.pose(27.14) で #13b
```

- そのコマだけ変更する時は `set.pose(t)` のあとに `set.damage.set(0.5)`、`set.lights.sedan.set({ brake: true, signal: 'both', phase: t })` などを呼びます。次の `pose` で時刻に応じた状態に戻ります。台詞に合わせる時は `set.kowamote.player.seek('LowerGlasses', 1.54, { ee: 0.5 })` のように口を動かせます。
- `withOfficer: true` は後半の警察官と金森のカット用です。`actors: false` で主要人物を省けます。引数なしの `createSet()` はこれまでの白いセダンの場面です。
- 車から降りる動きは [独立した ExitCar クリップ](../cpp_avatar/kowamote/README.md) で使えます。合流セットは運転席と柵の外をカットでつなぎます。ガードレールまでの歩行や本編の音声は含みません。

### 車単体で使う

[車体](luxury.py) は全長5.206 m、幅1.922 m（ミラーを除く）、高さ1.483 m、描画時591,882三角形です。上は +Y、前は +Z、右は −X、地面が Y = 0 です。車両原点から前端まで2.709 m、後端まで2.497 mです。右の運転席の腰は (−0.438, 0.435, 0.019) m です。[座席表](out/luxury_seats.json) とノード `Car` の `userData` に座席とハンドル位置が入っています。前ドアは左右とも別部品で、後ろの2枚とトランクは固定です。

GLB は無傷・消灯の初期状態です。塗装の映りこみには [daylight](../highway3d/studio.mjs) などの環境光を使います。車を単独で読み込む例では `sedan` と `van` はそれぞれ GLTFLoader の `.scene` です。下の3つの制御はそれぞれ一度だけ作ります。

```js
import { controls } from './cars3d/rig.js'
import { lamps } from './merge3d/lights.mjs'
import { bumpers } from './merge3d/impact.mjs'

const drive = controls(sedan)
const lights = lamps(sedan, 'sedan')
const damage = bumpers(van, sedan)
drive.door(1.22)   // 右前を約70度開く。0 で閉じる
lights.set({ brake: true, signal: 'both', phase: 0.1 })
damage.set(0.5)
```

`drive.turn` と `drive.steeringWheel` はラジアン、`drive.travel` は走行距離を m で指定します。ハザードの `phase` は点滅開始からの秒数です。追突量 0〜1 で金森の前がへこみ、黒いセダンの後ろには小さな擦り傷が浮きます。0に戻すと両方とも元に戻ります。

### v2.1 の検査と再生成

- [glTF Validator](out/luxury/validator.json) はエラー・警告ともに0件。[車間とランプの検査](out/luxury/checks.json) で追突量 0、0.25、0.5、0.75、1 の最短距離は約0.37 mm、ミニバンの最大のへこみは約3.74 cmです。[94台の走行検査](out/luxury/stage.json) は毎秒48回、計1,249回です。人物の検査は [こちら](../cpp_avatar/kowamote/out/checks.json) です。
- [確認ページの検査](out/luxury/review.json) は横幅390と1440ピクセルで実施しました。42枚の切り替え、4つの動きの頭出し、半速再生ができます。一覧に載っていない画像もそれぞれの出力フォルダーに残しています。
- このディレクトリから `make luxury-check` でモデル3点、表情、着座、動き、ランプ、追突、走行と確認ページを検査します。`make luxury` は車、人物、個別の画像と動画、検査結果、一覧画像を作り直します。車だけの再生成は `python3 luxury.py`、車の撮影は `node proof.cjs car` と `node proof.cjs car stage`、一覧の更新は `node luxury_sheets.cjs` です。
- 既存の道路・人物・車・昼の空を使います。車の陰影の計算順を固定し、2回の生成で GLB と座席表がバイト単位で一致することを確かめました。車の生成には Python 3、NumPy、Pillow、g++ と OpenMP を使用します。[人物側の環境](../cpp_avatar/kowamote/README.md) も必要です。画像の日本語は Noto Sans CJK JP です。

## 従来の合流セット（白いセダン）

以下の画像、秒数、三角形の数、計測値は、引数なしで呼ぶ従来のセットのものです。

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

## 1コマを書き出す時間

縦1080×1920の PNG は、5つの画角、計15回の **中央値が3.151秒** でした。各画角で最初の1回を除き、3回ずつ計測しました。車と人物の姿勢を決めるところから、影、必要なミラー、画面の描画、PNG 化、ブラウザからの受け取り、ファイル保存までを含みます。起動時のモデルと空の読み込みは除きました。

| 画角 | 本画面の描画三角形 | 中央値 | 最短〜最長 |
| --- | ---: | ---: | ---: |
| 上空 | 3,506,645 | 3.151秒 | 2.984〜3.268秒 |
| 水無瀬の車内、右ミラーあり | 1,551,639 | 3.514秒 | 3.417〜3.653秒 |
| 金森の車内、ルームミラーと右ミラーあり | 1,940,902 | 4.119秒 | 3.856〜4.162秒 |
| 追突を横から | 1,361,679 | 2.115秒 | 2.059〜2.385秒 |
| 軽の合流 | 3,345,688 | 2.906秒 | 2.685〜3.132秒 |

[全計測値](out/benchmark.json) は Chromium 158.0.8127.88、SwiftShader、利用可能な CPU 4、three.js r180、アンチエイリアスあり、影の解像度3072での結果です。表の三角形数は本画面を描いた直後の `renderer.info.render.triangles` です。画角によって見える人物や物が変わります。影とミラー用の別描画は三角形数から除いています。

## 確認したこと

- [3点の GLB](out/stats.json) は形式検査でエラー、警告ともに0件でした。作り直してバイト単位で一致することも確認しました。
- [車間と変形](out/checks.json) は26秒間を毎秒48回、両端を含めて1,249回調べました。接触する2台の接近中は別に調べ、ほかの車の平面上の外枠どうし、路肩を走る車と柵は重なりませんでした。青い後続車が前に空けた距離は 2.095 m から 6.315 m に広がります。
- 追突の瞬間はバンパーの面を縦横 1 mm 間隔で調べました。変形量 0、0.25、0.5、0.75、1 での最も近い面の間隔は約 0.2 mm です。めり込まず、画面では接して見えるようにしました。ミニバンの前は最大で約 3.74 cm へこみます。0 に戻すと頂点と法線が元に戻り、両車の傷が消えます。
- [動画の検査](out/movie.json) では MP4 を全342コマ読み直しました。最初のコマを0として、軽の左右が301と318で点き、310と327で消えました。映像と38枚の静止画も目で見て、ロゴ、実在の地名、ナンバーの文字が見えないことを確認しました。
- [確認ページの検査](out/review.json) は横幅390と1440ピクセルで行いました。画像38枚、へこみの切り替え、動画の途中再生と半速再生を確認しました。

## 作り直す時

`shorts/drive_manner/merge3d/` で実行します。確認ページや書き出し済みの画像・動画を見るだけなら準備は不要です。

| コマンド | 処理 |
| --- | --- |
| `make models` | GLB 3点を作成 |
| `make verify` | GLB、車間、へこみ、ランプ、台本 v2 用の切り替えを検査 |
| `node render.cjs --quick above minase dent100` | 指定した画角だけ縦横半分で試し撮り。保存先は `.tmp/views/` |
| `make views` | 縦1080×1920、横1600×900の JPEG を計38枚作成 |
| `make motion` | 342コマを描画して MP4 にまとめ、映像を検査 |
| `make bench` | PNG の保存時間を計測 |
| `make album` | 一覧画像と確認ページを作り、表示と操作を検査 |
| `make all` | モデル作成から確認ページまで順に実行 |

動画の描画だけが途中で止まった場合、モデル、設定、コードが同じなら `node render.cjs --motion --resume` で `.tmp/frames/` の続きを描けます。そのあと `python3 check_movie.py` で検査します。

- モデル作成には Python 3、NumPy、Pillow、OpenCV、embreex、Noto Sans CJK JP を使います。町の作成時に用意した `../town3d/.cache/packages/` と `../town3d/.cache/polyhaven/` を参照します。
- 描画と検査には Node.js 22、Playwright と Chromium、FFmpeg の libx264 と ffprobe を使います。`../cpp_avatar/staff/.cache/node_modules/` の three 0.180、@pixiv/three-vrm 3.4.2、gltf-validator を読みます。既存の車と人物、昼の空の場所は [素材表](LICENSES.md) にあります。

## 使う時の注意

追突の動きと傷の量はこの場面用の演出です。実車で同じ速度の時にどれだけへこむかを予測する用途には使えません。ミラーは後方用のカメラで描画します。遠景の車と周囲の運転手は遠目用です。路肩では停車後に人物を柵の外へ切り替えています。降車して歩く動き、通報や会話の音声、字幕を入れた本編の編集は含みません。
