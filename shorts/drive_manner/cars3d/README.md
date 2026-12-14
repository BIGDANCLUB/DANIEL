# 案1「白線と、最後のひとつ」の車

[原画と縦構図の比較](out/comparison.png) ・ [3台の外観と運転席](out/overview.jpg) ・ [2人の運転姿勢](out/drivers.jpg) ・ [駐車の前後](out/parking.jpg)

各 GLB は車だけで使えます。外装・内装・タイヤの材質とテクスチャを入れました。全車が右ハンドルで、ロゴ、エンブレム、車名はありません。前後のプレートは無地です。

| 車 | 乗車定員 | 設計上の幅 × 高さ × 長さ | 1台分の三角形数 | 重複を除いた三角形数 | ファイル容量 |
| --- | --- | --- | ---: | ---: | ---: |
| [金森の黒いミニバン](out/van.glb) | 3列6席 | 1.890 × 1.937 × 4.980 m | 623,297 | 521,633 | 16.82 MB |
| [水無瀬のミントの軽](out/kei_mint.glb) | 2列4席 | 1.474 × 1.717 × 3.380 m | 573,547 | 461,899 | 14.64 MB |
| [待っている黄色の軽](out/kei_yellow.glb) | 2列4席 | 1.474 × 1.717 × 3.380 m | 573,547 | 461,899 | 14.64 MB |

タイヤとホイールの形を4輪で共有しています。1台分の数は4輪すべてを数えています。glTF Validator の表示は重複を除いた数です。軽の2台は同型で、白い屋根と丸いライトが共通です。

## カットを選ぶ

[個別の PNG](out/views/) は three.js で GLB を読み、Playwright の Chromium で描画しました。黒い車の縦構図は 1080 × 1920、横構図は 1800 × 1200 です。比較画像の左側に指定の原画を使いました。右側の背景は昼の庭を撮った HDRI です。

| 画角 | 黒いミニバン | ミントの軽 | 黄色の軽 |
| --- | --- | --- | --- |
| 正面 | [正面](out/views/van_front.png) | [正面](out/views/kei_mint_front.png) | [正面](out/views/kei_yellow_front.png) |
| 斜め前 | [斜め前](out/views/van_angle.png) | [斜め前](out/views/kei_mint_angle.png) | [斜め前](out/views/kei_yellow_angle.png) |
| 運転席側の横 | [横](out/views/van_side.png) | [横](out/views/kei_mint_side.png) | [横](out/views/kei_yellow_side.png) |
| 後ろ | [真後ろ](out/views/van_rear.png) ・ [斜め](out/views/van_back.png) | [真後ろ](out/views/kei_mint_rear.png) ・ [斜め](out/views/kei_mint_back.png) | [真後ろ](out/views/kei_yellow_rear.png) ・ [斜め](out/views/kei_yellow_back.png) |
| 真上 | [真上](out/views/van_top.png) | [真上](out/views/kei_mint_top.png) | [真上](out/views/kei_yellow_top.png) |
| 車内 | [運転席](out/views/van_interior.png) ・ [前席](out/views/van_seats.png) ・ [後席](out/views/van_rows.png) | [運転席](out/views/kei_mint_interior.png) ・ [前席](out/views/kei_mint_seats.png) ・ [後席](out/views/kei_mint_rows.png) | [運転席](out/views/kei_yellow_interior.png) ・ [前席](out/views/kei_yellow_seats.png) ・ [後席](out/views/kei_yellow_rows.png) |
| 開いたドアと切った前輪 | [運転席側](out/views/van_door.png) | [運転席側](out/views/kei_mint_door.png) | [運転席側](out/views/kei_yellow_door.png) |

- 冒頭の [白線をまたぐ縦構図](out/views/van_hero.png) と [グリルの寄り](out/views/van_close.png)
- 金森の [窓越しの表情](out/views/van_ride.png) と [助手席から見た金時計](out/views/van_through.png)、水無瀬の [運転席](out/views/kei_mint_driver.png)
- [黒いドアの映り込み](out/views/van_paint.png) と [ホイール](out/views/van_wheel.png)
- 32.5秒からの [停め直す前](out/views/van_before.png) と [停め直した後](out/views/van_after.png)、[正面からの大きさ比べ](out/views/van_lineup.png)

駐車場の俯瞰では、確認用に1枠の幅を 2.5 m としました。実際の配置ではミラーのぶんも空けてください。ミラー、アンテナ、プレートを含む、閉扉時の外側の端から端までは、黒い車が約 2.342 × 1.962 × 5.044 m、軽が約 1.896 × 1.856 × 3.450 m です。[各軸の最小値と最大値](out/geometry_checks.json)も記録しています。

## 人物を座らせる

[seats.json](out/seats.json) の `cars.van`、`cars.kei_mint`、`cars.kei_yellow` に座席・ハンドル・ヒンジ・車輪の位置があります。単位は m、座標は車体中央の地面を原点とする車両内の XYZ 順です。上は +Y、前は +Z、進行方向に向かって右は −X です。

| 車 | 運転席の腰の基準点 `driver_hip` | ハンドル中心 `steering_center` | 車内の床の高さ `floor_y` |
| --- | --- | --- | --- |
| 黒い車 | [−0.438, 0.759, 0.175] | [−0.438, 1.114882, 0.660294] | 0.325 |
| 軽の2台 | [−0.338, 0.704, 0.048] | [−0.338, 1.002950, 0.455475] | 0.258 |

1. 人物の全体倍率を 1 に保ち、運転ポーズを先に適用します。水無瀬は VRM 内の Drive のフレーム36、金森は付属の drive から足と靴の角度を調整しました。実装は [pose.js](pose.js) にあります。
2. 腰のボーン `hips` が `driver_hip` に来るよう、人物全体を平行移動します。腰の位置と座面は高さが違います。各席の腰は `seats[].hip`、座面上部の目安は `seats[].cushion_top` です。
3. 人物、着用中のベルト、車を共通の親に入れて走らせます。頭や手足の位置は [金森](out/van_fit.json) と [水無瀬](out/kei_mint_fit.json) に記録しました。足元から床までの計算上の差は金森が約 0.99 mm、水無瀬が約 0.80 mm です。

髪のいちばん高い所から真上の内張りまでの距離は、金森が約 20.1 cm、水無瀬が約 18.3 cm です。この実測値は `verticalClearanceAtCrown`、設計上の全高との差は `clearanceToNominalRoof` です。ハンドルの握り部分と手の近くの頂点を比べると、2人とも左右それぞれの最も近い点の間隔は 1 mm 未満でした。`nearestGripVertexDistance` に記録しています。

人物と着用中のベルトは確認用のシーンで組み合わせました。空車の GLB には座席横のバックルと柱側のベルトが入っています。姿勢を大きく変えたときは、服、ベルト、指とハンドルの重なりを確認してください。

## three.js で動かす

[rig.js](rig.js) の関数は GLTFLoader で読み込んだ各車の `gltf.scene` を受け取ります。角度はラジアンです。以下は動作を確認するための例です。

```js
import { controls } from './rig.js'

const drive = controls(gltf.scene)
const rad = Math.PI / 180
drive.door(62 * rad)
drive.door(0)
drive.turn(-20 * rad, -17 * rad)
drive.steeringWheel(1.2)
drive.travel(1.5)
```

- `Door_R` は右前ドアです。Y軸の正の向きに開きます。窓、ミラー、内張り、取っ手も一緒に動きます。通常の確認角度は62度です。左前の `Door_L` は逆向きに開きます。
- `turn` は右前輪と左前輪の順です。引数が1つなら左右同角です。マイナスで右へ切れます。確認範囲は左右25度です。
- `travel` には出発点からの符号付き走行距離を m で渡します。4輪の回転角が決まります。車体の移動と進行方向はシーン側で設定します。ハンドルも `steeringWheel` で独立して傾いた軸のまわりを回せます。
- 動く部品はそれぞれの回転中心に置いた独立ノードです。アニメーションのキーは入れていません。後席のドア、荷室、ボンネットは固定です。

## 造形と仕上げ

Python と NumPy で車体の断面をつなぎ、フェンダー、ドア、ガラス、屋根の曲面を作りました。黒い車は9段のグリルの面ごとに角度を変え、左右のライトに3つずつ光学部品を置きました。20本のスポーク、ブレーキ、ゴムの溝、ワイパーも立体です。車内にはメーター、ダッシュボード、ペダル、シートの縫い目まで入れました。

塗装は glTF の金属度・粗さと `KHR_materials_clearcoat` を使っています。布の織り目や樹脂の細かな凹凸は数式で作った法線マップです。部品が重なる場所の陰は C++ で256方向から測り、遮蔽用のテクスチャに入れました。黒い塗装とメッキの反射を出すには、使用するシーンでも `scene.environment` に HDRI などを設定してください。[使用素材とライセンス](LICENSES.md)に光と路面の出どころを記載しました。

ガラスは半透明と反射で表現し、屈折は簡略化しています。鏡には周囲の環境マップが映ります。走行中の後続車は動的に映りません。車体下の機構やエンジン内部は省略しています。見た目を優先した高密度の形状なので、3台を同時に使う場合は描画負荷に注意してください。

## 再生成と検査

このフォルダで実行します。必要なものは Python 3、NumPy、Pillow、g++ と OpenMP、curl、Node.js、Playwright と Chromium、three.js、glTF Validator です。検証した環境は Node.js 22、Playwright 1.63、three.js 0.180、glTF Validator 2.0.0-dev.3.10 です。three.js と Validator はローカルの `.cache/view/node_modules`、既存の `../cpp_avatar/.cache/view/node_modules`、通常の Node.js モジュールの順で探します。確認画像には指定の VRM、ポーズ、原画、日本語フォントも使います。

```sh
make models
make preview
make check
```

- `make models` は3台の GLB と JSON を書き出します。生成処理は [cars.py](cars.py) から始まります。
- `make preview` は Poly Haven の照明と路面を `.cache/light` に取得し、形式・形状・可動部を検査しながら45枚の PNG と4枚の比較画像を作ります。取得済みの配布ファイルはハッシュで照合します。
- `make check` は GLB・座席の整合性、車輪まわり、形式、既存の乗車記録と画像を確認します。車輪まわりは左右前輪を −25、−15、0、15、25度に切り、後輪は直進の状態で車体とタイヤの重なりを近似的に調べます。すべての動きについて衝突を保証する検査ではありません。
- 1枚だけ作り直す例は `node render.cjs van hero` です。画像を更新したら `make sheets` で比較画像に反映できます。
