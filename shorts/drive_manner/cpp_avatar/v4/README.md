# 水無瀬 v4　顔と髪の比較

水無瀬だけを調整しました。[VRM](../out/minase_v4.vrm) と [GLB](../out/minase_v4.glb) は別名で出力しています。v3 のファイルと DM-001〜003 の本編はそのままです。

**最初に見るなら** [顔の一覧](../out/v4/compare_overview.jpg) と [表情を原画に重ねた画像](../out/v4/compare_reference_faces.jpg) がおすすめです。
[動かして比べる](../out/v4/preview.html) は 2 体の VRM を含む HTML です。保存して WebGL 2 と gzip 展開に対応するブラウザで開くと、通信なしで見られます。左右にドラッグして回転し、表情、光、アップと全身を切り替えられます。動きを選んで再生すると、両方が同じ時刻で動きます。

## 見た目の変更

| 部分 | 調整したこと |
| --- | --- |
| 顔の影 | [face.h](face.h) で顔とまぶたに共通の、正面を少し平らにした楕円体の法線を与えました。鼻や唇の凹凸に沿って細かい影が出にくくなり、光の側を変えると反対のほおに影が移ります。鼻の下とあごの下に小さな影を入れました。 |
| 輪郭 | 反転ハルの線を顔は細い茶色、髪の外側はやや太い黒紫にしています。原画の座標で顔は約 0.60、髪は内側 0.46、外側 0.93 です。あごの内側に小さな面を置き、遠くで線が細くなると MToon が画面に対して一定幅の線を補います。体の線は v3 のままです。 |
| 目とまゆ | [eyes.h](eyes.h) で上まぶたの線に強弱をつけ、先細りのまつげ、まぶたに沿う白目の影、青みのあるグレーの瞳に大小 2 つの光を描きました。まゆの傾きも表情ごとに変えています。驚いたまま目を閉じるときも白目が残りにくいようにしました。 |
| 鼻と口 | 鼻は短い印と横顔の形で見せます。[mouth.h](mouth.h) で閉じた口を細い線にし、開いた口に奥の暗い色、歯と舌を描きました。笑顔では目を弧にして口を開き、怒ると片方の口角を寄せます。強く泣く表情で涙が出ます。 |
| 髪 | [hair.h](hair.h) で毛束に沿って幅が変わる「天使の輪」を描き、こめかみと毛先に細い束を加えました。分け目と長さを保ち、後ろの束は元の髪の骨に結びました。 |

v3 にも輪郭と髪のつやがあり、顔の色は照明で変わらない作りでした。v4 はこの作りを生かし、顔とまぶたを MToon 1.0 に対応させています。[export.h](export.h) の影色は線形 RGB で `[0.841, 0.744, 0.782]`、`shadingToonyFactor` は 0.994、`shadingShiftFactor` は 0.733 です。明るい部分と影の 2 段を基本にしています。あごの補助線だけに `screenCoordinates` と幅 0.00127 を使います。

## 本編で使う

作品ごとに、水無瀬を読み込むファイル名の `minase_v3` を `minase_v4` に置き換えます。検証時はブラウザの中でこのリクエストだけを差し替えました。元ファイルを上書きする必要はありません。

| 作品 | 読み込み箇所 | 光の扱い |
| --- | --- | --- |
| DM-001 | [draft4_r3/film.js](../../draft4_r3/film.js) の `vrm('out/minase_v3')` | three-vrm が MToon を読みます。ほおの影は照明に追従します。 |
| DM-002 | [highway3d/queue.mjs](../../highway3d/queue.mjs) | 水無瀬を通常の GLTFLoader で読みます。モデルに持たせた薄い固定の影と反転ハルを使います。 |
| DM-003 | [slope3d/stage.mjs](../../slope3d/stage.mjs) | DM-002 と同じです。本編の車内での見え方は [差し替え画像](../out/v4/compare_films.jpg) で確認できます。 |

新しいシーンで光に反応する顔を見る場合は、平行光と半球光を置いてください。[light.mjs](light.mjs) に比較用の設定があります。VRM の 11 の動きは v3 と同じ `extras.minasePerformance` にあり、[v3/player.mjs](../v3/player.mjs) をそのまま使えます。GLB には通常のアニメーションが 11 本あります。

```js
// cpp_avatar/ を基準にした例。scene は作成済みの Three.js シーン。
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { minasePlayer } from './v3/player.mjs'
import { illuminate } from './v4/light.mjs'

const sun = new T.DirectionalLight()
const sky = new T.HemisphereLight()
illuminate(sun, sky, 'day')
scene.add(sun, sun.target, sky)
const loader = new GLTFLoader().register(parser => new VRMLoaderPlugin(parser))
const asset = await loader.loadAsync('./out/minase_v4.vrm')
scene.add(asset.scene)
const player = minasePlayer(asset)
player.seek('Vowels', 0.24) // 「あ」。seek が更新するので vrm.update の重ねがけは不要。
```

## 比較画像

[出力フォルダー](../out/v4/) の表情比較は、同じ欄の上が v3、下が v4 です。表情は左から、ふつう・笑う・おこる・おどろく・泣くの順です。各組でカメラ、照明、ポーズ、背景をそろえました。

| 光 | 一覧 | 正面 | 斜め | 横顔 | 顔のアップ |
| --- | --- | --- | --- | --- | --- |
| 昼の町 | [一覧](../out/v4/compare_day_angles.jpg) | [正面](../out/v4/compare_day_front.jpg) | [斜め](../out/v4/compare_day_angle.jpg) | [横顔](../out/v4/compare_day_side.jpg) | [アップ](../out/v4/compare_day_close.jpg) |
| 車内 | [一覧](../out/v4/compare_cabin_angles.jpg) | [正面](../out/v4/compare_cabin_front.jpg) | [斜め](../out/v4/compare_cabin_angle.jpg) | [横顔](../out/v4/compare_cabin_side.jpg) | [アップ](../out/v4/compare_cabin_close.jpg) |

- 昼は DM-003 の坂の町と同じ太陽と半球光を使っています。車内は同じ町の軽自動車を背景に、左の窓から入る光と反射光を想定しました。この 2 組は three-vrm の照明比較用です。背景は各カメラで一度描いて共有しています。
- [原画と角度の重ね図](../out/v4/compare_reference.jpg) と [表情の重ね図](../out/v4/compare_reference_faces.jpg) は左から原画、v3、v4、原画と v4 の 50% 合成です。[三面図](../ref_turnaround.webp) は原寸を座標の基準にし、[ポーズ集](../../../mamoru/ref/anime/poses/) の 011、012、049、051、057、058 は頭頂とあごを目安に合わせました。絵のカメラ位置は推定です。
- 顔の重ね図を見ながら、あごの幅、目尻、前髪のすき間、横から見た鼻と口、笑顔と泣き顔の口の大きさを順に直しました。斜めの奥側の目は絵よりやや細く、真横では口の開きが正面より小さく見えます。涙は表情で出る絵で、時間とともに流れる演出は入れていません。
- [あいうえお](../out/v4/compare_vowels.jpg) は元の動きから各母音を抜き出しました。[髪と左右の光](../out/v4/compare_hair_light.jpg)、[距離別の輪郭](../out/v4/compare_distance.jpg)、[全身](../out/v4/compare_body.jpg) もあります。髪や体の反転ハルは距離に応じて細くなります。

## 確認結果

- [構造と再生の検査](../out/v4/checks.json) で、スキンの関節 73、うち人体の骨 52、表情 24 の名前と対応、初期姿勢、ゆれ 11 系統・21 関節が v3 と一致しました。耳、イヤリング、体、服、靴の形と骨への結び付けは共通で、首はあごの直下の色だけを変更しています。
- VRM のメタ情報は v3 と同じです。作者は「ざまぁドライブ」、商用利用は `personalProfit`、メタ情報内の版は `3.0` のままです。サムネイルは v4 の顔です。
- VRM の動きと GLB の 548 個のアニメーションサンプラーを v3 と照合しました。11 本すべてを各形式 734 コマずつ再生し、骨と表情の数値を検査しています。表情の個別作動、イヤリングの揺れ、光を左右から当てたときのほおの明るさの入れ替わりも確認しました。
- glTF Validator では [VRM](../out/v4/validator_vrm.json) と [GLB](../out/v4/validator_glb.json) がともにエラー 0、警告 1 です。警告 `MULTIPLE_EXTENSIONS` は顔の材質に `KHR_materials_unlit` と `VRMC_materials_mtoon` を併記しているためです。両方の読み込み方法を実際に描画して確認しました。Validator の対象外の [VRM 本体と揺れの拡張](../out/v4/schema_vrm.json) は v3 にあるスキーマでも調べ、MToon は three-vrm 上で検査しました。
- [本編の確認記録](../out/v4/films.json) は 540 × 960 です。DM-001 の 3 場面、DM-002 の 2 場面、DM-003 の 4 場面を各版で描画し、比較画像には各作品 2 場面を掲載しました。全編の再出力はしていません。

### 1 コマの書き出し時間

| 撮影条件 | v3 の中央値 | v4 の中央値 | 増減 |
| --- | ---: | ---: | ---: |
| DM-003 の車内カット（字幕と合成を含む） | 159.30 ms | 165.35 ms | +3.80% |
| three-vrm で顔を描画、昼の光 | 174.85 ms | 185.75 ms | +6.23% |
| three-vrm で顔を描画、窓からの光 | 173.55 ms | 182.70 ms | +5.27% |

[全測定値と平均値](../out/v4/timing.json) も保存しました。解像度は 1080 × 1920、Chromium のソフトウェア描画（llvmpipe）で、各版・各条件とも最初の 4 コマを除いて 60 コマを測定しました。同じコマを両方で描き、先に描く版を 1 コマずつ入れ替えました。姿勢の更新から WebGL 描画と JPEG 変換（品質 0.975）までを含みます。読み込み、ファイルへの保存、動画の圧縮時間は含みません。

本編は DM-003 の `help`（30 fps の 519〜578 コマ、約 17.30〜19.27 秒）です。顔だけの 2 条件は背景なしで `Vowels` を再生しました。別の端末や別のカットでは所要時間が変わります。

## 作り直すとき

`shorts/drive_manner/cpp_avatar/` で実行します。C++17、libpng、make、Node.js、npm、Playwright と Chromium が必要です。日本語の比較画像には Noto Sans CJK JP を使っています。動作を確認した環境は Node.js 22、Playwright 1.63.0、Three.js r180、three-vrm 3.4.2 です。

```sh
make -f v4/Makefile model
make -f v4/Makefile preview
make -f v4/Makefile compare
make -f v4/Makefile check
make -f v4/Makefile films
make -f v4/Makefile time
```

`make -f v4/Makefile all` で上記とプレビューの自動確認をまとめて実行できます。`schema` は別の任意検査で、v3 のスキーマキャッシュと Python の jsonschema、referencing を使います。

モデルの作成は v3 のヘッダーと動作データを読み込みます。Node.js のライブラリーは [deps.cjs](deps.cjs) の版がそろっている場合に v3 のキャッシュも利用し、足りなければ `v4/.cache/` に入れます。中間ファイルは `v4/.tmp/` に置きます。比較と検査は v3 の出力、原画、DM-003 の町と車などを使います。本編の描画と速度測定には各作品の出力済みの素材や字幕も必要です。

## 他の人物に使うとき

顔の法線の作り方、輪郭の強弱、目と口の線、光を変えた比較は金森・店員・警察官にも使えます。顔の幅やまぶたの角度、表情ごとの口の位置は人物ごとの原画に合わせます。眼鏡や帽子がある場合は、斜めと横からも目の隠れ方を確かめます。今回は他の 3 人のモデルは変更していません。
