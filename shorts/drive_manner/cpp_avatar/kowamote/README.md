# こわもての男 v1

[VRM 1.0](out/kowamote_v1.vrm)　／　[動き入り GLB](out/kowamote_v1.glb)　／　[金森との比較](out/compare_kanamori.jpg)　／　[動きの動画](out/acting.mp4)　／　[車と人物の確認ページ](../../merge3d/luxury.html)　／　[素材と利用条件](LICENSES.md)

[DM-004 台本 v2.1](../../dm004/script_v2.md) の黒い高級セダンの運転手です。50代の日本人男性で、白髪の混じるオールバック、色の濃いサングラス、黒いスーツ、白いシャツとネクタイを合わせました。入れ墨、傷あと、団体を表す印、金のバッジはありません。

髪と靴を含めた高さは約196 cm、同じ縮尺の金森 v2 は約180 cm です。肩幅と首まわりを大きくし、背筋を伸ばしたままあごを引きます。口を閉じ、サングラスの上から視線だけを落とす芝居で、金森を圧倒する落ち着きを出しました。

## 絵を確認する

| 見たいところ | 確認画像 |
| --- | --- |
| 体格と立ち方 | [金森と同じ足元・縮尺](out/pair.jpg)・[腕を組む男と金森](out/contrast.jpg)・[顔を並べた画](out/twoFaces.jpg) |
| 全身と髪形 | [一覧](out/turnaround.jpg)・[正面](out/body.jpg)・[横](out/bodySide.jpg)・[後ろ](out/bodyBack.jpg)・[顔の横](out/profile.jpg)・[髪の後ろ](out/back.jpg) |
| 表情 | [母音も含む一覧](out/expressions.jpg)・[無表情](out/neutral.jpg)・[にらむ](out/glare.jpg)・[目を見せる](out/eyes.jpg)・[まばたき](out/blink.jpg) |
| 車内と降車 | [車内](out/cabin.jpg)・[運転席](out/driver.jpg)・[降車の途中](out/exit3.jpg)・[立ち上がり](out/exit5.jpg) |
| 芝居 | [動きの一覧](out/acting.jpg)・[見下ろす](out/down.jpg)・[腕組み](out/fold.jpg)・[指をかける](out/hand2.jpg)・[指の横から](out/handSide.jpg) |
| 台本の場面 | [柵の外の2人](../../merge3d/out/luxury/verge.jpg)・[サングラスを下げた瞬間](../../merge3d/out/luxury/question.jpg) |

[確認動画](out/acting.mp4) は 1152×768、24 fps、12.5秒、無音です。降車、見下ろす、腕組み、サングラスを下げる順の見本です。

## 動かし方

VRM は [水無瀬 v4](../v4/README.md) と同じ肌の MToon 設定で、明暗を2段に分け、輪郭を描きます。両ファイルとも水無瀬 v4・金森 v2 と共通の **Humanoid 52本** を使い、各骨の名前と親子関係を合わせました。各人物固有の髪やアクセサリーの揺れ用の骨は付けていません。サングラスはフレームとレンズをまとめて動かす表情です。

| クリップ | 秒 | 内容 |
| --- | ---: | --- |
| `Drive` | 1.5 | 右の運転席で両手をハンドルに置く静止姿勢 |
| `ExitCar` | 4.6 | 右前ドアを開けて体を横に向け、足を下ろして立つ。最後はドアを開いたままにする |
| `LookDown` | 2.2 | 立ったまま、サングラス越しに相手を見下ろす |
| `FoldArms` | 2.4 | 胸の前で両腕を組む |
| `LowerGlasses` | 2.7 | 右手の人差し指をフレームにかけ、少し下げて指を離す |

### three-vrm で車と動きを合わせる

`shorts/drive_manner/` を起点にした例です。three.js のシーンと照明、import map は [merge3d の例](../../merge3d/README.md) を参照してください。VRM 内の `extras.kowamotePerformance` に収めた毎秒30コマの動きを [player.mjs](player.mjs) が補間します。一般の VRM ビューアでは表情を操作できます。下記のクリップ再生にはこのプレイヤーを使います。

```js
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { controls } from './cars3d/rig.js'
import { kowamotePlayer } from './cpp_avatar/kowamote/player.mjs'

const sedan = (await new GLTFLoader().loadAsync('./merge3d/out/luxury_sedan.glb')).scene
const asset = await new GLTFLoader()
  .register(p => new VRMLoaderPlugin(p))
  .loadAsync('./cpp_avatar/kowamote/out/kowamote_v1.vrm')
const drive = controls(sedan)
const player = kowamotePlayer(asset, drive)
scene.add(sedan)
drive.car.add(asset.scene)
player.seek('ExitCar', 2.8)
```

- `Drive` と `ExitCar` はセダンの座標で作りました。腰の位置や倍率を別に加える必要はありません。ベルトは [fastened(drive.car.userData)](../../merge3d/luxury_driver.mjs) で作れる別部品です。運転中だけ表示します。
- 立ち芝居では人物を地面の高さに置いたグループへ移します。車を動かさない場合は `kowamotePlayer(asset)` で再生できます。
- `seek` は先頭と末尾の間で指定秒へ移動し、表情を適用して `vrm.update(0)` まで行います。第3引数でそのコマの表情を上書きできます。たとえば `player.seek('LowerGlasses', 1.54, { ee: 0.5 })` で目を見せながら「え」の口にします。発話のないコマは口を閉じます。

| 部位 | 表情名。値は 0〜1 |
| --- | --- |
| 無表情 | すべて 0。手動なら `asset.userData.vrm.expressionManager.resetValues()` のあと `asset.userData.vrm.update(0)` |
| 眉と目 | `angry` でにらむ。視線は `lookLeft`、`lookRight`、`lookUp`、`lookDown` |
| サングラス | カスタム表情 `lowerGlasses`。0 で通常位置、1 で目を見せる |
| 口 | あ `aa`、い `ih`、う `ou`、え `ee`、お `oh` |
| まぶた | `blink` または `blinkLeft`、`blinkRight`。閉じる間は `angry` を弱める |

### GLB を使う場合

同じ形と骨に、5つの標準 glTF アニメーションを収録しました。色は照明に依存しない固定色です。`GLTFLoader` で読み込み、`AnimationMixer` で名前を指定します。降車で頭や手が初期範囲を出るので、人物の SkinnedMesh は `frustumCulled = false` にします。車は別ファイルです。ドアの回転は `asset.parser.json.animations.find(a => a.name === 'ExitCar').extras` の `doorRadians` を同じ `fps` で読み、`drive.door(角度)` に渡します。

## 生成と検査

[顔](src/face.h)、[髪](src/hair.h)、[サングラス](src/glasses.h)、[仕立て](src/suit.h) を [C++17](src/main.cpp) で組み立て、[動き](motion.mjs) と [VRM 情報](pack.mjs) を加えます。金森 v2 の顔・目、共通部品、[金森の基本姿勢](../kanamori/out/poses.json)、[セダンの座席情報](../../merge3d/out/luxury_seats.json) を参照します。

- 比較対象は作成済みの [水無瀬 v4](../v4/README.md) と [金森 v2](../kanamori/README.md) です。基本姿勢ファイルがない時は金森のディレクトリで v1 の `make vrm` を実行して用意します。
- このディレクトリで `make model` は両モデルを生成、`make views` は各画像を撮影、`make movie` は動画を出力、`make check` は車を含めて検査します。車から一覧画像まで一括で作る時は `make -C ../../merge3d luxury` を使います。
- g++、libpng、Node.js 22、Playwright と Chromium、FFmpeg、Python 3 の jsonschema と referencing を使います。three.js、three-vrm、glTF Validator は `make -C ../staff deps` で準備できます。検査用の VRM 1.0 スキーマは [店員の検査](../staff/validate_vrm.py) が保存した `../staff/.cache/schemas/` または `../v3/.cache/schemas/` を読みます。
- [VRM](out/validator_vrm.json) と [GLB](out/validator_glb.json) は glTF Validator でエラー・警告ともに0件。VRM 独自の拡張とそのサムネイルについては情報メッセージが3件あります。[別の検査](out/structure.json) で VRMC_vrm 1.0 のスキーマ、作者、利用設定、骨、表情の参照先、肌の設定を照合しました。
- [three-vrm 3.4.2 の再生検査](out/checks.json) では14個の表情を個別に動かし、GLB と VRM の全5本、各形式407コマで回転・位置・表情を照合しました。各クリップの長さと、降車中のドアの角度も両形式で一致します。着座時は頭頂と天井の間が約4.2 cm、両手をハンドルに合わせ、降車後は左右の靴底が地面から約0.7 mmです。布や指の全コマの衝突を保証する検査ではありません。
