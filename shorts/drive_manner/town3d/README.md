# 喫茶 葉あかりとハアカリパーク

[台本 v3「傷を嫌って 2台分とめる男」](../scripts_v3.md) の舞台です。喫茶店前の6枠がフラップ式のコインパーキングになりました。運営名と料金は架空です。

[動きの確認動画（無音、約12秒）](out/lot_motion.mp4) ・ [駐車場の主な8枚](out/parking/preview.jpg) ・ [店と街の8枚](out/preview.jpg) ・ [全48枚の確認ページ](out/index.html)

| ファイル | 使い方 |
| --- | --- |
| [out/town.glb](out/town.glb) | 駐車場と店、道路、街並み、空、小道具、室内灯。三角形696,954枚、約51.6 MB |
| [out/kei_yellow_beginner.glb](out/kei_yellow_beginner.glb) | 若葉マーク付きの軽。前後のマークはそれぞれ `Wakaba_Front` と `Wakaba_Rear` |
| [out/layout.json](out/layout.json) | 位置、回転軸、精算機の画面、車と人物の配置、プリンの移動先、カメラ、太陽の方向 |
| [out/parking/](out/parking/) | ルールと料金の看板、液晶4枚、タイマー。日本語は画像に描いてあるので表示側のフォントは不要 |
| [out/day.hdr](out/day.hdr) | 確認撮影用の昼の環境光 |
| [LICENSES.md](LICENSES.md) | 素材の出どころ、作者、加工内容、標識の参照先 |
| [統計](out/stats.json) ・ [配置と寸法](out/checks.json) ・ [町の形式](out/validation.json) ・ [軽の形式](out/kei_yellow_beginner_validation.json) | 配置や床下のすき間、glTF Validator の結果 |

## 台本に合わせて見る

| カット | 確認画像 |
| --- | --- |
| 0、6、11 | [全景](out/lot_wide.jpg) ・ [入庫後5分と1台1枠](out/lot_sign.jpg) ・ [料金看板](out/lot_rate.jpg) |
| 2 | [上から見た白線](out/lot_overhead.jpg) ・ [ミニバンのロック前](out/lot_van_before.jpg) ・ [ロック後](out/lot_van_after.jpg) |
| 13 | [切り返しの位置](out/lot_turn.jpg) ・ 軽の [前](out/lot_front.jpg) と [後ろ](out/lot_rear.jpg) ・ 若葉マークの [前](out/lot_mark_front.jpg) と [後ろ](out/lot_mark_rear.jpg) |
| 14、15 | [3:58](out/parking/timer_238.png) ・ [4:40](out/parking/timer_280.png) ・ [5:00](out/parking/timer_300.png) |
| 16 | 板だけの [下](out/lot_flap_down.jpg) と [上](out/lot_flap_up.jpg) ・ 正面からの [前](out/lot_low_before.jpg) と [後](out/lot_low_after.jpg) ・ [3番](out/lot_lock_3.jpg) → [4番](out/lot_lock_4.jpg) |
| 18、19 | [精算機と料金看板](out/lot_station.jpg) ・ [精算機](out/lot_meter.jpg) ・ [ボタンと投入口](out/lot_keypad.jpg) ・ [番号入力](out/lot_screen_input.jpg) → [3番](out/lot_screen_3.jpg) → [4番](out/lot_screen_4.jpg) → [精算完了](out/lot_screen_thanks.jpg) |

### ロック板と精算機を動かす

町と車は別々に読み込みます。黒い車は [van.glb](../cars3d/out/van.glb) を `blocking.straddle` に置きます。黄色い軽は `blocking.turning` が切り返しの1コマ、`blocking.beginner` が前後を見比べる位置です。車を走らせる動きと音は付けていません。

初期状態は6枚とも下です。各枠の `bays[].numberSign` に札と路面番号、`bays[].lock` に装置と蝶番の位置があります。`Lock_3` は固定部で、子の `Flap_3` が可動部です。1〜6番を独立して動かせます。板の回転はローカルX軸まわりに 0 から +0.58 rad です。蝶番は既に板の原点にあります。板を上げるとゴムの先が地上約16.3 cmになります。

精算機は1番枠の外側です。`coinParking.meter` が本体、`display` が液晶、`coinParking.signs` が店先と精算機上の看板です。位置はワールド座標です。精算機と料金看板の向きは形状に反映済みです。

Three.js で [parking.js](parking.js) を使う例です。`town` は GLTFLoader の読み込み結果です。第3引数にはブラウザから見た `layout.json` のあるフォルダを末尾の / まで指定します。

```js
import { parking } from './parking.js'

const lot = parking(town.scene, layout, './out/')
await lot.preload()

// カット16の開始時を0秒として、毎フレーム呼び出す
function frame16(seconds) {
  lot.cue(seconds)
}

// カット18の表示を切り替えるときに呼び出す
await lot.display('3')
```

- `cue(t)` は3番を0秒から、4番を0.57秒から、各0.48秒かけて上げます。この間隔は確認用に設定しました。変更箇所は `coinParking.cue16` です。`cue(0)` で両方を戻せます。1枚ずつなら `lot.lift(3, 0.5)` で3番だけを半分上げます。GLB内のアニメーションキーは使いません。
- `display` の引数は `'input'`、`'3'`、`'4'`、`'thanks'` です。最初の画面はGLBに入っています。差し替えには `out/parking/screen_*.png` を使います。直接設定する場合は `Meter_screen` の `map` と `emissiveMap` の両方に同じ画像を指定します。色空間はsRGB、`flipY` は `false` です。
- [parking_stage.js](parking_stage.js) が確認撮影時の車と板の配置を担当します。見本の動画ではタイマーだけを画面に重ね、板は3方向から同じ時刻の3Dシーンを撮っています。

### タイマーの使い方

[透明背景のPNG全63枚](out/parking/timer.zip) を展開し、連番で読み込みます。画像は660×321ピクセルで、ファイル名の数字は入庫からの秒数です。238が3:58、280が4:40、300が5:00です。最後だけ赤に変わります。実時間で使うなら1枚を1秒間、早送りなら各画像を短く表示してください。

`python parking_print.py` で `out/parking/` に全63枚とZIPを作り直せます。動画への合成例は [motion.py](motion.py) にあります。1枚だけ作るときは、次のように秒数を指定します。

```python
from parking_print import timer

timer(275).save("out/parking/timer_275.png")  # 4分35秒
```

## 配置

1単位は1 mです。Three.js の座標で Y が上、Z の正方向が店から前の道、X の正方向が道路から見て右です。玄関の中央を通る白線の延長上で、路面の高さが原点です。路面は Y = 0、店先は 0.114、店内の床は 0.145 です。

道路側から店に向かって左から1〜6番です。幅2.5 m、奥行5 m、中心はすべて Z = 4.8 です。奥端は Z = 2.3、手前は Z = 7.3 です。全長5 mのミニバンの手前にも白線が残るよう、区切り線の先端をさらに42 cm、Z = 7.72まで延ばしています。

| 枠 | 中心 X | 配置の例 |
| --- | ---: | --- |
| 1 | −6.25 | 水無瀬の軽を置く例 |
| 2 | −3.75 | 空き |
| 3 | −1.25 | 停め直した後に次の車が入る枠 |
| 4 | 1.25 | 金森の車が収まる枠 |
| 5 | 3.75 | 空き |
| 6 | 6.25 | 空き |

`blocking` の位置は車体中央の真下の路面です。車の前を +Z に合わせてから、Y軸まわりに `yaw` 度回します。カット2では金森の車を `straddle` の [0, 0, 4.8] に置きます。旧台本での停め直しは `corrected` の [1.25, 0, 4.8] です。次の車の待機位置は `waiting` にあります。車の原点が車軸やバンパーにあるモデルでは車体中心との差を加味してください。

[人物の確認画](out/views/cast.png) は大きさを見るため、2人を白線の両側に立たせています。`actors` はこの確認画専用です。車を置くカットでは水無瀬の位置に `minaseAtDriverDoor` を使えます。人物と車を舞台のGLBへ組み込んでいません。

## カメラと小道具

`cameras` にある `position` と `target` はワールド座標、`verticalFov` は縦画角の度数、`aspect` は幅と高さの比です。空の半径が132 mあるため遠クリップは190 mにしています。

| カット | 主なカメラ |
| --- | --- |
| 冒頭の白線、ドラレコ | [line](out/views/line.jpg) ・ [dash](out/views/dash.png) |
| 停め直し、敷地全体 | [after_parking](out/views/after_parking.jpg) ・ [overview](out/views/overview.png) ・ [aerial](out/views/aerial.jpg) |
| 入店とルール | [entrance](out/views/entrance.png) ・ [bell](out/views/bell.jpg) ・ [parking_rule](out/views/parking_rule.jpg) ・ [notice](out/views/notice.jpg) |
| 店員の目線 | [staff_view](out/views/staff_view.jpg) ・ [window](out/views/window.png) ・ [from_till](out/views/from_till.jpg) |
| 最後のひとつ | [through_glass](out/views/through_glass.jpg) ・ [showcase](out/views/showcase.png) ・ [pudding](out/views/pudding.png) ・ [cherry](out/views/cherry.jpg) ・ [sold](out/views/sold.jpg) |

Three.js で `town` を GLTFLoader の読み込み結果、`layout` を JSON として使う例です。初期状態では限定品はケース上段に1皿です。

```js
const view = layout.cameras.pudding
const [w, h] = view.aspect
const camera = new THREE.PerspectiveCamera(view.verticalFov, w / h, view.near ?? 0.036, 190)
camera.position.fromArray(view.position)
camera.lookAt(...view.target)

const d = layout.dessert
town.scene.getObjectByName(d.node).position.fromArray(view.served ? d.served : d.case)
town.scene.getObjectByName(d.soldOutNode).rotation.y = view.served ? d.soldOutRotationY : 0
```

- `Dessert` が皿ごとの移動用です。`Dessert_custard` はプリンとトッピング、`Spoon` はスプーンです。カメラの `served` が真のときに窓側のテーブルに移し、`Last_card` を半回転させると「完売」になります。店外の黒板は入店時の内容を保ちます。
- `Entrance_door` の原点は左の蝶番です。Y軸に負の角度で回すと外側に開きます。`Door_bell` は別ノードです。動きと音は付けていません。
- ガラスと反射はレンダラーによって変わります。GLBには空、101枚の画像、4つの点光源を収録しました。昼の環境光、太陽と影、窓とケースの補助光、周囲の映り込みとピントの処理は [studio.js](studio.js)、[penumbra.js](penumbra.js)、[lens.js](lens.js) にあります。GLB単体のビューアでは明るさが確認画像と変わります。

## 作り方と確かめ方

Python で形状を組み、[mesh.py](mesh.py) で glTF 2.0 のバイナリにします。法線と接線を作り、近くの物が光を遮る量を Embree で求めて頂点色に焼きました。路面には全体の汚れや塗装と、細かな凹凸を別々のUVで載せています。看板の文字は描画済みなので、表示側に日本語フォントは不要です。遠くの建物は外観中心、街路樹は枝と葉の束を組み合わせた作りです。

現在のコンテナで `shorts/drive_manner/town3d/` に移動して実行するコマンドです。

```sh
make build
make verify
make views
make motion
make album
```

- `make build` は Poly Haven の元画像の不足分と、必要なら計算ライブラリ embreex をこのディレクトリの `.cache` に取得します。ビルドには Python 3.13、NumPy、Pillow、OpenCV、requests、Noto CJK を使いました。車は `../cars3d/out/kei_yellow.glb` を読み、元データを残して前後に標識を追加します。元画像が揃っていれば `python build.py` でオフライン生成できます。
- `make verify` は GLB の頂点と画像を読み直し、白線、車止め、車体を置く空間、店内からの視線、皿とスプーンの間隔を調べます。全長5 m、全幅1.91 m、ホイールベース3.02 mなどの仮定は [checks.json](out/checks.json) にあります。さらに [parking_checks.py](parking_checks.py) で全6枚の板を49段階で調べます。3番と4番では、静止した実際の `van.glb` の床下と板が通る範囲を比べます。走行中の接触は検査していません。軽は元のバイナリ部分と前後の標識、精算機は画面4種、タイマーはZIPの63枚を検査します。
- `make views` は Node.js 22、Three.js r180、Playwright の Chromium を使います。プロジェクトにある描画ライブラリと人物を読み、画像と一覧を再生成します。ライブラリのキャッシュがない場合は、このディレクトリ内にのみ取得します。
- 一部のカメラだけ試すときは `node render.cjs draft dash entrance pudding` で `.tmp/` に小さく書き出せます。`node render.cjs final dash` は該当の本番画像だけを更新します。確認ページの再生成は `make album` です。
- `make lot-views` は駐車場の24枚だけを `out/lot_*.jpg` に出力します。個別の例は `node render.cjs lot lot_lock_3 lot_lock_4` です。町の既存の24枚は `out/views/` にあります。
- `make motion` では静止画を作った後に、動画用の板の動きと精算画面を追加撮影し、FFmpeg の libx264 で無音の `out/lot_motion.mp4` を作ります。縦1080×1920、25 fpsです。素材を更新したら `make album` で一覧と見本の画像を更新できます。
