# 水無瀬 v6　顔 A と体の合体版

[VRM 1.0](out/minase_v6.vrm)　[アニメーション付き GLB](out/minase_v6.glb)　[見本・v5・v6](out/compare_overview.jpg)　[全身の回転](out/spin_body.mp4)　[顔の回転](out/spin_face.mp4)

[体の確認メモ](../body/REQUESTS.md) の指定に従い、[顔 A の引き渡し版](../face_a/READY.md) と [体・衣服・ブーツ](../body/README.md) を合体しています。今回の顔は 13:34 UTC の第3版です。入力ファイルのハッシュ値は [assembly.json](out/assembly.json) に記録します。人体の土台と重みは MakeHuman の CC0 データです。ファイル名と係数は [体の説明](../body/README.md) を参照してください。モデルの利用条件は v5 r3 のメタ情報を引き継ぎます。

| 見たい箇所 | 比較画像 |
| --- | --- |
| 正面・横・後ろ | [腕を下ろした全身8方向](out/compare_body.jpg)　[顔8方向](out/compare_face.jpg) |
| 上半身 | [髪を隠して見た首・肩・ひじ](out/compare_shoulder.jpg)　[振り向いたときの髪・耳・肩](out/compare_turns.jpg) |
| 指の形 | [手の5姿勢](out/compare_hands.jpg)　[ハンドルとスマホの両側](out/compare_grip.jpg) |
| 服・脚 | [腰・ふくらはぎ・ブーツ](out/compare_lower.jpg)　[膝に手を置いた姿・Drive・Itadakimasu](out/compare_seated.jpg) |
| 動作と照明 | [11動作と初期姿勢](out/compare_moves.jpg)　[表情と補正](out/compare_expressions.jpg)　[車内・昼・夜](out/compare_light.jpg) |
| 細部の確認 | [肩先・座ったときのひだ・振り向いた襟足](out/compare_detail.jpg) |
| 本編 | [DM-003・DM-006 計16場面](out/compare_films.jpg) |

## 2026年12月22日 13:46 UTC の確認結果

| 対象 | 結果 |
| --- | --- |
| VRM | 23,558,556 バイト、v4 の1.472倍。Validator エラー0、警告5 |
| GLB | 23,738,492 バイト、v4 の1.483倍。Validator エラー0、警告0 |
| 1コマの描画時間 | 中央値で v4 が205.1 ms、合体版が254.3 ms。比率1.240倍 |
| 肌と服・髪など | 740姿勢と中間723姿勢で検査した面の組み合わせに交差なし |
| シートベルト | 本編16場面と振り向き96姿勢で交差なし。WebGL でも本編16場面を再検査 |
| スマホ | 本編で端末を持つ3場面で手と端末本体の交差なし |
| 首 | 64点の位置と法線の差0。首の各点に neck の重み1 |
| 回転動画 | 全身・顔ともに6秒、毎秒24コマ。各144コマを復号し、重複なし |

毎回の数値は [検査結果](out/verification.json) を参照してください。ベルトの詳細を見直す場合は `make films` の後に `node belt.cjs 630 1648` を実行します。コマ番号を省略すると本編16場面を再検査し、合体用ディレクトリ内の `.tmp/belt.json` に保存します。

## 合体方法と使い分け

[assemble.cjs](assemble.cjs) は顔側の骨・表情・メタ情報を残し、試着用の体を入れ替えます。首は [接続仕様](../body/INTERFACE.md) に従ってハイネックの中で接続します。肌の画像を一枚にまとめて顔側の UV を換算し、手足・まぶたまで同じ Minase | complexion で描きます。[clearance.cjs](clearance.cjs) は耳の後ろ、首、肩先付近の髪に、頭と首の動きを分けて伝えます。形の調整は合体版にだけ反映します。靴底で身長を 1.680 m に合わせます。

- VRM は three-vrm と既存の v3/player.mjs で使います。動きは extras.minasePerformance に入り、表情30項目に座位・握りなどの補正3項目を含みます。DM-006 の手を伸ばす処理やスマホは本編側の演出です。
- GLB は [animation.cjs](animation.cjs) で11動作を glTF の平行移動・回転・モーフのチャンネルに変換します。汎用ビューア向けに照明に依存しない材質を使います。VRM の揺れ物、MToon の陰影、表情の呼び出し機能は付きません。サムネイルの参照を除く利用条件を extras.minaseMeta に残しています。
- 比較用の椅子・小物・手を膝に置いた姿は撮影用です。回転動画はモデルを WebGL で連続描画し、FFmpeg へ直接渡します。

## 再生成

このフォルダから実行します。必要な C++ とブラウザー環境は [体の説明](../body/README.md) と共通です。入力を別の対応版に切り替える場合は Makefile の FACE 変数に VRM のパスを指定します。

```sh
make model
make check
make -C ../body self
make compare
make films
make video
make time
make verify
```

最後の `make verify` は、体のフォルダでも README にある生成と検査を済ませてから実行します。画像の更新時刻、動画のフレーム数、入力した顔と出力モデルのハッシュ値を含む [検査の集計](out/verification.json) を保存します。

## 検査の範囲

- [首](out/neck.json) は前後64点の位置、法線、骨の重み、共有肌と影設定を照合します。[VRM](out/validator_vrm.json) と [GLB](out/validator_glb.json) の Validator 結果に加え、人体52本と揺れ21本の関節名・親子・初期姿勢、動作名・長さ、VRM の表情名・メタ情報を v5 r3 と照合します。VRM には MToon と KHR_materials_unlit の併記による警告が5件あります。
- [three-vrm](out/check.json) と [GLTFLoader](out/check_glb.json) で全11動作を再生します。[姿勢検査](out/motion.json) は734コマと初期姿勢、前方、挙腕2通り、スマホ、膝に手を置く姿の計740姿勢です。首と襟、耳飾りと髪、髪と上半身・服、手や腕と衣服・脚・靴、スカートと脚・靴、脚と靴などを三角形単位で調べます。縫い合わせの接触や輪郭用の面は除きます。さらに [中間の723姿勢](out/midpoints.json) では、各動作の隣り合うコマの中間で位置とモーフを線形補間し、回転を球面線形補間して同じ部位を検査します。
- [本編での上書き後](out/film_motion.json) は16コマの関節と補正を記録して再構成します。[手や腕の自己交差](out/film_skin.json)、[振り向き4経路・96姿勢](out/turns.json) も調べます。これは選んだ姿勢での検査です。任意の補間や物理演算後の全時刻の保証はありません。
- [車内](out/films.json) では実際の肩・腰のベルトと縫い目をモデルに対して検査します。[ベルトと髪の追加検査](out/belt_arcs.json) は、これら6枚の面を本編16姿勢と振り向き96姿勢の計112姿勢で照合します。[手](out/fit.json) は端末の本体を覆う箱と、ハンドルの円環に対して調べます。端末のレンズ部分は箱の外です。ハンドルは頂点・辺の中点・面の重心をサンプリングします。
- [描画時間](out/timing.json) は DM-003 の 551〜559 コマを横1080 px で描画し、各2コマの予熱後、v4 と交互に計測した中央値です。表示環境や CPU の負荷で変動します。

## 形と再生の確認

[正面から測った比率](out/proportions.json) では、腕を下ろしたときの肩幅は v5 の 315.56 mm から 298.43 mm になり、顔幅 168.15 mm の約1.77倍です。肩幅は身長の17.77%です。髪を含む頭の高さで約6.66頭身あり、[見本](../../../art/minase3d/spin_v6/NOTES.md) の約6.45頭身よりやや高めです。輪郭用の面を除く比率測定と、全頂点を含む身長の検証は別々に行っています。

[再生の照合](out/playback.json) では、three-vrm と GLTFLoader の両方で11動作734コマを再生して、73関節のワールド行列と29メッシュのモーフの重みを比べています。今回の最大差は関節位置 0.00022 mm 未満、モーフの重み 0.000001 未満です。three-vrm は最初の更新時に視線を正面へ初期化します。最初のコマから Drive の下向きの視線を使う場合は、読み込み後に一度 `vrm.lookAt?.update(0)` を呼んでから再生します。[比較用スタジオ](../body/studio.mjs) に反映しました。本編の再生処理は変えていません。

横から見ると、座ったときに太ももの下の布に硬さが残ります。肩を動かさずに上腕だけを上げると肩先に小さなくぼみができ、深く振り向いたときには襟足の曲がりが強く見えます。確認用に [座位](out/compare_seated.jpg)・[肩](out/compare_shoulder.jpg)・[後ろ髪](out/compare_turns.jpg) を大きく切り出しています。
