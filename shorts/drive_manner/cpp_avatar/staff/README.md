# 喫茶 葉あかり の店員 V1

「傷を嫌って２台分とめる男」に登場する、28歳の男性店員です。短い黒髪で、口角を少し上げています。白いシャツと深緑のエプロンを着て、黒のスラックスに茶色の革靴を合わせました。胸の刺繍は小さな葉が１枚です。

**[縦長の動画を見る](out/service.mp4)**　・　**[ブラウザで動かす](out/preview.html)**　・　[VRMを開く](out/staff_v1.vrm)　・　[GLBを開く](out/staff_v1.glb)

`out/preview.html` は、モデルと表示に必要なコードを含む１つのファイルです。パソコンに保存し、WebGL 2 が使える Chrome などで開けます。ネット接続は不要です。動作を選ぶと見どころで止まります。ドラッグで角度を変え、再生位置や表情を選べます。背景を「透明」にして PNG を保存すると、縦長の素材を切り出せます。

動画は 1080 × 1920、毎秒30コマ、11.5秒、音声なしです。接客の動作を続けて見られます。単体の動作では台本に合わせて口の開き方と時刻を手でつけました。

## 画像で確かめる

| 画像 | 見どころ |
| --- | --- |
| [ショートの画角](out/scenes.jpg) | 窓の案内、お辞儀、首振り、皿を運んで置く場面 |
| [４方向](out/views.jpg) | 立ち姿と顔を正面、斜め前、横、後ろから撮影 |
| [全身の原画と３Ｄ](out/comparison.jpg) | Tポーズの原画と、同じ角度から撮ったVRM |
| [顔の原画と３Ｄ](out/face_comparison.jpg) | 前髪、眉、目尻、口元と襟を比較 |
| [表情と口の形](out/expressions.jpg) | 基本の笑顔、こまり笑い、目線、まばたきと母音 |
| [接客の動き](out/motion.jpg) | 左から右に時刻を追い、首と手の動きを確認 |
| [配膳](out/service.jpg) | ２歩進み、皿を置き、両手を離す。真横からの姿と手元の寄り |
| [水無瀬、店員、金森](out/lineup.jpg) | ３人のVRMを同じ床、同じ縮尺、同じカメラで撮影 |
| [本編の２カット](out/draft2.jpg) | 元の背景・字幕・カメラで、店員の読み込みだけを替えた６枚 |

個別の画像もあります。[正面](out/front.png)　[斜め前](out/oblique.png)　[横](out/side.png)　[後ろ](out/back.png)　[顔](out/portrait.png)　[葉の刺繍](out/leaf.png)　[背中の結び目](out/bow_detail.png)　[革靴](out/shoes.png)　[皿と指](out/plate_close.png)

## モデルと動作

- 水無瀬 V3、金森 V1 と同じ方式で、C++17 で曲面、髪束、服、顔のパーツ、指、輪郭線、色、骨の重みと動作を作り、バイナリを書き出します。原画は形や色の参考です。顔や服はどの角度からでも見られます。
- [身長の実測](out/height.json) は靴底から髪の先までです。水無瀬 167.9 cm、店員 171.9 cm、金森 180.1 cm でした。３人の VRM Humanoid の骨は52本で、名前と親子関係はすべて同じです。店員のスキンはエプロンの結びひも用に２本加えて54本です。
- VRM 1.0 の初期姿勢は T ポーズです。通常の VRM アプリから表情や人型の骨を使えます。付属の演技データは水無瀬と同様に独自形式です。`extras.staffPerformance` を [player.mjs](player.mjs) で読みます。一般的な VRM アプリには７つの動作が一覧に出ない場合があります。
- GLB は腕を下ろして立った姿から始まります。７つの動作が glTF 標準のアニメーションに入っています。両形式とも単位はメートル、上は +Y、正面は +Z です。色と影を描き込んだ `KHR_materials_unlit` のモデルです。24パーツ、239,024頂点、418,168三角形で、うち155,952三角形が輪郭線です。
- 皿、プリン、テーブルは [cafe.mjs](cafe.mjs) に分けています。モデル内の `ServingPlate` は皿の底の位置を示す空のノードです。運ぶときは両手について動き、テーブルに置いたら止まります。皿の大きさを変えると指との位置関係が変わります。

| 動作名 | 秒数 | [台本](../../scripts_v2.md)の場面 |
| --- | ---: | --- |
| Stand | 1.6 | 微笑んで立つ静止ポーズ |
| Window | 2.5 | 10「あの、白線の上の黒いお車…」と窓を示す |
| Bow | 2.4 | 12「先に停め直しをお願いします」とお辞儀 |
| No | 2.1 | 14「お取り置きは、できません」と笑顔で首を横に振る |
| Carry | 2.0 | 17の前に、両手で皿を運ぶ |
| Place | 2.5 | 17「お待たせしました〜」とテーブルに置く |
| Vowels | 2.5 | あ・い・う・え・おを0.5秒ずつ |

基本の笑顔は表情の値をすべて0にした状態です。VRMには標準17種と追加５種の表情があります。[読み込み時の全名称](out/loaded_vrm.json)も確認できます。

| 表現 | 指定する名前 |
| --- | --- |
| お辞儀、こまり笑い、きっぱり、目を閉じて笑う、唇を合わせる | bow、troubled、firm、smilingEyes、press |
| まばたき、左目、右目 | blink、blinkLeft、blinkRight |
| あ、い、う、え、お | aa、ih、ou、ee、oh |
| 本人の左、右、上、下を見る | lookLeft、lookRight、lookUp、lookDown |

GLB で両目を閉じるときは `blinkLeft` と `blinkRight` の両方を使います。

### Three.js での再生

`three` と `@pixiv/three-vrm` を読み込める環境で、店員とテーブルを同じ座標系に置きます。この例では、皿がテーブルに着いた直後の姿を表示します。

```js
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { staffPlayer } from './player.mjs'
import { makeDish, makeTable } from './cafe.mjs'

const gltf = await new GLTFLoader().register(p => new VRMLoaderPlugin(p))
  .loadAsync('./out/staff_v1.vrm')
const player = staffPlayer(gltf)
const dish = makeDish()
const table = makeTable()
const mount = gltf.scene.getObjectByName('ServingPlate')
mount.add(dish)
scene.add(gltf.scene, table)

function pose(name, seconds) {
  dish.visible = name === 'Carry' || name === 'Place'
  table.visible = name === 'Place'
  player.seek(name, seconds)
  if (table.visible) table.updateShadow(mount.position.y)
}
pose('Place', 1.65)
```

再生中は毎コマ `pose` を呼びます。時刻は各動作の先頭からの秒数です。`seek` の中で VRM を更新します。外から重ねて `vrm.update()` を呼ぶ必要はありません。通常の姿勢制御に戻すときは皿とテーブルを非表示にして `player.release()` を呼びます。GLB の場合は Three.js の `AnimationMixer` で動作を選び、同じ名前のノードに皿を付けられます。

### 既存のショートでの確認

[draft2_staff.mjs](draft2_staff.mjs) は既存の `barista()` と `act(t,s,id,w,blink)` に合わせた差し替え用モジュールです。既存のカット番号15と21は台本の10と14に対応します。カット15では、開いた手と顔が一緒に映るように立ち位置と体の向きを調整しています。口とまばたきには既存の時刻データを使います。

`make draft2` は [test_draft.cjs](test_draft.cjs) のブラウザ内だけで、`/draft2/staff.js` の読み込み先をこのモジュールに替えます。手元の本編のファイル、描画済みのコマ、動画には変更を加えません。元の本編で店員が映らないお辞儀と配膳は、単体の確認動画と確認画面で見られます。

## 原画と作り直し

水無瀬の [scenes.jpg](../out/v3/scenes.jpg) を絵柄の参考に、内蔵の画像生成を使いました。５枚はそれぞれ新しい `codex exec` プロセスで１枚ずつ作りました。正面を先に作り、残り４枚は正面も参照しています。実際の指示文は同じ名前のテキストに保存しました。

| 原画 | 画像生成に渡した指示 |
| --- | --- |
| [正面](ref/front.png) | [front.txt](ref/front.txt) |
| [斜め前](ref/oblique.png) | [oblique.txt](ref/oblique.txt) |
| [横](ref/side.png) | [side.txt](ref/side.txt) |
| [後ろ](ref/back.png) | [back.txt](ref/back.txt) |
| [顔](ref/face.png) | [face.txt](ref/face.txt) |

この環境の CLI では、画像パスと指示文の区切りに `--` を入れました。以下はリポジトリの先頭から正面１枚を作るときの形です。モデルのビルドでは原画を作り直しません。

```bash
codex exec --skip-git-repo-check --dangerously-bypass-approvals-and-sandbox \
  -i shorts/drive_manner/cpp_avatar/out/v3/scenes.jpg -- \
  "$(cat shorts/drive_manner/cpp_avatar/staff/ref/front.txt)"
```

モデル本体は [src/main.cpp](src/main.cpp) から生成します。[骨](src/rig.h)、[姿勢](src/pose.h)、[表情](src/morph.h)、[接客の動き](src/acting.h)、[出力するトラック](src/tracks.inc)、[VRM設定](src/vrm.h) を分けています。Blender は使いません。

| staff ディレクトリで実行 | 内容 |
| --- | --- |
| `make model` | C++17 と libpng で GLB を生成 |
| `make out/staff_v1.vrm` | サムネイルを撮影し、VRM を生成 |
| `make preview` | ２形式と既存の２人を読み直し、確認画像を出力 |
| `make verify` | 形式、身長、骨、表情、全動作と接触を検査 |
| `make viewer` | オフライン画面を作り、表示と保存を検査 |
| `make movie` | ５動作の縦動画を出力 |
| `make draft2` | 既存の本編で６枚撮影 |
| `make package` | 手元にある完成ファイルから ZIP を作成 |

生成と検査には g++、libpng、GNU Make、Node.js、npm、Playwright と Chromium、Python 3、Pillow、jsonschema、referencing、Noto Sans CJK JP、FFmpeg を使いました。JavaScript の表示用ライブラリは Makefile が `.cache` に準備します。初回にローカルにない検査用スキーマは VRM と glTF の公式リポジトリから取得します。３人の比較と検査には元のプロジェクトの水無瀬・金森のモデルとポーズ、本編での確認には既存の背景や字幕なども必要です。

## 検査の範囲と公開設定

- [検査のまとめ](out/checks.json) と [VRM拡張の検査](out/schema_vrm.json) に結果を保存しました。glTF Validator で両形式を確認し、VRM と揺れ物の拡張は別にスキーマ検査しました。
- [VRM](out/check_vrm.json) と [GLB](out/check_glb.json) をそれぞれ読み直し、７つの動作の始点と終点を含む475コマずつを検査しました。手と皿、手とテーブル、両手、エプロンと脚など、[検査対象](contact.mjs) は動作により12〜22組です。輪郭用の面は除きます。外部の動作やすべての衣服の重なりは対象外です。
- [確認画面](out/test_viewer.json) は Chromium をオフラインにして、幅1360と390ピクセルでの表示、再生、コマ戻し、透過PNGの保存を試しました。
- 作者名や利用条件は未指定なので、既存の２人に合わせて作者名を「未設定」、利用者を本人のみ、用途を個人の非営利目的、再配布を不可とする仮の値を入れています。公開や収益化の前に [src/vrm.h](src/vrm.h) の作者名と利用条件を確認してください。
