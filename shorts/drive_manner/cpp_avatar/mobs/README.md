# DM-007　3人のドライバー v1

[3人の一覧](out/overview.jpg) ・ [顔だけの比較](out/faces.jpg) ・ [舞台での試写](out/stage.jpg) ・ [舞台のカットに合わせた動画](out/cuts.mp4) ・ [「はぁ？」の動画](out/haa.mp4) ・ [360度の動画](out/turn.mp4) ・ [操作できる3D確認画面](out/preview.html)

いちばん早く見るには **`out/preview.html` を保存してブラウザーで開きます**。3体と3台を1ファイルに収めています。サーバーもインターネット接続も不要です。WebGL 2 と gzip 展開に対応した環境で使えます。検査には Chromium を使いました。

- 「顔」「運転席」「手元」を切り替え、左右にドラッグして向きを変えます。「顔」と「手元」は一周できます。「運転席」は車内の見える範囲に絞っています。
- 「はぁ？」で口が開きます。「口の開き」を 0% に戻すと、怒ったまま口を閉じます。
- 「個別 #8〜10」は各人の演技を同時に見比べます。「首ふり #12」は3人の口がそろい、首の揺れ方が少しずつ違います。「再生」で1.5秒、下のバーで好きな時点に移れます。個別の3人表示で「口の開き（1）」は会社員の値です。手で動かすと3人に同じ値を使います。

## 人物と見本

| 役と VRM 1.0 | 顔と衣装 | 「はぁ？」 | 外見を決めた8方向の絵と動画 |
| --- | --- | --- | --- |
| [モブ1](out/mob1_v1.vrm)　40代の会社員 | 面長、横分け、白いこめかみ、細い眼鏡。白いシャツと緩めたえんじのネクタイ | #8　目をむき、黒目を小さくして縦に口を開ける | [絵](../../art/mob3d/mob1/spin/sheet.png) ・ [動画](../../art/mob3d/mob1/spin/spin.mp4) |
| [モブ2](out/mob2_v1.vrm)　30代の女性 | 丸いあご、耳に掛けた栗色のボブ、目元のほくろ。薄い青の上着と生成りのニット | #9　左右のまゆを少し違う高さにつり上げ、短く言い返す | [絵](../../art/mob3d/mob2/spin/sheet.png) ・ [動画](../../art/mob3d/mob2/spin/spin.mp4) |
| [モブ3](out/mob3_v1.vrm)　60代の男性 | 幅の広いあご、短い白髪、太いまゆ、目尻のしわ。オリーブ色の作業上着 | #10　あごを引いてにらみ、広い口を最後まで開ける | [絵](../../art/mob3d/mob3/spin/sheet.png) ・ [動画](../../art/mob3d/mob3/spin/spin.mp4) |

最初に画像生成で各人の見本を作りました。各 `spin/` に原画 `sheet.png` と指示文 `prompt.txt`、8枚を順に見せる `spin.mp4`（1周6秒、3周）があります。その後、見本を見ながら顔の面、髪の束、目・口の動き、服を C++ で組み立てました。[turn.mp4](out/turn.mp4) は完成した VRM を2度ずつ回して撮った1周6秒の動画です。

## 「はぁ？」の使い方

店員 v2 と共通の22種に、強い反応の `haa` を1つ追加しました。値はすべて 0〜1 です。

| 用途 | 表情名 |
| --- | --- |
| 母音 | `aa`　`ih`　`ou`　`ee`　`oh` |
| まばたき | `blink`　`blinkLeft`　`blinkRight` |
| 視線 | `lookUp`　`lookDown`　`lookLeft`　`lookRight` |
| 気持ち | `angry`　`happy`　`sad`　`surprised`　`relaxed` |
| 店員と共通の追加表情 | `bow`　`firm`　`press`　`smilingEyes`　`troubled` |
| 今回の追加表情 | `haa` |

**`haa` が目・まゆ・口角、`aa` が「は」の開き**です。`haa` を上げ、`aa` を 0 → 1 → 0 と動かすと、言い終わった後も視線と怒りが残ります。普通の怒りは `angry` を使います。`haa` を最大にする時は `angry`、`surprised`、口を結ぶ `press` を 0 にして重なりを避けます。表情を消す時は使った値をすべて 0 に戻します。

動画は無音で、動きの長さは仮です。個別では口を開き始める時刻が順に 0.23、0.16、0.26 秒、閉じ切る時刻が 1.08、0.91、1.18 秒です。#12 は全員 0.14〜0.98 秒にそろえ、割り込んだ車の方を見ながら左右へ約5.6度ずつ振ります。収録後は秒数を合わせるか、母音の値を直接渡せます。

## 運転席で使う

**VRM 単体は標準の T ポーズ**です。座り方、両手の握り、ベルトの通り道、個別と #12 の演技をファイル内にも保存しました。一般の VRM アプリは独自データを自動再生しません。[driver.mjs](driver.mjs) が着席させ、肩と腰にベルトを作ります。車・座席・ハンドルは [exit3d](../../exit3d/README.md) のものです。

### DM-007 の舞台に載せる

舞台の [stage.mjs](../../exit3d/stage.mjs) から `createSet({ mobs: true })` を使うと、仮役と3人を入れ替えます。舞台のカメラを使う場合は [views.mjs](../../exit3d/views.mjs) の `studio(renderer, { mobs: true })` でも切り替えられます。舞台側が人物を読み込むので、別途 `driver()` を呼ぶ必要はありません。

```js
import { studio, stills } from '../../exit3d/views.mjs'

const view = await studio(renderer, { mobs: true })
view.render('mob1', stills.mob1, 0.5, { reaction: { cut: 8, seconds: 0.42 } })
view.render('blink2', stills.blink2, 0.5, { reaction: { cut: 12, seconds: 0.42 } })
```

走行の時刻と発話開始からの秒数は独立です。`reaction.cut` が 8、9、10 の時はその人が、12 の時は3人が話します。舞台の無音版は口を閉じる設定です。#11 の走行と本編の編集は舞台側で扱います。

[cuts.mp4](out/cuts.mp4) は、[舞台の仮編集](../../exit3d/edit.mjs) から発話の顔が映る6カットだけを抜き出した試写です。24 fps、108コマ、4.5秒です。#8〜10 は各23、25、21コマの中で口を開閉し、#12 は13コマずつ3人に切り替えます。#12 はカメラの切り替えで声が途切れないよう、3カットで1本の発話時刻を使います。口を閉じた直後のにらみまでを39コマに割り当てました。確定した音声がある場合は、収録に合わせた秒数を優先してください。

[cuts.mjs](cuts.mjs) の `faceCue` は本編の通しコマ番号を受け取り、顔が映る6カットでだけ発話の指定を返します。次の関数を上の `view` と組み合わせると、舞台のファイルを変更せずに確認できます。

```js
import { atFrame } from '../../exit3d/edit.mjs'
import { faceCue } from './cuts.mjs'

function playFrame(index) {
  const { name, t, u } = atFrame(index)
  view.render(name, t, u, faceCue(index))
}
```

### 1台だけ読み込む

このディレクトリの ES モジュールから呼ぶ例です。`scene` は用意済みの Three.js シーンとし、`three`、`three/`、`@pixiv/three-vrm` を同じ Three.js に解決します。

```js
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { cars, driver } from './driver.mjs'

const id = 1
const url = new URL('../../exit3d/out/' + cars[id - 1] + '.glb', import.meta.url)
const { scene: car } = await new GLTFLoader().loadAsync(url.href)
scene.add(car)
const person = await driver(car, id)
person.pose(0.42, 7 + id)
```

- `id` は 1、2、3 の順で `mob1_sedan`、`mob2_compact`、`kei_truck` に対応します。
- 毎フレーム `person.pose(発話開始からの秒数, カット番号, 表情の上書き)` を呼びます。カット 0 は待機です。例えば `person.pose(0, 0, { haa: 1, aa: 1 })` で大きく開け、`person.pose(0, 0, { haa: 1, aa: 0 })` で閉じます。
- すでに VRMLoaderPlugin で読んだ glTF があれば、`const person = driverPlayer(gltf, world.userData)` とし、`world.add(person.group)` を1回呼びます。`world` は車の `World` ノードです。車なしで使う時は第2引数を省略できます。
- `pose()` は元の骨に直接回転を入れ、表情の更新まで行います。正規化した骨を上書きする処理は停止しています。不要な時は `person.webbing.visible = false` でベルトだけ消せます。

### 座面と手の位置

車のローカル座標はメートル単位、上が +Y、前が +Z、運転者の右が −X です。`World.userData.driver_hip` を基準に、腰の骨を次の量だけ上・前へずらします。

| 人物 | 上へ | 前へ |
| --- | ---: | ---: |
| 1 | 47 mm | 25 mm |
| 2 | 42 mm | 21 mm |
| 3 | 38 mm | 21 mm |

`glTF.extras.driver` に `referenceSeat`、`offset`、人体52本の親相対回転 `rotations`（x, y, z, w）、左右の手の位置 `grip`、幅45 mm の `belt`、`fps`、`takes` があります。各演技は毎秒30コマで両端を含む46点、角度はラジアンです。別の形式へ書き出す際は独自の `extras` が失われないようにしてください。

基準のハンドル中心は腰基準点から上へ 0.265 m、前へ 0.516 m、半径 0.167 m です。`steering_center`、`steering_axis`、`steering_radius`、`floor_y` が変わると [rig.mjs](rig.mjs) が手足を解き直します。ベルトの固定点と指の曲がりは今回の3台に合わせた値です。別の車では [performance.mjs](performance.mjs) の経路と握りを再確認してください。

## 確認画像

| ファイル | 見るところ |
| --- | --- |
| [overview.jpg](out/overview.jpg) | 左からモブ1・2・3。上から正面、斜め、真横、「はぁ？」、運転席 |
| [faces.jpg](out/faces.jpg) | 車、服、首を隠し、頭頂からあごまでを同じ高さにそろえた通常顔と反応 |
| [lineup.jpg](out/lineup.jpg) | 左から金森 v2、モブ1、モブ2、水無瀬 v6、モブ3、警察官 v2、店員 v2。上は昼、下は車内の光 |
| [mob2_faces.jpg](out/mob2_faces.jpg) | 左から水無瀬 v6、モブ2、姫野キララ v1。上は頭部、下は髪を隠して目からあごまでの大きさをそろえた比較 |
| [angles.jpg](out/angles.jpg) | 45度ごとの8方向。後頭部、耳、眼鏡のつる、えりの回り込み |
| [expressions.jpg](out/expressions.jpg) | 1人2段。上は通常、怒り、強い反応、発声、半開き、言い終わり。下はまばたき、あ、い、う、え、お |
| [windows.jpg](out/windows.jpg) | 各車の右窓から見た発声前と発声中 |
| [fit.jpg](out/fit.jpg) | 右窓、座った全身、右手を外と内から見た寄り。全身の欄はベルトと車体を隠して確認 |
| [motion.jpg](out/motion.jpg) | #8、#9、#10、#12 の順に、各 0、0.21、0.41、0.78、1.20、1.35 秒 |
| [stage.jpg](out/stage.jpg) | 舞台の実カメラと3人を使った試写。上は #8〜10、下は #12。演技は比較用にすべて 0.42 秒 |

[haa.mp4](out/haa.mp4) は各1.5秒、計6秒です。最後の #12 は首ふりを比べるため3人を縦に並べています。運転席の一覧と正面寄りのカメラでは、手や顔を隠すダッシュボードと手前のガラスを画面から外しました。車内の見え方は窓越しの画像と舞台での試写で確認できます。

## 検査と調整

- [glTF Validator](out/validation.json) では3体とも **エラー 0、警告 0** です。VRM 独自拡張などの情報メッセージは残ります。[VRM 1.0 スキーマ](out/schema.json) と Three.js で人体ボーン52本、表情23種、サムネイル、演技データも調べました。
- [着席の測定値](out/fit.json) は mm 単位です。左右の手のひらと各指で、ハンドルの輪に最も近い頂点は 0.13 mm 以内です。各人とも2つの演技で、手首のずれは記録精度で 0 mm でした。

| 人物 | 髪から天井 | 靴底と床 | 肩ベルトと衣服 | 腰ベルトと衣服 |
| --- | ---: | ---: | ---: | ---: |
| 1 | 37.16 | 0.59 | 2.05 | 5.77 |
| 2 | 44.92 | 0.36 | 3.19 | 4.19 |
| 3 | 88.29 | 0.18 | 4.49 | 3.70 |

天井は髪の最上点から上向きに、ベルトは両端と中央から体の方向に測った最小値です。輪には直径33.6 mm の円形断面を使いました。これは指定の車で調べたサンプル値です。全ポリゴン同士の接触判定や、別の車での衝突検査は含みません。

目で見て直した主な点をまとめました。

| 確認した画 | 調整した3点 |
| --- | --- |
| 顔のアップ | 開口時のあごのくぼみ、まぶたの隙間、目尻で途切れる線 |
| 横顔・後頭部 | 耳とボブの重なり、白髪に出る規則的な黒い筋、肩と袖の色の段差 |
| 運転席 | 指が輪に入りすぎる箇所、ベルトと上着の重なり、靴底の床への沈み |
| 動画と舞台 | #12 の視線の向き、まばたきが重なる時刻、会社員の髪に重なる後部ランプの映り込み |

## 作り直す

既存のプロジェクト内で `shorts/drive_manner/cpp_avatar/mobs/` に移動して実行します。完成品を開くだけなら再生成は不要です。原画と指示文は保存済みです。

- C++17、libpng、Make、Python 3（Pillow、NumPy、jsonschema、referencing）、Node.js、Playwright と Chromium、FFmpeg と ffprobe が必要です。表示・変換ライブラリは [店員の Makefile](../staff/Makefile) の `deps` と同じものを使います。
- 形状と出力には `../staff/src/`、`../staff/v2/`、`../staff/out/staff_v2.vrm` を使います。依存パッケージを用意する場合は `make -C ../staff deps`、店員 v2 を生成する場合は `make -C ../staff -f v2/Makefile model` です。検査には店員側の `.cache/schemas/` も使います。
- 車内や手元には [exit3d/out/](../../exit3d/out/) の `mob1_sedan.glb`、`mob2_compact.glb`、`kei_truck.glb`、並びの確認には金森、水無瀬、警察官、店員、キララの上記バージョンの VRM が必要です。舞台での試写と仮編集の確認には道路や周囲の車など [舞台一式](../../exit3d/README.md) を使います。

| コマンド | 結果 |
| --- | --- |
| `make model` | 3体を1人ずつ生成し、各自の顔を撮ってサムネイルを埋め込む |
| `make verify` | glTF、VRM、表情、手、ベルト、頭上、足元の検査 |
| `make preview` | 比較画像と運転席の一覧を出力 |
| `make stage` | 舞台のカメラと載せ替えを確認し、こちらの `out/stage.jpg` だけに出力 |
| `make viewer` | オフライン用 HTML を作り、通信を切った状態で操作とスマホ幅を検査 |
| `make movie turn` | 演技と回転の2本を順番に書き出し、全コマを復号して長さと大きさを検査 |
| `make cuts` | 舞台の編集から個別3カットと #12 の3カットを抜き出し、3人の反応を付けて試写 |
| `make all stage cuts` | 上記を一通り実行 |
| `bash ../../art/mob3d/spin.sh` | 既存の8方向の絵から原画の動画だけを再生成 |

Linux では利用できる先頭の2コアに実行を制限し、各工程を順に処理します。動画は連番画像を残さず FFmpeg に直接渡します。作業用ファイルは `.tmp/`、完成品は `out/` です。`out/` と MP4 はこのリポジトリの Git 除外対象です。

利用設定と出典は [LICENSES.md](LICENSES.md) にあります。
