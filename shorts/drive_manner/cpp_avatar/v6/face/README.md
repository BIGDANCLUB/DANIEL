# 水無瀬 v6　顔の試着版

このフォルダにある `out/minase_v6_face.vrm` は、首から上の造形を v5 の体で確かめるためのモデルです。体の本番用とのつなぎ方は [READY.md](READY.md)、画像を見て直した箇所は [REVIEW.md](REVIEW.md) に記録します。

## 出力を見る

| 画像 | 内容 |
| --- | --- |
| [正面の比率](out/compare_ratio.jpg) | 頭頂からあごまでをそろえた v5・v6・動画と計測値 |
| [目の形](out/compare_eye_shape.jpg) | 0・30・45・55・60・75・90°。まぶたと遠い側の目 |
| [顔の向き](out/compare_face.jpg) | 0〜90°の15°刻みと180°。見本・v5・v6 |
| [部位](out/compare_parts.jpg) | まぶた、虹彩、鼻、口、耳とイヤリング |
| [動画の見本](out/compare_video.jpg) | m6_17、m3_20、m4_01、m1_13 と同じ向きに近づけた比較 |
| [表情](out/compare_expressions.jpg) | 30キーを名前ごとに単独で再生 |
| [本編の画面](out/compare_films.jpg) | DM-003・DM-006 の同じ16コマを新旧で比較 |

計測には正面の平行投影を使います。頭高は髪の上端からあご下まで、頭幅は左右の虹彩中央を通る高さで連続する髪を含む輪郭、顔幅はその高さで見える肌の両端の間です。目の開きは虹彩中央に見える長さをまつげの内側で測ります。動画は髪が重なるため見本の NOTES.md にある概数を使います。静止画への描き足しはありません。

## 作業場所で再生成する

`cpp_avatar/v6/face/` で実行します。既存の C++17・libpng、Node.js、Playwright、v3 のライブラリとスキーマ、v5 の描画環境を使用します。読み込み先を差し替えるのは検査用のローカルサーバー内に限ります。

- `make model` で VRM を生成します。
- `make quick` で角度と表情の確認用 PNG を .tmp 内に作ります。
- `make check` で validator、VRM のスキーマ、骨、表情名、全11動作、首の境界を検査します。
- `make compare` で比率・目・部位・向き・動画・表情の比較を作ります。
- `make films` で本編の読み込みと再生を確かめます。字幕と口パク用の一時データも .tmp 内に作ります。

検査値は [checks.json](out/checks.json)、[validator.json](out/validator.json)、[measurements.json](out/measurements.json) にあります。警告の MULTIPLE_EXTENSIONS は MToon と glTF 用の KHR_materials_unlit を併記する4素材です。接続仕様と本編の描画を保つため両方を残しています。
