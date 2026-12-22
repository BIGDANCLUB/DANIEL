# 水無瀬 v6　体・服・靴

[仮頭付き VRM](out/minase_v6_body.vrm) は、首から下の差を見やすくするため、v5 r3 の頭と髪で表示します。顔 A をつないだモデルは [merge](../merge/README.md) にあります。

[全身8方向](out/compare_body.jpg)　[肩・わき・ひじ](out/compare_shoulder.jpg)　[手の5姿勢](out/compare_hands.jpg)　[スマホとハンドルの握り](out/compare_grip.jpg)　[腰・脚・ブーツ](out/compare_lower.jpg)　[座位](out/compare_seated.jpg)　[11動作と初期姿勢](out/compare_moves.jpg)　[車内16場面](out/compare_films.jpg)

## データと権利

MakeHuman の CC0 データを [base_cc0](../base_cc0/) から読み取ります。使用したファイルと混合率を以下に示します。[MakeHuman の同梱ライセンス C・D](../base_cc0/LICENSE_makehuman.md) と [CC0 本文](../base_cc0/LICENSE.ASSETS.md) を参照してください。読み込みと形状処理は [source.h](source.h) から始まる独自の C++ 実装です。MakeHuman のプログラムは使用していません。完成モデルには水無瀬の既存の顔・素材・動きが含まれ、VRM の利用条件は既存のメタ情報を引き継ぎます。

| ファイル | 用途・係数 |
| --- | --- |
| base.obj | hm08 の body グループ |
| default.mhskel | 関節を表す頂点集合 |
| default_weights.mhw | 頂点ごとの骨の重み |
| targets/asian-female-young.target | 1.00 |
| targets/universal-female-young-averagemuscle-minweight.target | 0.20 |
| targets/female-young-averagemuscle-averageweight-idealproportions.target | 0.32 |
| targets/female-young-averagemuscle-averageweight-maxcup-maxfirmness.target | 0.46 |

## 形と動き

- [fit.h](fit.h) と [surface.h](surface.h) で、関節間の長さ・向きと重みを水無瀬の骨格へ移します。52本の人体骨と初期姿勢を保ち、身長を靴底から頭頂まで 1.680 m に合わせます。自然に腕を下ろした状態は立ちポーズです。初期姿勢は T です。
- [tailoring.h](tailoring.h) と [shoulder.h](shoulder.h) で肌と服を切り分け、わきの縁と肩の境界を合わせます。首は [INTERFACE.md](INTERFACE.md) の64点を共有します。肌の基準色は sRGB #F4D9CB です。顔・首・腕・脚に同じ Minase | complexion を使います。
- [hands.h](hands.h) で肌の図柄を生成します。爪や関節のしわは肌に直接描き、指の丸みと節は立体で表現します。[correctives.h](correctives.h)・[handset.h](handset.h)・[elbow.h](elbow.h) と [normals.h](normals.h) で、ひじや握りの変形と法線を補正します。スマホの補正は DM-006 の左手と端末寸法に合わせています。
- [skirt.h](skirt.h) と [footwear.h](footwear.h) で、スカートとブーツを生成します。座位は seatDrape と、運転時の wheelGrip または食事時の spoonHold を組み合わせます。膝に手を置いた列は比較用の追加ポーズで、収録動作は11本のままです。布はポーズに合わせた変形で、任意の椅子や動きに対する衝突シミュレーションは行いません。

### 仕上げで調整したところ

- 立ち姿では [pack.cjs](pack.cjs) が上腕、ひじ、手首、指の角度を設定します。振り向き終わりは生地の揺れに合わせて指先との距離を保ちます。腕を上げるときは上腕の回転を肩先と袖ぐりへ徐々に伝えます。
- スカートは13本のひだの山と谷を別々の幅で作り、裾を内に折り返します。座位では腰と膝の間に布をたるませ、椅子の先から後ろの裾を落とします。腰の横と膝裏で生地が集まる部分だけを平滑化します。
- 足の甲からつま先へ丸みをつけ、接地する範囲をかかとと前足部に分けています。輪郭用の面は、肌では腕から手の甲にかけて少しずつ細くし、脚ではブーツの履き口まで続けています。
- 顔 A と合わせた姿は [R1 と R2 の比較](../merge/out/compare_r1_r2.jpg) で確認できます。腕・首の肌と服の境は [肩の比較](../merge/out/compare_shoulder.jpg) で髪を隠して示しました。

## 再生成

このディレクトリで順に実行します。既設の C++17、libpng、Node.js、v3/.cache 内の Three.js・three-vrm・Playwright・glTF Validator、本編のタイムラインと見本画像を使用します。中間データは .tmp にまとめています。体と合体の描画は同じ作業領域を使うため、同じ種類の検査は順に実行してください。

```sh
make model
make compare
make check
make self
make films
make time
```

- check は [Validator](out/validator_vrm.json)、[読み込みと動作](out/check.json)、[メッシュ間](out/motion.json)、[ハンドルと端末](out/fit.json) を記録します。self は [上半身の肌](out/self8.json) と [スカート](out/self16.json) の非隣接面を検査します。比較用の手と膝の距離は [lap.json](out/lap.json) にあります。
- films は [stage.py](stage.py) が本編の既存の編集情報を一時領域で展開し、ローカルのブラウザー上でモデルだけを差し替えます。[films.json](out/films.json) に各場面の肩・腰のベルトと端末の検査結果を記録します。time は [timing.json](out/timing.json) に DM-003 の同一コマでの v4 との描画時間比較を保存します。
- 検査の組み合わせと範囲は [合体版の説明](../merge/README.md) に、各回の試作と棄却した案は [検討メモ](REVIEW.md) にまとめています。
