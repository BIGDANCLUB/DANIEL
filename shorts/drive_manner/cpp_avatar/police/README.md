# DM-002　高速道路の警察官

[全身・表情・動きの一覧](out/overview.jpg)　／　[演技の動画 15.3秒・無音](out/acting.mp4)　／　[草地での会話](../../highway3d/out/views/verge_talk.jpg)　／　[素材と利用条件](LICENSES.md)

40代後半の落ち着いた男性を想定しました。短い髪のこめかみに白髪を混ぜ、目の下と頬に薄い線を入れています。制帽と反射ベストの印は架空のひし形です。実在の記章、県名、組織名は入れていません。

## ファイルを選ぶ

| ファイル | 使い方 |
| --- | --- |
| [police_v1.vrm](out/police_v1.vrm) | VRM 1.0。初期姿勢は T ポーズ。普段はこちらと [player.mjs](player.mjs) で再生 |
| [police_v1.glb](out/police_v1.glb) | glTF 2.0。通常のアニメーション8本を収録。GLTFLoader で読み、`AnimationMixer` でも再生できる |
| [shots.mjs](shots.mjs) | VRM の読み込み、姿勢の呼び出し、確認用カメラ |
| [player.mjs](player.mjs) | `extras.policePerformance` の再生、表情の上書き、タブレットの生成 |
| [src/](src/) | C++17 の造形と書き出し。演技は [acting.h](src/acting.h)、表情と骨の記録は [tracks.inc](src/tracks.inc) |
| [外形と動きの検査](out/checks.json)・[ファイルの検査](out/validation.json) | 骨の親子関係、靴底、手の位置、三角形の内訳、glTF Validator の結果 |

どちらも **362,722 三角形** です。うち 119,108 は輪郭線用です。21部品、204,069頂点で、靴底から帽子の上まで約175.5 cm です。タブレットを出した時は別に606三角形を加えます。単位は m、上は +Y、顔の正面は +Z です。

水無瀬、金森、店員の VRM と **Humanoid の骨52本の名前と親子関係** が一致します。店員のエプロンのひも用の補助骨は外してあります。陰影は色と輪郭の形で付け、材質は `KHR_materials_unlit` を使用しています。高速道路の照明と組み合わせる時は人物の材質を `toneMapped = false` にすると色が安定します。

## three.js で演技を出す

`shorts/drive_manner/` を起点にしたブラウザ用の例です。`scene` は呼び出し側の `THREE.Scene` です。ライブラリの設定は [高速道路の案内](../../highway3d/README.md) と共通です。

```js
import * as THREE from 'three'
import { officer } from './cpp_avatar/police/shots.mjs'

const photo = await new THREE.TextureLoader().loadAsync('./highway3d/out/views/record.jpg')
photo.colorSpace = THREE.SRGBColorSpace
const actor = await officer(photo)
scene.add(actor.root)
actor.root.position.set(8.06, 0.007, 7.77)
actor.root.rotation.y = -2.53
actor.player.seek('Tablet', 1.4)
```

写真を使わない場面は `await officer()` で読み込めます。既に `VRMLoaderPlugin` で取得した glTF には `policePlayer(gltf, photo)` を使います。`seek(名前, 秒, 表情)` は絶対時刻です。毎コマ呼ぶと30 fpsのサンプル間を補間し、範囲を超えた時は両端で止まります。`release()` で表情と姿勢を戻します。

| 呼び出す名前 | 長さ | 見どころ |
| --- | ---: | --- |
| `Stand` | 1.5秒 | [まじめ](out/serious.jpg) |
| `Smile` | 1.5秒 | [少し笑う](out/smile.jpg) |
| `Stern` | 1.5秒 | [きびしい](out/stern.jpg) |
| `Walk` | 2.8秒 | [4歩で約1.04 m前進](out/step.jpg)。腰が +Z に動くため、連続再生時は前進分を親に引き継ぐ |
| `Window` | 2.9秒 | [窓の高さまでかがんで話す](out/lean.jpg)。1.04秒の[車内からの見え方](../../highway3d/out/views/window_lean.jpg) |
| `Tablet` | 2.6秒 | [両手で画面を見せる](out/tablet.jpg)。[手元の寄り](out/hands.jpg)と[車内からの見え方](../../highway3d/out/views/window_tablet.jpg) |
| `Signal` | 2.3秒 | [手のひらで合図](out/signal.jpg) |
| `Talk` | 2.4秒 | [立って話す](out/talk.jpg)。台本 v2 の草地での会話用 |

`Window` と `Tablet` は単体でも使えるように残しました。台本 v2 向けの全体配置では `Talk` を使います。口の動きは仮の母音です。例えば `actor.player.seek('Talk', t, { aa: 0.36, ih: 0, ou: 0, ee: 0, oh: 0, firm: 0.7 })` で音声に合わせて調整できます。

タブレットは `TabletMount` という補助ノードに取り付けます。VRM 用プレイヤーは `Tablet` の時だけ自動で表示します。GLB で使う時は `gltf.scene.getObjectByName('TabletMount').add(tabletProp(photo))` で追加し、表示を切り替えてください。一般の VRM ビューアでは独自の演技一覧が出ない場合があります。

## 作り直す時

このフォルダから実行します。C++17、libpng、Python 3、NumPy、jsonschema、referencing、Node.js、Playwright と Chromium を使用します。動画には FFmpeg も使います。

- `make model` で GLB を生成し、確認用の顔を描画して VRM に入れます。
- `make preview` で正面・上・横・後ろ・顔と演技の画像15枚を `out/` に作ります。ドラレコ画像を先に作るとタブレットにも表示されます。
- `make verify` で VRM 1.0 スキーマ、52本の骨、表情と両形式のファイルを調べます。8本の演技を始点と終点も含め533コマ調べ、接地側の靴底の高さのずれは最大0.212 mm でした。タブレットは両手の頂点と外接箱の距離を79コマで確認しています。
- `make motion` で確認動画を作ります。`make -C ../../highway3d album` で全体の画像一覧を更新します。

店員の [src/](../staff/src/) から骨格、スキニング、ポーズ、手などを共用しています。JS ライブラリは `../staff/.cache/node_modules`、スキーマは `../staff/.cache/schemas` を参照します。キャッシュがない環境では `make -C ../staff deps` と `make -C ../staff out/height.json` で準備できます。比較対象はプロジェクト内の水無瀬 V3、金森 V1、店員 V1 です。使用するファイルと VRM の利用設定は [LICENSES.md](LICENSES.md) に記載しました。
