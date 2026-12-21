# 姫野キララ v1

[VRM 1.0](out/galmom_v1.vrm)　／　[動き入り GLB](out/galmom_v1.glb)　／　[動きの動画](out/acting.mp4)　／　[確認用ビューアー](out/galmom_viewer.html)　／　[利用条件](LICENSES.md)

小さな子どもがいる29歳の母親です。目尻を強くはね上げ、片方の眉と口角を上げた見下し笑いで、金森と並ぶ迷惑役にしました。靴底から髪の先までは約160 cmです。

![水無瀬、キララ、金森の全身比較](out/compare_cast.jpg)

## すぐに確認する

[galmom_viewer.html](out/galmom_viewer.html) を保存して、WebGL 2 と gzip の展開に対応したブラウザで開けます。通信は不要です。動きを選ぶと見どころで止まります。「再生」で先頭から動き、時間のバーとその左右のボタンで1コマずつ見られます。ドラッグで回転し、ホイールかピンチで拡大できます。

「運転」「窓から乗り出す」「降車」では既存のワゴンが表示されます。「顔」「全身」で人物単体に切り替わります。「基本」で撮影位置に戻ります。表情の選択を「動きに合わせる」に戻すと、口と視線も元の演技に戻ります。

| 見たいもの | 確認用ファイル |
| --- | --- |
| 全身 | [4方向の一覧](out/body.jpg)　[正面](out/front.png)　[斜め](out/three_quarter.png)　[横](out/side.png)　[後ろ](out/back.png) |
| 顔と小物 | [顔のアップ](out/portrait.png)　[3方向の顔と髪](out/face.jpg)　[衣装・ネイル・靴](out/details.jpg) |
| 表情と目線 | [20例の一覧](out/expressions.jpg) |
| 7つの動き | [一覧](out/actions.jpg)　[動画 22.23秒・音声なし](out/acting.mp4)　[腕を組んだ全身](out/stance.png) |
| ほかの人物と見比べる | [水無瀬 v4・キララ・金森 v2 を同じ縮尺で](out/compare_cast.jpg) |
| 運転席 | [6場面](out/driving.jpg)　[助手席から](out/driver.png)　[窓から乗り出す](out/window.png) |
| 既存の車両 | [正面・運転席側・後ろ・ステッカー・ミニバンとの上面比較](out/vehicles.jpg) |

車は [wagon3d の既存ファイル](../../wagon3d/out/galmom_wagon.glb) と [cars3d のミニバン](../../cars3d/out/van.glb) をそのまま利用しました。キララの確認用ファイルだけをこのフォルダに書き出します。

## 原画との照合

基準は [design.png](../../art/galmom3d/spin/design.png)、[全身の一覧](../../art/galmom3d/spin/sheet.jpg)、[顔の一覧](../../art/galmom3d/spin/face_sheet.jpg)、[全身の回転](../../art/galmom3d/spin/kirara_spin.mp4)、[顔の回転](../../art/galmom3d/spin/kirara_face_spin.mp4) です。造形前に追加で作った [全身の下絵](../../art/galmom3d/turnaround.png)、[顔と小物](../../art/galmom3d/features.png)、[表情](../../art/galmom3d/expressions.png) と [画像生成の指示文](../../art/galmom3d/PROMPTS.md) も保存しています。

| 資料 | 左から原画、VRM、50%ずつ重ねた画像 |
| --- | --- |
| [全身24方向](../../art/galmom3d/spin/body/) | [0〜165°](out/overlay_body_0.jpg)　[180〜345°](out/overlay_body_180.jpg)　15°間隔 |
| [顔8方向](../../art/galmom3d/spin/face/) | [0〜135°](out/overlay_face_0.jpg)　[180〜315°](out/overlay_face_180.jpg)　45°間隔 |

正面を0°とし、90°では鼻が画面右を向きます。全身のカメラは固定です。顔は原画ごとに余白が違うので、同じ角度でカメラの中心と倍率だけを合わせました。[重ね合わせの処理](sheets.mjs) で絵を部分ごとに変形する処理は行いません。

正面では生え際、上まつげ、ピアス、白いリブ、横では鼻先、耳と巻き髪の位置、靴底の厚みを調整しました。斜めでの奥の目の見え方、お団子の輪や後れ毛の重なりには原画との差があります。パーカーは無地のパステルピンクです。フードの裏地はラベンダー、袖口と裾は白いリブにしました。動物柄、文字、ブランドロゴは入れていません。

## 動きと表情

| 動き | 長さ | 使い方 |
| --- | ---: | --- |
| `Drive` | 3.00秒 | 両手でハンドルを握って少し切り、横を見てまばたき |
| `Window` | 3.40秒 | 窓を下げ、腰と肘を上げて身を乗り出し、相手に怒鳴る |
| `ExitCar` | 4.80秒 | 運転席のドアを開け、足を順に下ろして立ち上がる |
| `Point` | 2.27秒 | 右手の人さし指を相手に向け、二度突き出す |
| `FoldArms` | 2.70秒 | 足を開いて腕を組み、見下ろして笑う |
| `Rant` | 3.27秒 | 両手を交互に振り、眉と口を動かしてまくしたてる |
| `Phone` | 2.80秒 | 右手のスマホを持ち上げ、目線を落とす |

怒りは `angry`、口を大きく開ける怒り顔は `rant`、見下し笑いは `happy`、ふくれっつらは `sad`、あきれた半目は `relaxed`、ぎょっとした顔は `surprised` です。通常の顔はすべて0にします。

- 口形「あいうえお」は順に `aa`、`ih`、`ou`、`ee`、`oh` です。表情と母音の両方が口を動かすので、口形を優先したいときは怒りや笑いの値を下げます。
- まばたきは `blink`、`blinkLeft`、`blinkRight`、視線は `lookLeft`、`lookRight`、`lookUp`、`lookDown` です。左右は本人から見た向きです。
- VRM には17個の標準表情と、独自の `rant`、`phone` があります。`phone` は右手のスマホの表示切り替えです。GLB の両目のまばたきは左右の値を一緒に動かします。

### three-vrm で再生する

[水無瀬 v4](../v4/README.md)、[金森 v2](../kanamori/README.md) と共通の Humanoid 52本は名前も親子関係も同じです。スキン全体では、水無瀬は髪・スカートなどを含む73本、金森はネックレス・上着を含む55本です。キララは人型の52本で完結し、髪・ピアス・服に専用の物理骨はありません。骨の番号に依存せず名前で指定します。

VRM は初期状態が T ポーズです。動きは `extras.galmomPerformance` に30 fpsで保存し、[player.mjs](player.mjs) が任意の秒数の姿勢と表情を再生します。車と合わせる3動作では、車の `Car` ノードの座標を使います。運転席の位置は動きに記録済みです。

```js
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { wagonRig } from '../../wagon3d/rig.mjs'
import { galmomPlayer } from './player.mjs'

const loader = new GLTFLoader().register(p => new VRMLoaderPlugin(p))
const actor = await loader.loadAsync(new URL('./out/galmom_v1.vrm', import.meta.url).href)
const wagon = await new GLTFLoader().loadAsync(
  new URL('../../wagon3d/out/galmom_wagon.glb', import.meta.url).href
)
const rig = wagonRig(wagon.scene)
rig.car.add(actor.scene)
scene.add(wagon.scene)
const player = galmomPlayer(actor, rig)
player.seek('Window', 2.4)
```

描画ループで `seek(動きの名前, 経過秒数, 表情の上書き)` を呼びます。指定できる秒数は0から `player.takes[name].frames / player.fps` までです。人物単体なら `galmomPlayer(actor)` で使えます。たとえば `player.seek('Point', 0, { happy: 0.8, lookDown: 0.6 })` で腕を下ろした見下し笑いになります。

[poses.json](out/poses.json) は `stand`、`drive`、`window`、`exitCar`、`point`、`foldArms`、`rant`、`phone` の8姿勢です。[金森の applyPose](../kanamori/v2/faces.mjs) に `applyPose(actor.userData.vrm, data.poses.window, {})` のように渡せます。`bones.hips.position` は初期位置からの差です。静止姿勢で車も合わせる場合は同じ姿勢の `vehicle` にある `door`、`window`、`wheel` をそれぞれ `rig.door`、`rig.window`、`rig.steeringWheel` に渡します。

### GLB を使う場合

GLB には同名の7動作を標準 glTF アニメーションとして収録しました。three.js なら `AnimationMixer` で再生できます。車から離れると初期の表示範囲を出るため、人物の各 `SkinnedMesh` は `frustumCulled = false` にします。

運転・窓・降車には、glTF の各 `animations[i].extras` に `wheelRadians`、`windowFraction`、`doorRadians` が対応します。`fps` は30です。車両の動きは独立しているので、必要な配列を同じ再生時刻で読み、既存の [ワゴンの操作関数](../../wagon3d/rig.mjs) に渡します。撮影用のシートベルトと接地影は [set.mjs](set.mjs) が描きます。


## 作り方と再出力

[C++ の入口](src/main.cpp) から顔の曲面、まぶたと虹彩、唇、髪、服、靴、小物を組み立てます。全身の正面原画を座標の基準にし、横の原画から厚みを決めました。金森の [メッシュ・骨・出力処理](../kanamori/src/) と同じ仕組みで、1頂点に最大4本の骨を割り当てています。単位は m、上は +Y、正面は +Z です。

肌の2段影は水無瀬 v4 と同じ MToon の設定です。頬とまぶたには同じ肌の色を使い、まぶたとまつげの形を一緒に動かします。髪には毛束の流れに沿うつやを描き、輪郭には外側に少し広げた面を使います。GLB は照明に左右されにくい固定色で、VRM では肌の影が光に合わせて動きます。

このディレクトリで `make` を実行します。g++、libpng、Node.js 22、Playwright と Chromium、Python 3 の jsonschema・referencing、FFmpeg が必要です。画像の日本語表示には Noto Sans CJK JP を使いました。

| コマンド | 内容 |
| --- | --- |
| `make deps` | 水無瀬 v4 の仕組みで three.js 0.180.0、three-vrm 3.4.2、glTF Validator、esbuild を用意。既存の v4 または v3 のキャッシュがあれば再利用 |
| `make model` | 形と肌、口形、表情を生成し、サムネイルを付けて VRM と GLB を作成 |
| `make views` | 全身、顔、表情、動き、比較、重ね合わせを撮影 |
| `make check` | 構造、メタ情報、全表情、全動作、運転席との位置関係を検査。8姿勢も保存 |
| `make time` | 3条件で1コマの書き出し時間を測定 |
| `make movie` | 7動作の動画を出力 |
| `make viewer` | オフライン表示用 HTML を作成し、パソコン幅とスマホ幅で操作を確認 |
| `make all` | モデルからビューアーまで順に実行 |

同じリポジトリ内の [金森の基本姿勢](../kanamori/out/poses.json)、[ワゴンの座席データ](../../wagon3d/out/seats.json)、比較対象のモデル、回転資料を使います。VRM のスキーマは店員、水無瀬、金森のキャッシュから読み、足りない場合のみ公式リポジトリから `.cache/schemas/` に取得します。作業用の中間ファイルは `.tmp/` に置きます。

## 検査結果

- [VRM の glTF Validator](out/validator_vrm.json) と [GLB の glTF Validator](out/validator_glb.json) はどちらもエラー0件、警告0件でした。VRM には独自拡張とサムネイルに関する情報メッセージが3件あります。
- [構造と利用設定](out/structure.json) で VRM 1.0 スキーマ、骨の親子関係、表情とメッシュの対応、MToon の設定を検査しました。両形式とも23メッシュ、300,462頂点、539,565三角形です。
- [読み込み・再生の検査](out/checks.json) では three-vrm と GLB の AnimationMixer で各動作を先頭から終端まで再生しました。各形式674コマを比べ、骨の回転差は最大0.000001ラジアン未満、位置差は最大0.000001 m未満、表情の重みの差は最大0.000002未満でした。確認動画は各動作の終端を重複して入れず、667コマです。
- 座ったときの腰は車の指定位置 `[-0.361, 0.726, 0.115]` と一致しました。髪の先から天井の内張りまで約31 cm、靴底と床は約1.4 mmです。両手と膝はハンドルの輪を円環で近似して確認し、膝には約7 cmの余裕がありました。
- 窓の動きは103コマにわたり、ガラスの厚みを含む範囲を通る髪、袖、手、パーカーの頂点を調べました。窓の下辺・動くガラス上端からは最小約4 mm、上辺からは最小約36 mm離れています。この検査は窓の範囲を直方体で近似しています。全身と車内の全パーツの衝突判定や布の物理計算は行っていません。

### 1コマの書き出し時間

Chromium のソフトウェア描画 llvmpipe、1080 × 1920 で各条件の最初の4コマを除き、60コマを測定しました。姿勢と表情の更新、WebGL 描画、JPEG 変換（品質0.975）までを含みます。モデルの読み込み、ディスクへの保存、動画の圧縮時間は除きます。[測定した全コマ](out/timing.json) も保存しました。

| 場面 | 中央値 | 平均値 |
| --- | ---: | ---: |
| 顔のアップ、昼の光、母音と視線 | 287.65 ms | 293.02 ms |
| 顔のアップ、車内の光、母音と視線 | 269.40 ms | 296.75 ms |
| 運転席、ワゴンと背景を含む | 582.35 ms | 588.77 ms |
