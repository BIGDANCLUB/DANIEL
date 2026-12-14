# 喫茶 葉あかり

[案1「白線と、最後のひとつ」](../scripts.md) 用の昼の舞台です。[主な8枚](out/preview.jpg) と [全24枚の確認ページ](out/index.html) を用意しました。確認ページはファイルをローカルで開けます。

| ファイル | 中身 |
| --- | --- |
| [out/town.glb](out/town.glb) | 喫茶店、駐車場、道路と街並み、空、小道具、室内灯。三角形550,268枚、約41.1 MB |
| [out/layout.json](out/layout.json) | 6枠の中心と境界、車止め、配車案、人物の位置、プリンの移動先、24画角のカメラ設定、太陽の方向 |
| [out/day.hdr](out/day.hdr) | 確認撮影用の昼の環境光 |
| [out/views/](out/views/) | 主要7枚は1080×1920のPNG。別角度17枚は長辺1920のJPEG |
| [LICENSES.md](LICENSES.md) | 素材の配布元、作者、取得データ、変更内容 |
| [統計](out/stats.json) ・ [寸法と視線の検査](out/checks.json) ・ [glTFの検査](out/validation.json) | メッシュごとの枚数、GLBのハッシュ、検査条件と結果 |

## 配置

1単位は1 mです。Three.js の座標で Y が上、Z の正方向が店から前の道、X の正方向が道路から見て右です。玄関の中央を通る白線の延長上で、路面の高さが原点です。路面は Y = 0、店先は 0.114、店内の床は 0.145 です。

道路側から店に向かって左から1〜6番です。幅2.5 m、奥行5 m、中心はすべて Z = 4.8 です。奥端は Z = 2.3、手前は Z = 7.3 です。全長5 mのミニバンの手前にも白線が残るよう、区切り線の先端をさらに42 cm、Z = 7.72まで延ばしています。

| 枠 | 中心 X | 案1の使い方 |
| --- | ---: | --- |
| 1 | −6.25 | 水無瀬の軽を置く例 |
| 2 | −3.75 | 空き |
| 3 | −1.25 | 停め直した後に次の車が入る枠 |
| 4 | 1.25 | 金森の車が収まる枠 |
| 5 | 3.75 | 空き |
| 6 | 6.25 | 空き |

`blocking` の位置は車体中央の真下の路面です。車の前を +Z に合わせてから、Y軸まわりに `yaw` 度回します。冒頭は金森の車を `straddle` の [0, 0, 4.8] に置きます。停め直しは `corrected` の [1.25, 0, 4.8] です。次の車の待機位置は `waiting` にあります。車の原点が車軸やバンパーにあるモデルでは車体中心との差を加味してください。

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
- ガラスと反射はレンダラーによって変わります。GLBには空、76枚の画像、4つの点光源を収録しました。昼の環境光、太陽と影、窓とケースの補助光、周囲の映り込みとピントの処理は [studio.js](studio.js)、[penumbra.js](penumbra.js)、[lens.js](lens.js) にあります。GLB単体のビューアでは明るさが確認画像と変わります。

## 作り方と確かめ方

Python で形状を組み、[mesh.py](mesh.py) で glTF 2.0 のバイナリにします。法線と接線を作り、近くの物が光を遮る量を Embree で求めて頂点色に焼きました。路面には全体の汚れや塗装と、細かな凹凸を別々のUVで載せています。看板の文字は描画済みなので、表示側に日本語フォントは不要です。遠くの建物は外観中心、街路樹は枝と葉の束を組み合わせた作りです。

現在のコンテナで `shorts/drive_manner/town3d/` に移動して実行するコマンドです。

```sh
make build
make verify
make views
```

- `make build` は Poly Haven の元画像の不足分と、必要なら計算ライブラリ embreex をこのディレクトリの `.cache` に取得します。ビルドには Python 3.13、NumPy、Pillow、OpenCV、requests、Noto CJK を使いました。元画像が揃っていれば `python build.py` でオフライン生成できます。
- `make verify` は GLB の頂点と画像を読み直し、白線、車止め、車体を置く空間、店内からの視線、皿とスプーンの間隔を調べます。全長5 m、全幅1.91 m、ホイールベース3.02 mなどの仮定は [checks.json](out/checks.json) にあります。車体とタイヤの寸法を使った検査で、制作中の車の形状や走行軌跡は検査していません。
- `make views` は Node.js 22、Three.js r180、Playwright の Chromium を使います。プロジェクトにある描画ライブラリと人物を読み、画像と一覧を再生成します。ライブラリのキャッシュがない場合は、このディレクトリ内にのみ取得します。
- 一部のカメラだけ試すときは `node render.cjs draft dash entrance pudding` で `.tmp/` に小さく書き出せます。`node render.cjs final dash` は該当の本番画像だけを更新します。確認ページの再生成は `make album` です。
