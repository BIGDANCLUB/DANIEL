# DM-006　あおば公園前の急停止

[確認ページ](out/index.html)　｜　[一覧画像](out/overview.jpg)　｜　[動きの確認動画](out/motion.mp4)　｜　[ワゴンの各部](../wagon3d/out/overview.jpg)

[台本 v2 の画の表](../dm006/script_v2.md) と [描き方の決まり](../dm006/factcheck_v1.md) に合わせた、車・舞台・動線の確認用です。キララはピンクの服の仮人形です。本人のモデル、声、セリフ字幕、通報用スマホの操作や会話中の細かな芝居はこの確認版の範囲外です。聞き取りの途中で終わります。

## 最初に見るところ

- `out/index.html` はファイルのままブラウザで開けます。動画の横か下のボタンで各場面に移り、下の写真を押すと大きく表示します。モデルの読込みは不要です。
- MP4 は 1280 × 720、24 fps、992 コマ、約 41.3 秒、無音です。前後のカメラ名、時間が飛ぶ箇所、記録の再生にだけ小さな見出しを付けました。
- 軽のドラレコ映像も等速・見出しなしで収録しました。[後方の 5 秒](out/dashcam_rear.mp4) は接近から右へ出るところまで、[前方の 4.75 秒](out/dashcam_front.mp4) は前へ入るところから停車後までです。[撮影時刻と形式](out/feeds.json) も確認できます。
- [ミラー](out/views/mirror.jpg) → [軽の後方カメラ](out/views/rear.jpg) → [右から追い越す](out/views/overtake.jpg) → [左へ戻る](out/views/return.jpg) → [軽の前方カメラ](out/views/front.jpg) → [停止後の間隔](out/views/space.jpg)
- [降車](out/views/exit.jpg) → [ワゴンの前を回る](out/views/around.jpg) → [助手席の閉じた窓](out/views/closed.jpg) → [車内から公園名](out/views/landmark.jpg) → [パトカー](out/views/patrol.jpg) → [警察官](out/views/arrive.jpg) → [後席の夫と子](out/views/watch.jpg)
- [後席の寄り](out/views/feet.jpg) では覆い、ベルト、星のブランケット、くつ下が見えます。子どもの顔は隠しています。夫はキララが降りた後も隣に座ったままです。

## 3Dで確認する

`shorts/drive_manner/` で次のコマンドを実行し、[3D 確認ページ](http://127.0.0.1:8066/aori3d/viewer.html) を開きます。Three.js と three-vrm は下記の staff のキャッシュを使います。WebGL 2 を使えるブラウザが必要です。

```sh
python3 -m http.server 8066 --bind 127.0.0.1
```

場面を選び、スライダーでコマ送りできます。「真上」は進行方向が上です。「ワゴンを回して見る」ではドラッグで回転、ホイールで拡大できます。「ワゴン単体で確認する」では左右の前ドア、運転席の窓、ブレーキ灯、ヘッドライト、左右の方向指示器とハザードを試せます。後席の夫も一緒に表示します。

## ファイルと座標

| ファイル | 役割 |
| --- | --- |
| [out/aori.glb](out/aori.glb) | 道路、歩道、植栽、店、公園と看板。固定した背景だけを収録 |
| [ワゴン](../wagon3d/README.md) と [夫](../cpp_avatar/husband/README.md) | GLB はチャイルドシートと子どもを含み、夫と運転者を別に読み込む |
| [stage.mjs](stage.mjs) | 既存のミントの軽、パトカー、一般車、新しいワゴンと人物を配置。ステージ全体の入口 |
| [motion.mjs](motion.mjs) | 秒から車、人物、ドア、窓、灯火の状態を計算。前のコマに依存しない |
| [cast.mjs](cast.mjs) ・ [standin.mjs](standin.mjs) | 水無瀬 v4、警察官 v2 と仮人形。夫は [passenger.mjs](../cpp_avatar/husband/passenger.mjs) で着席 |
| [views.mjs](views.mjs) ・ [edit.mjs](edit.mjs) | カメラとカット割り。[編集表](out/edit.json) に各カットの開始コマと長さを保存 |

単位は m で上が +Y、進行方向が +Z、左が +X。全長 445 m の直線で、交差点と横断歩道は置いていません。進行側の車線中心は X = 0 と −3.50、対向側は −8.25 と −11.75。境の白い破線は 4 m を塗り 6 m 空けました。中央分離帯に低木を置いています。左端の退避スペースは Z = −19 から +16 の間で縁石が X = 5.65 まで広がります。架空の「あおば公園」の入口、歩道、木々、ベンチ、遊具があります。[看板の原画](aoba.svg) は手で線を引いたものです。

### 動きの時刻

下の秒数は `set.pose(t)` に渡す舞台の時刻です。確認動画では一部をゆっくり見せてから記録を再生するため、動画内の秒数とは異なります。

| 舞台の秒数 | 状態 |
| --- | --- |
| 0 〜 3.06 | 左車線でワゴンが後ろから迫る。車間は約 1.29 m まで縮まる |
| 4.04 〜 6.12 | 右へ移動して追い越す。真上の画では右車線が画面右 |
| 7.35 〜 9.45 | 軽のすぐ前に戻る |
| 9.64 / 9.96 | ワゴンが急ブレーキ。0.32 秒後に軽もブレーキ |
| 11.10 / 11.382 | 順に停止。バンパー間は約 97 cm。後続の一般車は右車線を通過 |
| 11.44 〜 14.36 | ワゴンの運転席の窓と前ドアを開く。仮人形が降りて閉じる |
| 14.28 〜 21.69 | ワゴンの前を回り、歩道側から軽の助手席へ。2 台のすき間を通らない |
| 21.97 〜 25 | 閉じた窓に向けて指さす。水無瀬は車内に留まる |
| 25 | 時間経過を挟み、軽の後ろに停車したパトカーへ切り替える |
| 25.19 〜 30.12 | 警察官が歩道側を歩いてくる。聞き取りは 34.28 秒まで |

### 組み込みと運転者の差し替え

[viewer.html](viewer.html) の import map と同じ設定で、aori3d から読み込みます。カメラと照明を含めた例は [viewer.mjs](viewer.mjs) にあります。

```js
import {createSet, dashcam} from './stage.mjs'

const set = await createSet()
scene.add(set.root)
const {state, wagonLamps} = set.pose(11.382)
const {eye, at, fov} = dashcam(set.kei, 'front')
```

- `dashcam(set.kei, 'rear')` は軽から後方へ向けたカメラです。ワゴンの正面が近づきます。ルームミラー用の反転はしません。`'front'` ではワゴンの背面と黄色いステッカー、左右と上の赤い制動灯が見えます。記録の再生も同じカメラと時刻の状態を使います。
- `createSet({driverFactory})` に実モデルの準備関数を渡せます。引数はワゴンの車体グループです。読み込み後に人物の `group` をその子にして `{ group, pose(state) }` を返します。非同期でも構いません。腰を `userData.driver_hip` に合わせ、`state.driver` の車内座標 `x, z, yaw`、降車の `swivel, out, step`、歩行の `distance, walk`、指さしの `point`、振り向きの `facePolice` を使えます。姿勢は絶対値で更新します。
- 仮人形の手足に合わせてあるため、実モデルに替えるときはハンドル、ドア、接地、窓と指先の距離を再確認してください。別作業の `cpp_avatar/galmom/` は読み書きしません。

## 再生成

このリポジトリの `shorts/drive_manner/aori3d/` で実行します。既存の `cars3d/out/kei_mint.glb`、`highway3d/out/` の patrol・sedan・wagon・compact、`merge3d/out/driver.glb`、`town3d/out/day.hdr`、`cpp_avatar/out/minase_v4.vrm`、`cpp_avatar/police/out/police_v2.vrm`、`cpp_avatar/staff/out/staff_v2.vrm` を使います。

Python 3、NumPy、Pillow、OpenCV、embreex、jsonschema、referencing、g++、OpenMP、libpng、Make、Node.js 22、Playwright と Chromium、FFmpeg と ffprobe、Noto Sans CJK JP を使いました。FFmpeg は SVG の読込み、drawtext、libx264 が必要です。既存の生成物とキャッシュが揃っている環境では再取得は不要です。

| コマンド | 処理 |
| --- | --- |
| `make deps` | 初回に必要な場合に staff の JS 依存と town3d の CC0 素材を準備。VRM 用スキーマの準備は [夫の手順](../cpp_avatar/husband/README.md) を参照 |
| `make model` / `make models` | 背景だけを生成 / 背景、ワゴン、夫を生成 |
| `make verify` | 車輪、VRM、3 ファイルの glTF、舞台の動きとカメラの検査 |
| `make views album` | 車両単体と舞台の静止画、両方の一覧画像、確認ページを更新 |
| `make motion` | 全コマを描画し MP4 に変換。中間画像は `.tmp/frames/` に保存 |
| `make feeds` | 等速の後方・前方カメラを別ファイルに出力。中断時は同じ入力で `node render.cjs --feeds --resume` |
| `make resume` | 同じ入力・カット割りで中断したときに限り、未保存のコマから再開 |
| `node render.cjs --motion front frontRecord` → `make encode` | 全コマと編集表がある状態で前方カメラの 2 カットだけを差し替える例 |
| `make viewer` | 3D 確認ページを Chromium で操作、画面を `.tmp/` に保存 |
| `make review` | 確認ページの動画 3 本、場面ボタン、リンク、PC とスマホの幅をブラウザで検査 |
| `make all` | 3 モデルから確認動画まで順に作り直す |

## 検査結果

- [glTF Validator](out/validation.json) で舞台、ワゴン、夫の 3 ファイルともエラー 0、警告 0。[夫の VRM 1.0 の検査](../cpp_avatar/husband/out/schema.json) と [車輪の検査](../wagon3d/out/geometry_checks.json) も実施しました。
- [動線の検査](out/checks.json) は 1 秒に 120 回、ミラーを含む車の外形を上から囲んだ長方形で判定します。最接近時の分離軸方向の間隔は約 69 cm、停止後の前後の間隔は約 97 cm。一般車は大きめの長方形で確認し、同方向の 5 台が右を通過します。パトカーと軽の間隔は約 3.26 m。右前ドアの開閉中もミラーを含む外形から白い破線の中心まで 57 cm ほど残ります。歩行は体の中心に 30 cm の余裕を持たせて進路を検査します。全身の衣服や指の一つ一つの接触を判定する検査ではありません。
- 720p の前方カメラで停止時のステッカーは約 210 × 104 px。窓の開閉、ドア、各灯火、時間経過によるパトカーの切り替えも検査します。[動画の形式とコマ数](out/movie.json) は書き出し後に ffprobe で確認します。
- [素材と利用条件](LICENSES.md)
