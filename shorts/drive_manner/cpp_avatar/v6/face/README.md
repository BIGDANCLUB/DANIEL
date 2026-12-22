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
| [表情の途中](out/compare_blends.jpg) | まばたき、笑い、悲鳴、5母音を 0・25・50・75・100 % で比較 |
| [表情の重ね方](out/compare_mixes.jpg) | 本編の係数を使った検査と、VRM の複合表情 |
| [目と口の横顔](out/compare_depth.jpg) | 目を閉じた顔、歯・舌の奥行きとあご |
| [光と高さ](out/compare_lights.jpg) | 昼・車内・夜の3光源、上・水平・下の3方向、各8角度 |
| [髪](out/compare_hair.jpg) | 分け目、立位の毛先、着座用のキーを適用した状態 |
| [本編の画面](out/compare_films.jpg) | DM-003・DM-006 の同じ16コマを新旧で比較 |

計測には正面の平行投影を使います。頭高は髪の上端からあご下まで、頭幅は左右の虹彩中央を通る高さで連続する髪を含む輪郭、顔幅はその高さで見える肌の両端の間です。目の開きは虹彩中央に見える長さをまつげの内側で測ります。動画は髪が重なるため見本の NOTES.md にある概数を使います。静止画への描き足しはありません。

## 作業場所で再生成する

`cpp_avatar/v6/face/` で実行します。既存の C++17・libpng、Node.js、Playwright、v3 のライブラリとスキーマ、v5 の描画環境を使用します。読み込み先を差し替えるのは検査用のローカルサーバー内に限ります。

- `make model` で VRM を生成します。
- `make quick` で角度と表情の確認用 PNG を .tmp 内に作ります。
- `make check` で validator、VRM のスキーマ、骨、表情名、全11動作、首の境界を検査します。
- `make compare` で比率・目・部位・向き・動画・表情の比較を作ります。
- `make matrix` で表情の途中・重ね合わせ、上下20°と3種類の光、毛先までの比較を作ります。
- `make films` で本編の読み込みと再生を確かめます。字幕と口パク用の一時データも .tmp 内に作ります。

検査値は [checks.json](out/checks.json)、[validator.json](out/validator.json)、[measurements.json](out/measurements.json) にあります。警告の MULTIPLE_EXTENSIONS は MToon と glTF 用の KHR_materials_unlit を併記する4素材です。接続仕様と本編の描画を保つため両方を残しています。
- `make bench` で DM-003 の同じ9コマを v4 と交互に測ります。1080 × 1920、字幕合成と JPEG を含み、各3コマの予熱を除いた中央値を [benchmark.json](out/benchmark.json) に保存します。
- 公開中の試着ファイルを保持して再検査する場合は `make -j2 draft-check draft-compare`、`make draft-films`、`make draft-bench` を使います。出力先は .tmp/draft/ です。重い処理は同時2件までとし、速度計測は個別に行います。

## 数字の読み方

第1版からの目の開きと、口の高さを通る頬幅の増減は [baseline.json](baseline.json) に記録した第1版を基準にした実寸比です。v5 からの変化は頭幅で正規化した比と実寸比を [measurements.json](out/measurements.json) に併記します。左右の細い浮き毛は幅に含めません。頭部の最大幅と目の高さの幅では結果に差が出ます。

元の本編の全3,326コマの姿勢を検査し、顔や手元が映る16コマを実際に描画します。見本のフレームと衣装や背景は異なります。仮の体は v5 のため、新しい体と合体した後の容量、速度、服と髪の接触については合体用モデルで改めて確認が必要です。

目幅は白目の面の内端から外端までの水平距離です。試作9からの変化の基準は、当時の目頭 11.12、目尻 37.16 の差 26.04 です。第2版は 24.20、同じ座標での虹彩の直径は 14.28、まつげの外端を含む目幅は約 25.94。目幅に対する虹彩はまつげ込みで約55 % です。動画の顔幅は髪に隠れた部分の推定を含むので、小数点以下の差は目安にしてください。
