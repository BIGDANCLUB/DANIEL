# 水無瀬 v7 の手

**ユーザー決定・2026-12-27「新しい手で決定」。17話から [minase.mjs](../minase.mjs) で使う。**

[VRM](../out/minase_v7.vrm)　[運転席の6姿勢](out/hands.jpg)　[見本・v6・v7](out/compare.jpg)　[8秒の動き](out/motion.mp4)　[設定画](ref/hands.png)

運転席の画像は左上から、開く、指さし、ピース、軽く握る、口もと、手をふる。1コマ900×900。動画は720×900、毎秒30コマ、240コマ、無音。停車中の車内で右手をハンドルから離し、口もとにそえ、手を開き、握り、指さしとピースを経て、最後にふる。左手はハンドルに残る。

## 測り方

| 項目 | 数値 |
| --- | ---: |
| あご先 | Y = 1431.81 mm |
| 生えぎわの推定位置 | Y ≈ 1610 mm |
| 顔の高さ | 約178.19 mm |
| v6 の手首から中指の先 | 165.36 mm |
| v7 の手首から中指の先 | 132.09 mm |
| v7 の手と顔の比 | 約0.741 |
| 片手の肌 | 19,000 三角形 |
| スキンの関節数 / VRM の人体骨数 | 73 / 52 |

前髪で生えぎわが隠れるため、顔の正中で前髪の裏と額がほぼ接する高さを採用。あご先は顔の肌の最下点。手の長さは初期姿勢の Hand 骨から肌の先端までを腕の軸に沿って測った値。輪郭線は含めていない。顔の前面を頭の骨より100mm前とし、カメラをそこからさらに700mm前に置いた。開いた手首はこの前面より7mmだけ前。実際の画面上の比率は姿勢と遠近で少し変わる。

## 使うとき

既存の minase_driver.mjs はそのまま。モデルのファイル名を明示して読み込む。指の角度は [shapes.mjs](shapes.mjs) にあり、左右とも同じ関数で使える。下はこのフォルダ内からの例。

```js
import { minaseDriver } from '../minase_driver.mjs'
import { applyShape } from './shapes.mjs'
import { reachHand } from './performance.mjs'
import { wheelGoal } from './grip.mjs'

const mi = await minaseDriver(car, './out/minase_v7.vrm')
const spec = car.getObjectByName('World').userData
function pose(t, amount) {
  mi.pose({ t, act(reach) {
    reachHand(mi.bone, reach, 'left', wheelGoal('left', spec))
    applyShape(mi.bone, 'left', 'wheel')
    reachHand(mi.bone, reach, 'right', [
      [-.145, .484, .094], [-.34, -1, 1], [-.05, 1, -.13], [1, 0, -.15]
    ])
    applyShape(mi.bone, 'right', 'open', 'fist', amount)
  }})
}
```

- `applyShape(bone, side, from, to = from, amount = 0, thumbAmount = amount)`。bone は生の骨を名前で取得する関数。side は left / right。amount は0〜1。thumbAmount で親指の動きだけ遅らせられる。腕を置いたあとに呼ぶ。表の単位は度。
- 形は open、soft、point、peace、fist、cover、wheel、wave。指だけを動かすので、手をふる動作には手首の向きも加える。[performance.mjs](performance.mjs) の perform が動画全体の使用例。
- [grip.mjs](grip.mjs) の wheelGoal は mob2_compact のハンドル用。半径167mm、縁の半径16.8mm。両手を上寄りに置く。従来のドライバーでファイル名だけを変えても新しい角度表は自動で適用されない。VRM 内の既存の11動作もそのまま。別の車や電話、スプーンでは道具に合わせて手首と指を置き直す。

## 作り方

1. 内蔵の画像生成で [front.png](../../art/minase3d/front.png) と [face.png](../../art/minase3d/face.png) を参照し、[この指示文](ref/prompt.txt) で7つの見本を作った。
2. [hand.py](hand.py) で片手の面を作り、指の股と親指の根元を共有したまま Catmull–Clark 法で2回細分化。骨の重みも同時に補間した。指先を細く丸め、小指を短くし、手のひらと関節のしわを省いた。既存の肌の色見本に UV を置き、爪の薄い桃色と親指の付け根の薄い影をつけた。
3. [build.py](build.py) は crown、gather、cute を終えた v6 を読み、メッシュ 08 の左右の手を差し替える。元の腕側の三角形と全属性を残す。手首の肌40点・輪郭41点を、新しい80点の輪へ接続。反転した面で描く輪郭はあご先と同じ色 #7A3930。指では約0.4mmまで細くし、股ではさらに薄くした。骨の名前、数、親子は同じで、指30本の位置と逆バインド行列を更新。
4. wheelGrip、spoonHold、seatDrape は元の手首までの値を維持。新しい側は手首の輪の変位を補間し、手首から22mmでゼロになる。握りは指の骨で作る。肘、膝、スカートの補正値は元のまま。

## 再現と検査

このディレクトリで順に実行する。Python 3 と NumPy、Node.js と Playwright、FFmpeg を使用。Three.js・three-vrm は既存の staff/.cache、glTF Validator は v3/.cache から読み込む。ブラウザを使うコマンドは1つずつ起動する。

```bash
mkdir -p out work
export OPENBLAS_NUM_THREADS=1
nice -n 15 python3 build.py
nice -n 15 python3 verify.py
nice -n 15 node validate.cjs
nice -n 15 node run.cjs compare
nice -n 15 node run.cjs final
nice -n 15 bash encode.sh
nice -n 15 node run.cjs inspect final
nice -n 15 node run.cjs test final
```

- `final` は運転席の6姿勢と work/frame000.png 〜 frame239.png を出す。途中再開は `nice -n 15 node run.cjs movie 54` のように先頭のコマ番号を指定する。区間だけなら `movie 103-150` で103〜149コマ目。再描画後は encode.sh を実行する。
- `compare` は上から設定画、v6、v7。最初の5列はそれぞれ手首から最上点までを同じ表示高にそろえた。口もととハンドルは道具や顔を含めるため個別に寄った。v6 は既存の角度表を使用し、口もとは soft、運転は元のドライバーの標準姿勢。v7 は新しい角度と手首の配置を使う。v6 はこの車ではハンドルの奥に指が隠れる。
- `inspect` は全240コマで手首の角度、画面内の範囲、右手の肌の頂点とハンドルの理想円管との距離を計測。詳しい結果は work/final-inspect.json、[集計はここ](out/motion-check.json)。`test` は正面・斜め・横、途中の握り、両手のハンドル、運転席の縮小版を work に出す。
- [検証値](out/verified.json) は v6 の手以外の23メッシュと画像9枚、腕側の頂点属性・補正、骨、左右対称、手首の接合を照合。UV の境界で重なる頂点は位置・骨・重み・補正の一致を調べ、同じ位置をまとめると手首から先に片側だけの辺は0本。
- [glTF Validator](out/validator.json) はエラー0、警告6。元の6素材で MToon と KHR_materials_unlit が併記されているため。元の素材構成を維持した。

## 目で見て残る差

握りは設定画より指の境目がやや長く、横からは指と親指の間に少し空間が見える。手首の付近は元の腕の輪郭へつながるため、指先より線が太い。指同士の接触には物理シミュレーションを使っていない。任意の角度の組み合わせや、別の車のハンドルまで接触を保証する検査ではない。
