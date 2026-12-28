# DM-017 給油所・路肩・救援車・小物

[8画角の一覧](out/overview.jpg) ／ [個別の確認画像](out/views/)

単位は m、上は +Y です。ファイルごとの三角形数は同じメッシュを配置した回数も含みます。価格は切り替え用の2組をともに数えています。

| ファイル | MB（10進） | 三角形 | 材質 |
| --- | ---: | ---: | ---: |
| [station.glb](out/station.glb) | 20.44 | 938,560 | 45 |
| [roadside.glb](out/roadside.glb) | 7.53 | 111,782 | 15 |
| [rescue.glb](out/rescue.glb) | 4.35 | 147,742 | 27 |
| [props.glb](out/props.glb) | 3.91 | 112,371 | 25 |

## 給油所

- x = 0 と 7 の島は z = 0 を中心に長さ 5.5、幅 1、高さ 0.16。給油面は左右にあり、ノズルは各面に3本。車は x = −2.6、2.6、9.6 に、前を −Z に向けて置きます。給油場は y = 0。屋根本体の下面は y = 4.6 で、吊り看板と照明はその下です。
- `PriceTower` は (−8.5, 0, −7)。両面の価格は子の `Price205` と `Price175` で切り替えます。**同じ場所に重ねてあるので、読み込み直後に片方を非表示にします。**
- 単体表示用の空は `Sky` です。半径365 mの内向きの半球です。撮影時は下の例のように非表示にすると `daylight` の空が見えます。

```js
import { setPrice } from './placement.mjs'
station.getObjectByName('Sky').visible = false
setPrice(station, 205) // 最後のカットは 175
```

## 路肩と救援車

路肩は中心が立ち位置です。道路は −Z、ガードレールの基準は z = −1.8。既存の高速に重ねる場合は [placement.mjs](placement.mjs) の `placeRoadside(exit, verge)` で、未配置の2つのシーンを合わせられます。位置は (11.98, 0.028, −162)、Y 回転は +π/2 です。読み込んだ道路の柵の該当部分を差し替え、植え込みを少し奥へずらします。元の GLB は変更しません。既存の演出で同じ調整を済ませている場合は、重ねて呼ばないでください。

救援車は前が +Z、長さ 5.619、ミラー込みの幅 2.568、回転灯込みの高さ 2.711。黄色灯の `Beacon` はレンズと発光部の組です。点滅を付ける場合は子の発光材質を複製して明るさを調節できます。前後輪は `Wheel_R_1713Front`、`Wheel_L_1713Front`、`Wheel_R_1548Rear`、`Wheel_L_1548Rear`。回転軸はローカルXです。

## 小物

小物は原点で重ねて保管しています。Three.js の `getObjectByName` で必要なものを取り出してください。確認画像 h では比較しやすいように並べ直して拡大率も変えています。

| ノード | 基準 |
| --- | --- |
| Triangle、Can、Cone | 底面中央 |
| Nozzle | グリップ中央。口は −Z 側 |
| Ticket、Bill | 紙の中央。文字面は +Z |
| Meter | 幅 0.42、正面は +Z。子の FuelNeedle は Z 回転、FuelLamp は表示と非表示を切り替えられます |
| Heater | 幅 0.30、正面は +Z。子の HeatKnob は右の赤い目盛りが初期位置です。Z 回転を増やすと青い側に動きます |

## 再生成と確認

Blender の bpy で頂点、面、属性、材質スロットを作り、[jam3d](../jam3d/cross.py) と同様に [town3d](../town3d/mesh.py) の出力処理を使います。各ファイルは検証後に置き換えます。`gas3d` で次を実行します。

```bash
nice -n 16 taskset -c 1 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 sh -ec '
  python station.py
  python roadside.py
  python rescue.py
  python props.py
  node views.cjs abcdefghjklmnpq
  python verify.py
'
```

a〜e は指定の給油所5画角、f は高速に置いた草地、g は救援車、h は小物です。j は175円、k はサービスルーム、l は荷台、m と n は計器とエアコン、p は島、q は内蔵の空です。f と g の高速は [exit3d](../exit3d/LICENSES.md) を撮影時に読み込んでいます。

## 素材

- 既存の [素材表](../oneway3d/LICENSES.md) にある Poly Haven の CC0 素材から Clean Asphalt、Concrete Floor 01、White Plaster 02、Oak Wood Planks、Japanese Zelkova Bark、Kloofendal 48d Partly Cloudy を使用。出典と作者は同表に記載されています。
- 植栽と自販機は [town3d](../town3d/LICENSES.md)、丸ふたは [oneway3d](../oneway3d/LICENSES.md)、駐車場の一般車・救援車の車輪と昼光は [highway3d](../highway3d/LICENSES.md) の部品を使っています。会社名やロゴは入れていません。
- 日本語は Noto Sans CJK JP（SIL Open Font License 1.1）で描いた画像です。フォント本体は含みません。請求書は台本と裏取りに合わせた架空の料金例です。

