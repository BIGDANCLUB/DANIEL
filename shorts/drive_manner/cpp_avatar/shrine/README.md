# DM-023　神主と巫女

## 巫女 v2　水無瀬 v8 からの改変

[正面・斜め・横・後ろと表情](out/miko_v2_sheet.jpg)　｜　[六つの姿勢](out/miko_v2_poses.jpg)

| モデル | 役 | 髪と目元 |
| --- | --- | --- |
| [巫女 A](out/miko_a_v2.vrm) | 20代前半の明るい後輩 | 焦げ茶の髪を低く結び、眉の下でそろえた前髪。明るい茶のたれ目と丸みのある眉 |
| [巫女 B](out/miko_b_v2.vrm) | 20代後半のしっかりした先輩 | 黒に近い紺の髪。向かって右へ流す前髪。灰青緑の切れ長の目とまっすぐな眉 |

白い小袖、緋袴、白足袋と草履、檀紙と赤いひもを着けています。[水無瀬 v8](../out/minase_v8.vrm) の顔、口内、手、人体ボーン52本を使い、目元はまぶた・まつ毛・瞳・顔の表面と表情の変形先を一緒に調整しました。元の衣装、ネイルの色、飾り、髪、揺れ用の補助骨は外しました。利用条件は元の VRM を引き継ぎます。

### 舞台で使う

HTTP で配信し、既存の舞台と同じ import map で `three`、`three/`、`@pixiv/three-vrm` を解決します。正面は +Z、座標はメートルです。

```js
import { miko } from './shrine/miko.mjs'
import { shrine } from './shrine/player.mjs'

const a = await miko('miko_a')
const b = await miko('miko_b')
const priest = await shrine('priest')
scene.add(a.actor, b.actor, priest.actor)
a.actor.position.x = -1.1
b.actor.position.x = 1.1
a.pose('stand', { happy: 0.45 })
b.pose('hips', { angry: 0.8, ih: 0.45 })
priest.pose('stand', {}, true)

// 毎フレーム呼ぶ例。進み具合 u は 0 から 1 まで
function play(u) {
  a.blend('stand', 'spread', u, { angry: 0.7, aa: 0.32 })
  b.blend('hips', 'seiza', u, { relaxed: 0.5 })
  priest.blend('stand', 'point', u, { angry: 0.8, aa: 0.38 })
}
```

- `pose(key, face = {}, hold)` と `blend(from, to, u, face = {})` は、`stand / raise / spread / hips / point / walk / seiza` に対応します。歩行は一歩の途中です。両端は通常の `pose` と同じ姿勢です。神主の笏は標準では立ち姿のときに持ち、持ち替え時にフェードします。巫女では `hold` は使いません。
- `blend` は骨の回転を球面補間し、腰の位置、袖の `Fold`、袴の `Seiza` を連動させます。正座への移行中は足裏を基準に腰を下げ、脚を折ったときの袴を補正します。歩行と正座の間は一度両足をそろえます。表情はそのフレームの値を渡してください。
- `a.bone('head')` は生のボーンです。姿勢を指定した後に個別の演技を加えられます。巫女の指は [v7hands](../v7hands/shapes.mjs) の `soft / open / cover / point` を使います。`a.vrm.expressionManager` から水無瀬と同じ30キーを参照できます。母音5種、感情、瞬き、視線、独自の笑顔などを継承しました。旧衣装の着座補正 `seatDrape` は残した手の分だけです。袴には `pose` または `blend` を使ってください。
- [miko.mjs](miko.mjs) 内で [applyLook](../v8/look/look.mjs) を適用し、[minase8.mjs](../minase8.mjs) の日中の補助光と頬・髪の光沢を設定します。舞台側では [daylight](../../highway3d/studio.mjs) をシーンに一度設定します。必要に応じて `a.light.uTime.value` に経過秒を渡せます。汎用ビューアーの初期姿勢は T ポーズで、専用の光と布の自動補正はプレイヤー側で動きます。

### 再生成と検査

このディレクトリで `make miko-v2` を実行すると A、B の順に生成・描画し、確認画像とサムネイルを作って検査します。神主の VRM は読み取りだけです。`make verify-v2` は検査のみ、`make clean` は作業用の `work/` を片づけます。依存環境は旧版と共通です。描画には `../../town3d/out/day.hdr` も使います。

[miko.py](miko.py) は元モデルの読み替え・目元と色・衣装の寸法、[tied.py](tied.py) は [ベジェ曲線の毛束](../v8/merge/bezier.py) と結び髪、[kneel.mjs](kneel.mjs) は正座中の補正を担当します。表情の画像は無指定、`happy: 1`、`angry: 1, aa: 0.52` の順です。

[verify_v2.py](verify_v2.py) が VRM スキーマ、骨、表情の割り当て、glTF を検査します。[fit.mjs](fit.mjs) では7姿勢と全21組の遷移を20分割して、手と装束、足元と袴、巫女の袖と帯・袴の三角形を照合します。任意のモーション用の布の物理演算はありません。正座では背面の裾が少し角張ります。結び髪は頭に固定しているため、首を大きく反らす演技は背中との重なりを確認してください。

---

## 旧版 v1 と神主

以下の `shrine('miko_a')`、`shrine('miko_b')` と `make miko` は v1 用です。巫女 v2 は上の `miko()` で読み込んでください。

[装束と表情](out/sheet.jpg)　｜　[六つの姿勢](out/poses.jpg)　｜　[巫女の表情・18カット](out/miko_faces.jpg)　｜　[台本 v2](../../dm023/script_v2.md)

| 人物 | VRM 1.0 | 土台 | 見分け方 |
| --- | --- | --- | --- |
| 神主・50代後半 | [priest_v1.vrm](out/priest_v1.vrm) | [mob1](../mobs/out/mob1_v1.vrm) | 白髪まじりの短髪、目尻と口もとのしわ、黒い烏帽子、白い狩衣、紫の袴。右手に木の笏 |
| 巫女A・20代前半 | [miko_a_v1.vrm](out/miko_a_v1.vrm) | [mob2](../mobs/out/mob2_v1.vrm) | 眉の下でそろう軽い前髪、頬に沿う細い横髪、丸い琥珀色の目と目もとのほくろ、帯の下までの黒髪 |
| 巫女B・20代後半 | [miko_b_v1.vrm](out/miko_b_v1.vrm) | [staff v2](../staff/out/staff_v2.vrm) | 向かって右から左に流した長めの前髪、あごまでの横髪、少し切れ長の目、Aより低く結んだ髪 |

巫女はともに白い小袖と緋色の袴、白い檀紙と赤いひも。3人とも白足袋と草履です。神社の紋や名称は入れていません。

## 舞台への読み込み

VRM単体の初期姿勢はTポーズです。単位はメートル、正面は +Z。土台の身長と骨の位置を維持しているので、神主のカメラだけ烏帽子の高さを見込んでください。烏帽子の頂点は床から約1.86 mです。

[player.mjs](player.mjs) は、既存の舞台と同じ Three.js、GLTFLoader、@pixiv/three-vrm を使います。HTTPで配信し、ステージの import map で `three`、`three/`、`@pixiv/three-vrm` を解決してください。

```js
import { shrine } from './player.mjs'

const priest = await shrine('priest')
const a = await shrine('miko_a')
const b = await shrine('miko_b')
scene.add(priest.actor, a.actor, b.actor)
a.actor.position.x = -1.1
b.actor.position.x = 1.1

priest.pose('stand', { happy: 0.45 }, true) // #2　笏を持つ
a.pose('spread', { angry: 0.68, aa: 0.3 }) // #12　止める
b.pose('hips', { angry: 0.8, ih: 0.45 })
```

- `pose(姿勢, 表情, 笏を持つか)` は骨と表情を毎回リセットし、布の補正も適用します。配置は `actor.position`、向きは `actor.rotation.y` で指定できます。歩行は一歩の途中の静止姿勢です。
- `Shaku` は `rightHand` に全頂点を割り当てた独立のスキンメッシュです。神主の `stand` で表示し、指を握らせます。#23 は `priest.pose('point', { angry: 1, aa: 0.45 })` で右手を空けます。表示だけ切る場合は `priest.shaku.visible = false`。右腕を使う動作では第3引数を省略するか `false` にします。
- 表情は0〜1です。口の `aa ih ou ee oh`、感情の `happy angry sad surprised relaxed`、`blink` をはじめ、神主とAは23種、Bは22種を継承しています。[一覧](out/sheet.jpg) の大写しは `angry: 1, aa: 0.38`、[巫女の表情](out/miko_faces.jpg) は上から無指定、`happy: 1`、`angry: 1, aa: 1` です。後者は口を最大まで開けたときの歯と舌も見られます。口だけ動かすときは `a.vrm.expressionManager.setValue('aa', value)` の後に `a.vrm.update(dt)` を呼びます。
- このプレイヤーは `autoUpdateHumanBones = false` で元の骨を直接動かします。骨は `a.bone('head')` のように取得します。正規化ボーンで既存のモーションを再生する場合は、自動更新を有効に戻してから、姿勢に合わせて布の補正を指定してください。

## 袖と袴の補正

`drape(左袖, 右袖, 正座)` の3値は0〜1です。左右の `Fold` は腕を下ろすときに袖のたもとを後ろへ逃がします。`Seiza` は大腿とすねを折ったときに袴を膝と足の上に沿わせます。いずれもVRM内のメッシュのモーフです。一般のVRMビューアーでは骨の回転だけで自動的に切り替わりません。確認画像の値は次のとおりです。

| 姿勢 | キー | 左袖 | 右袖 | 正座 |
| --- | --- | ---: | ---: | ---: |
| 直立 | stand | 1 | 1（笏を持つとき 0.45） | 0 |
| 腕を上げる | raise | 0 | 0 | 0 |
| 両手を広げる | spread | 0 | 0 | 0 |
| 腰に手をあてる | hips | 0.81 | 0.81 | 0 |
| 右手で指をさす | point | 1 | 0.14 | 0 |
| 歩く | walk | 1 | 1 | 0 |
| 正座 | seiza | 0.93 | 0.93 | 1 |

正座には `pose('seiza')` を使うのが確実です。両脚の局所X回転は大腿 −1.15、すね 2.63、足 1.73 ラジアンで、hips を初期位置から0.688 m下げます。袴はひだの連続する一枚の外周で、正座では草履まで覆います。

## 変更したメッシュ

- 3人共通で `09`〜`11` の旧襟、シャツ・ジャケット、袖、`17 / Black pressed slacks`、`18 / Chestnut Oxfords` を取り除きました。神主の眼鏡とネクタイ、Aのイヤリング、Bの `13`〜`16` のエプロン一式と配膳用マウント・揺れ設定も外しました。
- `Kariginu` と `KariginuPanels` は狩衣の丸襟、留めひも、前後の垂れです。`Kosode` は小袖本体と左前身頃を上に重ねた襟です。`LeftSode` と `RightSode` は肩から手首までの広い袖、折り返しと裏地です。
- `Hakama` はひだと裾の折り返し、`ObiHimo` は帯と結び目、左右の輪と垂れです。`LeftTabiZori` と `RightTabiZori` は足袋・鼻緒・台です。布は新規に立体化し、土台の衣服と同じく頂点色で陰影を付けました。
- 神主は `06 / Hairline and nape` と `07 / Side part` の髪色を調整し、`SmileLines`、`Eboshi`、`Shaku` を追加しました。
- 巫女2人の元の短髪を外し、頭に沿う `Crown`、前髪の `Fringe`、耳の前の横髪とうなじの `TempleLocks` に置き換えました。`Motodori` の根元は檀紙の内側に収めています。Aの結び髪の長さと檀紙の位置は維持し、Bの結び髪と `Danshi` はAより18 mm低くしました。
- 巫女Aは頬からあごの幅を絞り、Bはあごを短くして先端を丸めました。2人とも首の上部を細くし、鼻を小さくしました。頬と唇に薄く赤みを加え、額の影も新しい前髪に合わせました。Aの `27 / Character lines` のほくろは残しています。
- 巫女の目・まぶた・まつ毛・眉・口は、表情の名前と割り当てを引き継いで形とモーフを作り直しました。まつ毛はまぶたと同じ曲線で動き、上の歯と舌は口の開きに合わせてそれぞれ動きます。耳・手・装束と神主は前版のままです。
- 人体ボーンは各52本。Bには元の補助関節2本と末端も名前を保って残しています。衣装には使いません。

## 確認した範囲と注意点

[一覧](out/sheet.jpg) と [姿勢](out/poses.jpg) は、実際のVRMをthree-vrmで順に読み、[共通の昼光](../v4/light.mjs) で描画しました。正面、斜め、横、背面、顔2種と6姿勢を3人分、拡大して確認しています。人物ごと・姿勢ごとに画角を変えています。[巫女の表情](out/miko_faces.jpg) は2人を同じ倍率で、正面・ななめ（42°）・横（90°）から撮った18カットです。

- [verify.py](verify.py) でVRM 1.0スキーマ、骨と初期姿勢、逆バインド行列、頂点の重み、表情の割り当てを照合しました。巫女は作り直したモーフの頂点数と変形量を検査し、指定の11表情が実際に変形することを確認しました。3体ともglTF Validatorのエラー・警告は0件です。
- [fit.mjs](fit.mjs) で立ち姿と6姿勢の変形後に、手と上衣・両袖・帯・袴、足袋と草履の組と袴の三角形を検査しました。この組み合わせに交差は検出されませんでした。検査表の数値は頂点から相手の面までの距離の目安（mm、61で打ち切り）です。`floor` は左右の足元の最低点です。
- 布の物理演算はありません。正座の後ろ裾はやや角張り、歩幅を大きくするとひだが伸びます。旧版の巫女については、姿勢間の接触は未検証です。結び髪と檀紙は頭に固定しており、首を大きく反らすと背中に重なることがあります。笏の握りは立ち姿用です。
- 利用条件は土台の [mobs](../mobs/LICENSES.md) と [staff](../staff/README.md) の設定を引き継いでいます。作者「ざまぁドライブ」、利用者は作者のみ、個人の収益化の範囲、再配布不可です。

## 再生成

このディレクトリで `make miko` を実行すると、既存の神主のVRMを使い、巫女2人のVRMとサムネイル、確認画像3枚を更新して検査します。

`make` を実行すると、神主、巫女A、巫女Bの順で生成し、1体ずつ描画して一覧とサムネイルを更新し、検査まで行います。`make verify` は出力済みVRMの検査、`make clean` は作業用の `work/` だけを削除します。

Python 3、NumPy、Pillow、jsonschema、referencing、Noto CJK、Node.js、Playwright と Chromium を使います。Three.js、three-vrm、three-mesh-bvh、glTF Validator とスキーマは既存の `../staff/.cache/` を参照します。骨格とメッシュの読み替えは [model.py](model.py)、曲面と出力処理は [fabric.py](fabric.py)、装束は [robes.py](robes.py)、巫女の顔と表情は [face.py](face.py)、前髪・横髪・後頭部は [hair.py](hair.py)、結び髪・檀紙と神主のしわ・烏帽子・笏は [head.py](head.py) にあります。
