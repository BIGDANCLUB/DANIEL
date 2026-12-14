# 水無瀬 v3 ｜ 白線と、最後のひとつ

[確認画面を開く](../out/v3/preview.html)　・　[GLB](../out/minase_v3.glb)　・　[VRM 1.0](../out/minase_v3.vrm)　・　[v2 と比較](../out/v3/compare_v2_v3.jpg)

## すぐに見る

`out/v3/preview.html` を Chrome で開きます。GLB と VRM の両方が入っており、ネット接続は不要です。WebGL 2 と DecompressionStream を使います。

1. 左で動きを選び、中央下の「再生」を押します。「−1」「＋1」で１コマずつ見られます。
2. 右の「カメラ」で画角を選びます。「運転席」では窓の外、横、斜め前、両手、膝を切り替えられます。
3. 「このコマをPNGで保存」で 1080 × 1920 の画像を保存できます。「人物だけを背景透過で表示」を選ぶと、小物と背景を外して保存します。スマホ幅では操作欄が下に並びます。

[縦の画角一覧](../out/v3/scenes.jpg)　・　[運転席](../out/v3/driving.jpg)　・　[膝と握り方](../out/v3/knee_and_grip.jpg)　・　[表情と母音](../out/v3/expressions.jpg)　・　[せりふの流れ](../out/v3/dialogue.jpg)　・　[動きの流れ](../out/v3/motion.jpg)　・　[原画・v2・v3](../out/v3/reference.jpg)

## 動画に使う

縦の MP4 は 30 fps、音と字幕は入れていません。顔、手元、運転席は 1080 × 1920、動作の見本は 720 × 1280 です。台本の案１では、冒頭の水無瀬は駐車を済ませて車の外にいます。運転席は別の撮影用です。

| 動画 | 内容 |
| --- | --- |
| [notice.mp4](../out/v3/notice.mp4) | 0〜2.1 秒の「そこ、２台分ですよ！」 |
| [itadakimasu.mp4](../out/v3/itadakimasu.mp4) | 43〜45 秒の「いただきます。」の顔 |
| [pudding.mp4](../out/v3/pudding.mp4) | 同じ２秒間を手元まで広げた絵。スプーンに合わせてプリンが揺れます |
| [drive.mp4](../out/v3/drive.mp4) | 運転席の窓から。両手で握ったまま横を確認します |
| [motion.mp4](../out/v3/motion.mp4) | 振り向く動きの前と後ろ、手を上げる動き、歩行をつないだ９秒 |

## 動作名と使いどころ

GLB の初期姿勢は腕を下ろした立ち姿です。再生したい動作を一つ選んでください。動作が別のものに切り替わるときは、前の動作を止めます。座る動作は、最初のコマから着席しています。

| 動作名 | 秒 | 使いどころ |
| --- | ---: | --- |
| `Notice` | 2.1 | 冒頭で注意する。口を一度閉じて「２台分」を強調 |
| `Waiting` | 2 | 6.4〜8.4 秒の「もう一台、待ってますよ。」 |
| `StepBack` | 1.3 | 10.5〜13 秒の間に一歩引く |
| `CallStaff` | 2 | 13〜15 秒の「お店の人、呼びますね。」 |
| `WalkToCafe` | 3.6 | 前へ約 1.52 m 進む３周期。カットの長さに合わせて切り出す |
| `Itadakimasu` | 2 | 43〜45 秒。目を細め、笑顔で軽く頭を下げる |
| `Drive` | 3 | 運転姿勢のまま窓へ視線を移す |
| `Turn` | 2.2 | [横を向いて戻る](../out/v3/motion_turn.jpg) |
| `RaiseHand` | 2.2 | [右手を上げて振る](../out/v3/motion_raise.jpg) |
| `Walk` | 1.2 | [その場で左右１周期](../out/v3/motion_walk.jpg)。繰り返して使える |
| `Vowels` | 2.5 | あ・い・う・え・おを 0.5 秒ずつ確認 |

音声がないため、口と視線は台本の秒数に合わせて手で付けています。実際の音に合わせる場合は `acting.h` の `score` の秒数と強さを変えます。動作名は GLB と付属の VRM プレイヤーで共通です。

## 形と動きの作り方

原画の三面図と v2 の C++ をもとに、v3 の中だけで形と動きを作り直しました。目と髪、服、手、口は立体のメッシュです。カメラを回すと側面から見られます。

- `pose.h` と `correct.h` で手首から肘の位置を求め、指がハンドルの丸みに沿うようにしました。曲げた膝の中心線は滑らかな曲線にして、前には膝のお皿、裏には折れ目を作りました。
- `drape.h` と `wardrobe.h` で、同じ布の頂点を腰から太もも、膝、裾へ沿わせています。着席時は腰や膝にしわが入り、歩行時は踏み出す脚に合わせて裾が動きます。
- `features.h`、`face.h`、`hair.h`、`lips.h` で、横から見た瞳の下側、毛先の切れ目、まぶた、眉、唇、あごを調整しました。
- `acting.h` と `tracks.inc` で動作を毎秒30コマにしました。髪、イヤリング、スカートの揺れも各動作に入っています。

三角形は **351,618 枚** です。表面が 211,962 枚、輪郭線が 139,656 枚です。頂点数は 198,021、骨は 73 本で、うち 52 本が VRM の人型の骨です。各モデルの大きさは約 16 MB です。

## VRM と撮影用の小物

VRM は T ポーズから始まります。人型の骨、標準表情 17 種、独自の表情と形 7 種、揺れの設定を入れています。母音は順に `aa`、`ih`、`ou`、`ee`、`oh` です。

| 独自の名前 | 使い方 |
| --- | --- |
| `notice` | 少しむっとした真剣な眉、目、口角 |
| `delight` と `smilingEyes` | ほほえみと笑った閉じ目。母音と重ねられる |
| `press` | 「ぶ」「ま」などの前に唇を合わせる |
| `seatDrape` | 着席用のスカート、太もも、膝。対応する足の角度と一緒に使う |
| `wheelGrip` と `spoonHold` | ハンドルとスプーンの握り。対応する手首・指の角度と一緒に使う |

VRM 版では `extras.minasePerformance` に動作データを保存しました。この部分は独自形式です。一般の VRM アプリで11動作が一覧に出るとは限りません。外部で動作をそのまま使うなら GLB が手軽です。Three.js と @pixiv/three-vrm では、下の例で VRM 版も再生できます。

```js
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { minasePlayer } from './player.mjs'

const loader = new GLTFLoader()
loader.register(parser => new VRMLoaderPlugin(parser))
const gltf = await loader.loadAsync('../out/minase_v3.vrm')
scene.add(gltf.scene)
const actor = minasePlayer(gltf)
actor.seek('Notice', 0.75) // せりふの先頭から 0.75 秒
```

`seek` は中で VRM の更新まで行います。付属動作の再生中は、同じコマでさらに `vrm.update` を呼ぶと揺れが重なります。外部の動きへ戻す際は `actor.release()` を呼びます。

車、シート、シートベルト、ハンドル、喫茶店、食器は確認用の別部品です。人物ファイルには含めていません。`stage.mjs` の `makeStage('drive')`、`makeStage('window')`、`makeStage('cafe')` と `view.mjs` の座標合わせを利用できます。着席時はモデル全体の表示位置を Y 方向に `336 * 1.68 / 1006` m 上げてセットに合わせます。ハンドルの半径は約 17.2 cm、握る部分の直径は約 3.1 cm です。

## 確認した範囲

- GLB と VRM を別々に読み込み、11動作の始点と終点を含む各734コマで、変形後の三角形を調べました。脚と布、指とハンドル、髪と腕、イヤリングと髪など、小物がある場面だけの組み合わせも含めて25通りです。検査した範囲で交差はありませんでした。詳細は [checks.json](../out/v3/checks.json) にあります。
- 輪郭線用の面は検査対象から外しています。すべての面同士や、コマの間、異なる椅子やハンドル、外部モーション、外部アプリの物理演算までは保証できません。服で隠れる腰の内側は省略しています。
- v2 の対照画像では v2 の VRM に同じ人型の骨の角度を入れ、従来の揺れが落ち着くまで待ちました。注意は `angry`、笑顔は `happy` と `blink` を使い、母音も同じ時刻に合わせました。
- VRM の作者欄と利用設定は v2 の仮設定を引き継ぎました。作者は「未設定」、利用者は作者のみ、非営利の個人利用、再配布は不可です。公開や収益化に使う場合は権利者の方針に合わせて `vrm.h` のメタデータを設定してください。

## 作り直し方

`shorts/drive_manner/cpp_avatar/` から実行します。C++17、libpng、Python と Pillow・jsonschema・referencing、Node.js と npm、Playwright と Chromium、FFmpeg が必要です。初回は表示用のライブラリと VRM の検査用定義を `v3/.cache` に取得します。原画、補助画像、比較用の `out/minase_v2.vrm` を読みます。出力先は v3 専用です。

```sh
make -f v3/Makefile model     # GLB
make -f v3/Makefile preview   # GLB、VRM、画像、オフライン画面
make -f v3/Makefile test      # 上記と検査
make -f v3/Makefile movies    # GLB から動画５本
make -f v3/Makefile all       # 全部
```

`preview.html` は作成時点の２つのモデルを内蔵します。モデルファイルを手で差し替えた場合、`make -f v3/Makefile package` で画面を作り直せます。
