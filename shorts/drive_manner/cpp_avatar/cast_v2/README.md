# わき役9人のVRM

[金森 v3 と全員](out/review/all.jpg) ・ [追加の照明処理なしの顔](out/review/solo.jpg) ・ [手と爪](out/review/hands.jpg) ・ [1人ずつ見直した内容](REVIEW.md)

## 本編で使う

今の演技処理を残し、読み込み先を下のVRMに替える。パスは `cpp_avatar/` から。元のVRM、本編、座席データ、場面ごとの色替えは変更していない。各VRMの利用条件と埋め込みサムネイルは元のまま。

比較画像は左が元、右が新しい版。上から斜めの顔、上半身、怒って話す顔。本編と同じ [daylight](../../highway3d/studio.mjs) を使い、新しい版に下の `applyCastLook` を適用した。顔のアップでは口の開き方が分かるように、上の髪や帽子を一部画面の外に出した。

| 元のVRM | 新しいVRM | 比較 | MB | 元の時間 | 新しい時間 | 比率 |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| `police/out/police_v2.vrm` | [police_v3.vrm](out/police_v3.vrm) | [police](out/review/police.jpg) | 16.11 | 165.10 ms | 191.25 ms | [1.158倍](out/review/police_time.json) |
| `mobs/out/mob1_v1.vrm` | [mob1_v2.vrm](out/mob1_v2.vrm) | [mob1](out/review/mob1.jpg) | 15.61 | 230.95 ms | 253.90 ms | [1.099倍](out/review/mob1_time.json) |
| `mobs/out/mob2_v1.vrm` | [mob2_v2.vrm](out/mob2_v2.vrm) | [mob2](out/review/mob2.jpg) | 15.42 | 307.40 ms | 352.20 ms | [1.146倍](out/review/mob2_time.json) |
| `staff/out/staff_v2.vrm` | [staff_v3.vrm](out/staff_v3.vrm) | [staff](out/review/staff.jpg) | 20.38 | 276.40 ms | 315.30 ms | [1.141倍](out/review/staff_time.json) |
| `shrine/out/priest_v1.vrm` | [priest_v2.vrm](out/priest_v2.vrm) | [priest](out/review/priest.jpg) | 20.48 | 305.75 ms | 354.05 ms | [1.158倍](out/review/priest_time.json) |
| `mobs/out/mob3_v1.vrm` | [mob3_v2.vrm](out/mob3_v2.vrm) | [mob3](out/review/mob3.jpg) | 14.83 | 190.20 ms | 208.60 ms | [1.097倍](out/review/mob3_time.json) |
| `husband/out/husband_v1.vrm` | [husband_v2.vrm](out/husband_v2.vrm) | [husband](out/review/husband.jpg) | 16.94 | 231.20 ms | 266.85 ms | [1.154倍](out/review/husband_time.json) |
| `kowamote/out/kowamote_v1.vrm` | [kowamote_v2.vrm](out/kowamote_v2.vrm) | [kowamote](out/review/kowamote.jpg) | 14.94 | 232.70 ms | 279.30 ms | [1.200倍](out/review/kowamote_time.json) |
| `tokuda/out/tokuda_v1.vrm` | [tokuda_v2.vrm](out/tokuda_v2.vrm) | [tokuda](out/review/tokuda.jpg) | 24.66 | 299.40 ms | 292.40 ms | [0.977倍](out/review/tokuda_time.json) |

髪の細い束、顔・耳・爪の色、ひとみ、服の縫い目やしわはVRMに含む。光に合わせて髪、金具、反射材の光を動かす場合は、初回描画前に人物のルートだけに次を1回呼ぶ。場面の色替えで材質を複製する場合は先に色替えを済ませる。

```js
import { applyCastLook } from './cast_v2/look.mjs'

const { light } = applyCastLook('police', gltf.scene, { sun })
```

名前は `police`、`mob1`、`mob2`、`staff`、`priest`、`mob3`、`husband`、`kowamote`、`tokuda`。sun は平行光源。省略した場合は `light.keyDir.value` で向きを設定できる。[look.mjs](look.mjs) は [金森 v3 の applyLook](../kanamori_v3/look.mjs) に各人の肌・影・ほおの色と位置を渡す。布や髪の反射は控えめにした。警察官の帽子とベストの図形は元の架空の意匠を引き継いだ。

## 検査

- [構造](out/review/checks.json) は9人とも差ゼロ。骨の名前・親子関係・初期位置、逆バインド行列、元の頂点の骨と重み、表情の割り当て、部品名・材質名・順番・対応、演技データを照合した。表情などで変形する部品は元の頂点位置、三角形、変形量の配列もバイト単位で一致。glTF Validator のエラーは0件。警察官の肌は元から MToon と KHR_materials_unlit を併記しており、警告が1件ある。
- [演技](out/review/motion.json) は各人の既存プレイヤーで計2,583コマを照合。運転、後部座席、正座、眼鏡を下げる動き、座ってスマホを打つ動きなどで、骨のワールド行列・表情の重みの最大差はともに0。母音5個を含む各人の表情も1個ずつ適用した。[sa3d](../../sa3d/look.mjs) の EVMAN、[lot3d](../../lot3d/look.mjs) の TEACHER、FRIEND_A、FRIEND_B は色替え後の対象部品・材質名・色が一致した。
- 表の時間は顔のアップ、1080 × 1920、1コマの中央値。数値のリンク先に全測定値を保存した。Chromium の llvmpipe を3スレッドで使い、5コマの準備後に各版30コマずつ、先に描く版を毎回入れ替えた。頭、視線、口の更新から描画、JPEG変換までを含む。ファイルの読み込みと保存、車や背景のモデル、字幕、動画圧縮は含まない。

## 作り直す

このフォルダで実行する。Python 3、NumPy 2.5.3、Pillow 13、Node.js 22、Playwright 1.63 と Chromium を使用。Three.js r180、three-vrm 3.4.2、glTF Validator 2.0.0-dev.3.10 は金森と共通の `../kanamori/.cache/v2/node_modules` か、このフォルダの `node_modules` から読む。

```sh
make model    # 元の9人から順番に生成
make test     # 構造と演技の検査
make time     # 描画時間を測り、1.3倍を超えたら失敗
make review   # 個別、手、単体の顔、金森との一覧
# 全部まとめて順に実行する場合は make all
```

1人だけなら `make prepare` の後、例えば `python3 -B build.py mob1`、`TMPDIR="$PWD/.tmp" node render.cjs review mob1`。生成中は1人分だけ一時ファイルを使い、25,000,000バイト以内で書き終えたらその人の出力先に移す。

- [model.py](model.py) で元の部品から格子状の面を読み、[groom.py](groom.py) でその上を走る細い毛を作る。新しい毛は同じ部品に収め、近い頂点の骨と重みを使う。
- [portrait.py](portrait.py) は顔、まぶた、口の共通の座標を使う。影が交わる所は一番濃い影だけを残す。爪は根元と先の色を分け、節は元の指の輪に沿わせた。
- [tailor.py](tailor.py) は布の各面に織りと縫い目を割り当てる。色替えや手と布の材質の兼用を保つため、縫い目を使わない面は地色を残す。元の格子の幅と並びに合わせているため、別のモデルに使う場合は対応する面を確認する。

## 残る点

白髪の男性は頭の上の短い毛が角ばって見える。パーカーは肩と袖の境に少し段差が残る。神主は腕の向きで袖の織りが伸びて見える。全話の動画でのちらつきや、別の端末での速度は未確認。
