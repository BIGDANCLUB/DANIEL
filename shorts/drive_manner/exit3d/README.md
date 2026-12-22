# DM-007「出口の列に 並ばない男」

[確認画像](out/overview.jpg)　｜　[動きの確認動画](out/motion.mp4)　｜　[各カメラの画像](out/views/)　｜　[素材と利用条件](LICENSES.md)

[台本 v2](../dm007/script_v2.md) と [裏取りの位置案](../dm007/factcheck_v1.md) に合わせた第7話用のセットです。黒いミニバンは最初から最後まで走行車線の中央を走ります。入口と出口の位置、距離、地名、店はこの話のための設定です。

## まず見る

- 動画は縦 9：16、24 fps、53.375秒、66カットです。台本の #12b を含みます。セリフ、音楽、警笛、声の字幕は入れていません。#13、#19、#21、#25 の札だけを動画で重ねています。標識に説明の札は描き込んでいません。
- 画の番号で見たいときは、このディレクトリで `make viewer` を実行し、表示される [確認画面](http://127.0.0.1:8707/) をブラウザで開きます。止めるときは Ctrl+C を押します。動画は3Dを読み込まずに再生できます。「このカメラの見本」から同じカメラの代表画像を別のタブで開けます。
- 「3Dで一コマずつ見る」で、同じカメラから札を外した画を確認できます。左右のボタンでカットを移り、スライダーでコマを選べます。チェックを入れると3人の仮役を制作中の VRM に切り替えます。この操作は過去話や元ファイルを書き換えません。WebGL 2 が必要です。

## ファイルと役割

| ファイル | 内容 |
| --- | --- |
| [out/exit.glb](out/exit.glb) | 道路、出口ランプ、入口の合流、白線と斜線、柵、案内板、町、木、一般道と店。道路だけを開くときは分岐の近くの原点に寄ります |
| [out/mob1_sedan.glb](out/mob1_sedan.glb) | モブ1の銀のセダン。右ハンドル、前後の席、計器、透明な前席窓 |
| [out/mob2_compact.glb](out/mob2_compact.glb) | モブ2の朱色のコンパクトカー。右ハンドル、内張り、計器、透明な前席窓 |
| [out/kei_truck.glb](out/kei_truck.glb) | モブ3の軽トラ。2人乗り、右ハンドル、正面・側面・背面の窓、荷台、低いあおり、留め具とロープ掛け |
| [out/gold_watch.glb](out/gold_watch.glb) | 金森の左腕の時計に合わせた文字盤と独立した3本の針 |
| [stage.mjs](stage.mjs) | 道路、全車、運転手、車輪、灯火を組み立てる `createSet()` |
| [motion.mjs](motion.mjs) | 連続した112秒の走行。車の位置、向き、速度、合図、ブレーキ、ライトを秒数から計算 |
| [cast.mjs](cast.mjs) | 乗員、運転姿勢、ベルト、視線、金時計。モブの差し替え口 |
| [views.mjs](views.mjs)・[mirror.mjs](mirror.mjs) | カメラ、光、鏡、静止画の代表時刻。`stills` がカメラ名と道路の秒数の対応表 |
| [edit.mjs](edit.mjs)・[out/edit.json](out/edit.json) | 動画のコマと道路の秒数を結ぶカット表。先頭は0コマ。`id` は台本番号、`name` はカメラ名、`frame` は開始コマ、`frames` は長さ、`from` と `to` は道路の秒数 |
| [out/validation.json](out/validation.json)・[out/checks.json](out/checks.json)・[out/movie.json](out/movie.json) | 新作 GLB の検査、走行と着座の検査、動画の復号結果 |

車と人の位置・動きは JavaScript で付けます。GLB には人を入れず、既存の黒とミントの車、周りの車、人物、昼の空はプロジェクト内の元の場所から読み込みます。単体の GLB の正面は +Z、上は +Y、単位は m です。

## 組み立てる

このフォルダからの相対パスで読み込みます。Three.js の読み込み設定は [viewer.html](viewer.html) の importmap と同じです。確認画面と同じ画を作る最小例です。

```js
import * as T from 'three'
import { studio } from './views.mjs'
import { atFrame } from './edit.mjs'

const renderer = new T.WebGLRenderer({ antialias: true })
renderer.setSize(1080, 1920)
document.body.append(renderer.domElement)
const view = await studio(renderer, { quality: 2688 })
const shot = atFrame(620)
view.render(shot.name, shot.t, shot.u)
```

`view.render(カメラ名, 道路の秒数, カット内の割合, オプション)` は1コマを描き、車の状態を返します。割合は0〜1で、省略すると0.5です。鏡のカメラでは先に後ろの景色を描き、鏡の表面にだけ映します。#14 ではAの光が後ろの窓とヘッドレストの間に入ります。AとBの前方カメラは左右を反転していません。

自分のシーンやカメラを使うときは、次の形で呼びます。

```js
import { createSet } from './stage.mjs'
import { daylight } from '../highway3d/studio.mjs'

const set = await createSet()
scene.add(set.root)
const sun = await daylight(scene, renderer, 2048)
const state = set.pose(36)
sun.focus([2.5, 0, -16], 35)
camera.position.set(3, 44, -16)
camera.up.set(0, 0, 1)
camera.lookAt(3, 0, -16)
set.selectLOD(camera.position, { above: true })
renderer.render(scene, camera)
```

- `set.pose(t)` は何度でも指定した時刻に戻せます。車は `set.cars.van`、`kei`、`leader`、`mob1`〜`mob3`、`A`〜`G` などで取れます。`set.sample(t)` は値だけを返し、描画を変えません。速度 `v` は m/s、`yaw` と `turn` はラジアンです。
- `set.selectLOD(camera.position)` はカメラを決めたあとに呼びます。列の一般車と通過車は遠くで軽い版に切り替わります。真上の撮影では屋根の裏の人も省けます。車内を撮るときは `above` を外します。
- `set.lights.A.result.high` は白い前照灯の強さ、`brake` は赤い制動灯、`left` と `right` は橙の左右の合図です。黒は左だけ、後続の警告は両方です。車体の外にある淡い光も灯具の周りだけで、手前の車を透かしません。
- `set.pose(t, { watchTime: 12 * 3600 })` で正午にできます。秒数は午前0時から数えます。指定がなければ #3 は11時55分ごろ、#24 は12時ごろです。予約時刻が台本にないため、寄りで分針の差が分かるように置いた仮の時刻です。針だけを変える場合は `set.watch.setTime(秒数)` を姿勢更新のあとに呼びます。単体では `Hour`、`Minute`、`Second` のローカルZ軸を時計回りに回します。

### 人物と差し替え

| 席 | 標準のファイル |
| --- | --- |
| 黒 | [金森 v2](../cpp_avatar/kanamori/out/kanamori_v2.vrm) と [運転姿勢](../cpp_avatar/kanamori/out/poses.json) |
| ミント | [水無瀬 v6](../cpp_avatar/out/minase_v6.vrm) の Drive。握りとスカートの補正を保ち、右を見るタイミングはこの回で指定 |
| モブ1〜3 | [仮の人](../merge3d/out/driver.glb)。眼鏡、髪、服を変え、目と眉でそれぞれの反応を表す。首は車が止まっている間に動かす |

動画と一覧は仮の人です。新しい3人を使うときは `createSet({ mobs: true })` または `studio(renderer, { mobs: true })` にします。読み込み先は `../cpp_avatar/mobs/out/mob1_v1.vrm` から `mob3_v1.vrm` です。1台だけの例は `createSet({ mobs: { mob2: '../cpp_avatar/mobs/out/mob2_v1.vrm' } })` です。各車の `World.userData` に腰、ハンドルの中心・軸・半径、床の高さを保存し、[モブ側の着座処理](../cpp_avatar/mobs/driver.mjs) に渡します。仮の運転手は重ねません。

声を付ける組み立てでは、話す人だけに `view.render('front', 3.5, 0.5, { faces: { van: { aa: 0.65 } } })` のように母音を渡せます。モブ版の「はぁ？」は `set.pose(t, { reaction: { cut: 8, seconds: 0.4 } })` でモブ1の発話開始から0.4秒の演技を使えます。9、10はそれぞれ2、3、12は3人一緒です。標準の仮役に発話の口はありません。差し替え後の表情と発話タイミングは [モブ3人の説明](../cpp_avatar/mobs/README.md) にあります。声の長さに合わせる際は `edit.mjs` の表示コマ数を調整し、走行の時刻から分けて扱います。

## 道路と動き

俯瞰は上が +Z、左が +X です。分岐の白い斜線の先端を Z＝0 とします。左から柵、路肩 X＝10.10〜7.00、減速車線中心 5.25、走行車線中心 1.75、追越車線中心 −1.75、中央分離帯です。直線の各車線は幅3.50mです。

- 減速車線は Z＝−360 で開き、−300 で全幅になります。列は先頭 −8 から最後尾 −224 まで8m刻みの28台です。水無瀬は前から15台目の −120 にいます。分岐後は車線と外側の柵を一緒に左へ曲げ、走った道のりで車輪を回します。
- 黒は Z＝−250 から出て、約6.05秒で水無瀬の横を通ります。6.10秒から減速して左合図を出し、約13.45秒で Z＝−34、そこから秒速1.6mで3→2→1の横へ進みます。列は21.84秒から先頭、次の車の順で2m進みます。黒の横位置は一定です。
- 約25.85秒で黒が完全に止まります。36秒の中心位置は先行車 −6、モブ1 −14、黒 −16、モブ2 −22、モブ3 −30、水無瀬 −118、列の末尾 −222 です。後続はA −31、B −55、C −81、D −98、E −114、F −135、G −153 です。
- AからGに順にブレーキが伝わり、減速中の1台につき1回、約0.28秒だけ白く点灯します。#14 はAの同じ点灯を正面と室内鏡から続けて見ます。#17 はB〜Gの点灯の前後を8コマずつつなぎます。Cが後ろに知らせ、最後尾Gが引き継ぎます。追越車線は初めから右を走っていた車だけです。
- 36.13秒に列の先頭が動き、36.19秒に黒が左合図を消し、36.55秒に黒が発進します。左は出口へ、黒はそのまま直進します。列が分かれた先は先頭から緩やかに減速し、112秒までに最後尾も斜線の先の柵を通過します。手前の予告板は −2000、−1000、−500。出口標識は分岐点、入口の合流終了は +700、距離標識は +1000、煙の看板は +1100 です。「12km」は距離標識からの残りです。次の分岐は設定上の +13000 で、今回の画の範囲外です。

## 台本ごとのカメラ

同じ時刻の別視点や、移動の途中を省くカットを含みます。#8〜10 は反応順、#22 は列の時間に戻す挿入です。#26 は最初の画へのカットです。

| 台本 | カメラ名 | 見せるもの |
| --- | --- | --- |
| 1 | opening / tail | 左の列と最後尾、右を走る黒。進行方向は上 |
| 2 | mint / minase | 前後を挟まれたミントの軽と水無瀬 |
| 3 | front / grip / watch | 前を向く金森、両手、左の金時計 |
| 4 | fly / flank | 列の横を抜ける黒を後ろと横から追う |
| 5 | window / minase | 水無瀬の右窓を通り抜け、視線が前に戻る |
| 6 | brakes / amber | 赤い制動灯と左だけの橙の合図 |
| 7 | creep / plead | 軽トラの横と左の助手席越し |
| 8 | sedanMirror / mob1 | 銀の右ミラーに近づく黒、運転席の顔 |
| 9 | compact / mob2 | 小型車の外と右窓越し |
| 10 | truckBack / mob3 | 低いあおりと右窓越し |
| 11 | front / leftMirror / creep | 前と左ミラー、黒は小型車の横へ |
| 12 | blink1 / blink2 / blink3 | 同じ大きさに寄った3人の小さな首振り |
| 12b | roll / creep | 先頭から少しずつ進む列 |
| 13 | wheelStop / stop / delay | 止まるタイヤ、空いた前方、流れる右車線、Aのブレーキ |
| 14 | approach / flashA / mirror | Aの前方、前照灯、黒の室内鏡 |
| 15 | cab / lineStop / panic | 大型Bの前方、残った車間と金森 |
| 16 | minase / warning / hazards | 水無瀬の右前に赤と橙、最後尾 |
| 17 | flashB 〜 flashG / stopped / clear | 短い光をつなぎ、止まった後続と空いた前を見せる |
| 18 | go / miss | 左合図が消え、出口板が左に流れる |
| 19 | leave / fork | 斜線の真上で進路が分かれる |
| 20 | ramp / shock | 黒は本線を前進、金森は前向き |
| 21 | distance / twelve | 距離標識の全体から雪葉原までの距離へ |
| 22 | mintExit / mintRamp / relief | 列の順番どおりにランプへ進む軽 |
| 23 | shop / passShop | 柵の外の店と助手席側へ流れる煙の看板 |
| 24 | later / regret | 針の進んだ時計と泣きそうな顔 |
| 25 | alone | 広い本線の黒が小さくなる固定カメラ |
| 26 | opening | 冒頭の俯瞰に切り替え |

### 舞台と席を確認するためのカメラ

[代表画像](out/views/) には動画に入れていない角度もあります。ファイル名から末尾の `.jpg` を外すと、そのままカメラ名になります。

| 対象 | カメラ名 |
| --- | --- |
| 手前の予告板と分岐点の出口標識 | advance2km / advance1km / advance500m / exitBoard |
| 減速車線の始まり、分岐の柵と白い斜線、入口の合流終了 | taper / hatching / mergeEnd |
| 28台目まで出口の分岐を抜けたところ | lastExit |
| 3人のハンドルと両手を助手席から見る | sedanCabin / compactCabin / truckCabin |
| 軽トラの前と荷台 | truck / lorryBed |
| 室内鏡の消灯と点灯の比較 | mirrorOff / mirror |

## 再生成と検査

このディレクトリで実行します。Python 3、NumPy、Pillow、OpenCV、[town3d の Embree 環境](../town3d/)、Noto Sans CJK JP、Node.js、Playwright と Chromium、FFmpeg と ffprobe を使います。Three.js、three-vrm、glTF Validator は `../cpp_avatar/staff/.cache/node_modules/`、CC0 の画像は `../town3d/.cache/polyhaven/` にあるものを使います。Makefile は順次実行です。Linux では利用できる CPU のうち最後の2つまでに制限します。

| コマンド | 内容 |
| --- | --- |
| `make models` | 道路、車3台、金時計の GLB を作る |
| `make verify` | glTF Validator と実際の車体寸法を使った走行検査 |
| `make views album` | 全カメラの代表画像と一覧 |
| `make motion` | 確認動画とカット表。途中の JPEG は `.tmp/frames/` に置く |
| `make resume` | 入力素材、動き、カメラを変えずに中断箇所から再開 |
| `make encode` | 連番画像を再利用して札と動画を書き出す |
| `python3 review.py clean` | 連番画像がある時に札を外して同じ動画ファイルに書き出す |
| `make review test-viewer` | 動画を全コマ復号し、ローカル確認画面の切り替えを検査 |
| `make test-mobs` | 差し替え用の3人を読み、別に着座、1人ずつと同時発話の口の動きを検査し、右窓から試写する。画像は `.tmp/mobs/` に入る |

走行検査は0〜112秒を毎秒60回、計6,721時点で調べます。地面に投影したミラー込みの車体を四角で囲み、車ごとの向きに合わせて重なり、車線の端、斜線の両側、後退の有無を調べます。発光や接地影は車体の外寸から除きます。停止時の黒の鼻先は Z＝−13.455m、ミラーから左の破線の塗装まで約0.45mです。後続の最小車間は約9.98mです。これらは演出上の値です。

着座検査は代表姿勢で頭の高さ、ハンドル付近の頂点、ベルト、二重乗車の有無を見ます。衣服とベルトの全三角形の交差検査や、収録した音声との口の同期は本セットの検査範囲外です。確認動画用の連番は納品物には含めません。
