# DM-006　パールホワイトのコンパクトワゴン

[車両 GLB](out/galmom_wagon.glb)　｜　[確認画像一覧](out/overview.jpg)　｜　[座席と可動部の数値](out/seats.json)　｜　[公園前の動画](../aori3d/out/motion.mp4)

角を丸めた背の高い 2 列の小型ワゴンです。短いボンネット、左右の後席スライドレール、横に並ぶ 2 灯のプロジェクター、縦に長いテール、細いメッキと多本スポークのホイールを作りました。金森の黒い 3 列ミニバンとは寸法と輪郭を変えています。車名、ロゴ、エンブレム、プレート上の文字はありません。

- [前](out/views/wagonFront.jpg) ・ [横](out/views/wagonSide.jpg) ・ [後ろ](out/views/wagonBack.jpg) ・ [制動灯とハザード](out/views/lamps.jpg)
- [運転席の前ドア](out/views/door.jpg) ・ [運転席の窓](out/views/window.jpg) ・ [夫と子ども](out/views/rearSeat.jpg) ・ [足元](out/views/child.jpg)
- [BABY IN CAR の原画](baby.svg) は赤ちゃんの寝顔も文字もオリジナルの線画です。黄色のステッカーを後ろガラスの左下寄りに沿わせ、ワイパーと左右・上のブレーキ灯を空けました。[軽の前方カメラで見た状態](../aori3d/out/views/front.jpg) で確認できます。

## モデルに含めたもの

車体の設計寸法は長さ 3.80 m、幅 1.64 m、高さ 1.87 m。ミラー、前後の飾り、アンテナを含む閉じた状態の外形は約 3.870 × 2.061 × 1.912 m です。タイヤ半径 0.302 m、ホイールベース 2.59 m。地面は Y = 0、前が +Z、運転者から見て左が +X、上が +Y です。

| 基準点 | X | Y | Z |
| --- | ---: | ---: | ---: |
| 右前の運転者の腰 | −0.361 | 0.726 | 0.115 |
| ハンドル中心 | −0.361 | 1.02495 | 0.522475 |
| 左前の助手席の腰 | 0.361 | 0.726 | 0.115 |
| 右後ろの夫の腰 | −0.349 | 0.738 | −0.857 |
| 左後ろの座席の基準点 | 0.349 | 0.738 | −0.857 |

- 後席左に `ChildSeat`、5 点式のベルト、眠っている子、星柄のブランケット、くつ下と日よけを収録しています。顔の細部は作らず、覆いの内側に収めました。
- 運転者と [夫](../cpp_avatar/husband/README.md) は [舞台](../aori3d/README.md) から別に読みます。運転席は空けてあります。確認画像の夫は後席右に座らせた状態です。
- 開閉できるのは左右の前ドアと右前の窓です。後席はスライド式の外観で、扉は閉じた状態に固定しました。

## 動かす

[舞台の 3D 確認ページ](../aori3d/README.md#3dで確認する) で「ワゴン単体で確認する」を選ぶと一通り操作できます。Three.js の GLTFLoader を使う場合は、読み込んだ scene を [wagonRig](rig.mjs) に渡します。動きは外から絶対値で指定する方式です。

```js
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {wagonRig} from './rig.mjs'

const model = await new GLTFLoader().loadAsync('./out/galmom_wagon.glb')
scene.add(model.scene)
const car = wagonRig(model.scene)
car.door(Math.PI / 3)
car.passengerDoor(0)
car.window(1)
car.turn(0, 0)
car.travel(0)
car.steeringWheel(0)
car.lights({brake: true, headlights: true, signal: 'both', seconds: 0.12})
```

- ドアは開き角をラジアンで渡します。左右とも引数は正で、約 62 度までを想定しています。`window` は 0 が全閉、1 が全開です。
- `turn` は右前輪、左前輪の順に角度を渡します。`travel` は累積走行距離を m で渡すとタイヤが回ります。車自体の位置は呼び出し側で動かします。
- `lights` は毎回すべての状態を渡します。`signal` は `off`、`left`、`right`、`both` のいずれかです。`hazards: true` でも両側が点滅します。秒数に応じて 0.68 秒周期で切り替えます。ヘッドライトは灯具の発光で表現しています。

## 再生成と検査

`shorts/drive_manner/wagon3d/` で `make model` を実行します。[cars3d](../cars3d/README.md) の車体と内装を土台に、[外装](trim.py) と [チャイルドシート](furniture.py) を足し、車体を閉じて陰影を焼き込みます。共通の生成関数にはスライドドアの取っ手位置と 2 列目の配置を選べる引数を追加しました。既存車の呼び出しは従来の設定を使います。

- Python 3、NumPy、Pillow、g++ と OpenMP、SVG を読める FFmpeg が必要です。確認用の JS と照明は [舞台の手順](../aori3d/README.md#再生成) に従います。
- `make verify` は [車輪の干渉検査](out/geometry_checks.json) と glTF Validator を実行します。前輪 −25、−15、0、15、25 度で干渉箇所 0。[3 モデルの検査表](../aori3d/out/validation.json) に結果があります。
- `make views` で車単体の静止画を更新します。両方のフォルダに静止画が揃った状態で `make -C ../aori3d album` を実行すると一覧画像も更新できます。
- [素材と利用条件](LICENSES.md)
