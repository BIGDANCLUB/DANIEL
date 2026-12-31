# DM-023 v2　初詣の臨時駐車場

[8方向の確認画像](out/overview.jpg)　／　[門・看板の裏面・小物](out/details.jpg)　／　[舞台 GLB](out/shrine.glb)　／　[台本](../dm023/script_v2.md)　／　[事実確認](../dm023/factcheck_v2.md)

単位は m、座標は `World` 基準で (X, Y, Z) の順です。上は +Y、車の前と門の外は +Z。道路から広場を見ると、画面右が +X です。人物と車、照明、カメラ、動作クリップは入っていません。

## 読み込みと切り替え

`three` と `three/` を解決できる環境で、照明を用意した Three.js の scene に追加します。

```js
import { createSet } from './stage.mjs'

const stage = await createSet()
scene.add(stage.root)
stage.pose({ mode: 'Open' })                             // #1 元日
stage.pose({ mode: 'Open', props: ['Suitcase'] })        // #4
stage.pose({ mode: 'Onsen', props: ['Manju'] })          // #5
stage.pose({ mode: 'Open', props: ['Megaphone'] })       // #6〜7
stage.pose({ mode: 'Closed', props: ['BagA', 'BagB'] })  // #8〜22
stage.props.Goza.position.set(0, 0, 14.9)
stage.pose({ mode: 'Closed', props: ['Goza'] })          // #23〜26
// #27 各フレームで t を 0 から 1 に進める
function openGate(t) {
  stage.pose({ mode: 'Closed', gate: t, props: ['Goza'] })
}
```

各行が1つの状態です。初期値は `Open`。毎回、表示と開度を指定し直します。小物の位置と向きは保ちます。開度は `0` が閉門、`0.5` で左右45度、`1` が内側に90度開いた状態です。最後も `Closed` を使うと、正月の飾りを戻さずに開門できます。

| モード | 見えるもの | gate 省略時 |
|---|---|---|
| Open | 砂利、白ひもと杭、のぼり、門松、共通の建物と植栽 | 1 |
| Closed | ほうき目の砂利、門と竹垣の立入禁止の札、共通の建物と植栽 | 0 |
| Onsen | 温泉街と湯けむり | 神社は非表示 |

大看板と竹垣は神社の両場面にあります。門の札はそれぞれの扉の子で、開くと一緒に動きます。スズメは神社の場面で枝にいます。その他の小物は `props` に名前を指定した物だけが表示されるため、先に手に付けるか、置き場所を指定してください。

## 座標と寸法

| 対象 | 座標・使い方 |
|---|---|
| [黒いミニバン](../cars3d/out/van.glb) | (0, 0, 0)、回転なし、等倍。幅約2.34、全長約5.04。中央枠は X=±1.6、Z=±3.1。前方に横ひもはありません。 |
| 砂利の広場 | X=−21〜9、Z=−11〜11、Y=0。30×22。車と門の中心を合わせ、右側に参道を通すため、広場の中心は (−6, 0, 0)。正月は中央5枠と左6枠。 |
| 門の中心 | (0, 0, 11)。原点から11、車の前端から約8.46。扉の高さ1.251、蝶番間5。正面の札は左右各幅1.38、竹垣の札は幅1.22。 |
| GateL / GateR | 道路から見て左 (−2.5, 0, 11)、右 (2.5, 0, 11)。Y軸回転は左が正、右が負。扉の通る範囲は Z≈8.5〜11.2。人や荷物はこの範囲の外へ。 |
| 石だたみと道路 | 石だたみは X=−12〜17、Z=11〜19、奥行き8。5人で話すなら X=−2.6〜2.6、Z=12.3〜17 付近。道路は Z=19〜25.6。ござは出庫前に片づけます。 |
| Sign | 支柱の中点 (5.2, 0, 12.55)。板の中心 (5.2, 2.6, 12.55)、幅4.2、高さ3、上端4.1。両面とも正立。#18 の誇張は看板を手前、人物を奥に置いて撮れます。 |
| Torii / Hall | 鳥居 (12.6, 0, 14.45)、社殿 (12.6, 0, −20)。石の参道は X=12.6 を中心に幅4.32。竹垣の外から参拝できます。 |
| Onsen | (300, 0, 0)。石だたみはおよそ X=291〜309、Z=−5〜3。人物は (300, 0, 0) 付近で +Z 向き。湯けむりは正面寄りの撮影用の透過板です。 |

門越しのカメラは (0, 2.58, 17.65) から (0, 1.15, 10.5) に向けて縦画角33度。門の上から原点の地面が見えます。看板の正面は (5.2, 2.6, 18.35) から板の中心へ縦34度。確認画像の横縦比は1.6です。縦動画では左右の切れ方に合わせてカメラを引いてください。夕方の光と全視点は [views.mjs](views.mjs) にあります。

## 小物とスズメ

```js
const bun = stage.props.Manju
hand.add(bun)
bun.position.set(0, 0, 0)
bun.quaternion.identity()
stage.pose({ mode: 'Onsen', props: ['Manju'] })
```

| 名前 | 原点と向き |
|---|---|
| Megaphone | 握り中央。開口が +Z、口を当てる側が −Z。ホーンの中心は原点より0.145上。 |
| Suitcase | 取っ手中央、握りは X 方向。車輪を地面に付けると原点 Y≈0.676。 |
| BagA / BagB | 赤と青緑の紙ぶくろ。ひもの上端中央。底まで約0.379。 |
| Manju | まんじゅう中央、焼き印が +Y。置くときは Y=0.019。 |
| Broom | 柄の握り位置。柄の上は +Y、穂先は −Y。直立時は Y≈1.239。 |
| Goza | ござの底面中央。X方向1.6、Z方向1、上面 Y=0.011。 |
| Sparrow1 / Sparrow2 / Sparrow3 | 足元が原点。左から X=−5.17、−4.919、−4.668、共通で Y=3.321、Z=12.16。#19 は `stage.get('Sparrow1')` などで個別に移動。親の `Sparrows` を非表示にすると3羽とも消えます。翼は固定です。 |

## 再生成と検査

このフォルダで順に実行します。Python と Blender bpy 5.3.1、NumPy、Pillow、Noto Sans CJK JP、Node、Playwright を使います。Three.js と glTF Validator は既存の `../cpp_avatar/staff/.cache/node_modules` を参照します。

```sh
python3 -B shrine.py
node check.cjs
python3 -B sheets.py
```

- [shrine.py](shrine.py) は [field3d](../field3d/field.py) の鳥居・看板・持ち物の作り方を引き継ぎ、温泉街と旅行用品の関数を直接使います。[exporter.py](exporter.py) は同フォルダの書き出し処理をこの舞台用に調整したものです。[town3d のメッシュ生成](../town3d/mesh.py) と [CC0素材](../town3d/LICENSES.md) を利用しています。
- GLB 単体では正月の状態です。直接操作する場合、`Closed` と `PlateL`、`PlateR` の各ローカル Y に5を足し、`Props` の Y を0に戻します。`Open` と `Closed` の地面は重なるため、片方だけ表示してください。[stage.mjs](stage.mjs) では自動処理します。
- GLB は23,061,312バイト、全ノード合計352,890三角形。glTF Validator のエラー・警告は0件。情報5件は画像寸法が2の累乗でないことです。車の寸法は [外寸記録](../cars3d/out/geometry_checks.json) と照合しています。
- `sheets.py` は1つの描画領域で順に描き、モードと蝶番の回転を検査します。1視点だけの確認は `node probe.cjs '{"ids":[2],"w":480}'` で `.tmp/view2.jpg` に保存できます。
