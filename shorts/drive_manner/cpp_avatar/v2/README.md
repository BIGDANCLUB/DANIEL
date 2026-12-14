# 水無瀬 3Dアバター v2

[原画・v1・v2の比較](../out/compare_v1_v2.jpg)　[斜めからの比較](../out/v2/oblique_compare.jpg)　[顔のアップ](../out/v2/portrait.png)

| ファイル | 内容 |
| --- | --- |
| [minase_v2.glb](../out/minase_v2.glb) | 原画に合わせて腕を下ろした姿。顔の形を変えるデータと骨を含みます。 |
| [minase_v2.vrm](../out/minase_v2.vrm) | VRM 1.0。腕を水平に広げたTポーズ。表情、視線、髪・ピアス・スカートの揺れを設定しました。 |
| [正面](../out/v2/front.png)・[斜め](../out/v2/three_quarter.png)・[横](../out/v2/side.png)・[後ろ](../out/v2/back.png) | 書き出したGLBを読み直して撮った全身です。 |
| [表情の見本](../out/v2/vrm_expressions.jpg)・[手を振る姿](../out/v2/vrm_pose.png)・[一歩踏み出す姿](../out/v2/vrm_step.png) | VRMを読み直し、表情とポーズをつけて撮りました。動きの再生データは含みません。 |

## 顔と髪の作り方

三面図の正面から横幅、横顔から奥行き、背面から髪の幅と長さを読み取り、C++で曲面をつなぎました。髪の分け目から先端まで、毛束ごとに太さ、反り、重なりを変えています。光沢と髪の細い線を毛束に沿わせ、前髪から額に落ちる影も形に合わせて計算しました。

顔は目の周り、鼻先、口元、あごの丸みを作り直しました。白目と瞳を分け、まばたきのときは、まぶたとまつ毛が一緒に動くようにしました。眉と口にも表情ごとの形を入れました。目と鼻の色には追加資料の `face.png` も使いました。服は三面図の赤いニット、黒いベルト、紺のスカート、茶色のブーツです。

表情は喜び、怒り、悲しみ、驚き、リラックスの5種です。これに両目と左右別のまばたき、上下左右の視線、あいうえおの口を加え、VRMでは計17種類を操作できます。GLBの両目のまばたきは `blinkLeft` と `blinkRight` を同時に動かします。

## 大きさと設定

- ブーツを含めた身長は約168 cmと仮定しました。上が+Y、正面が+Zです。アニメ調の色と影には `KHR_materials_unlit`、頂点色、6枚のテクスチャを使いました。画像はファイルに内蔵しています。
- 161,591頂点、283,410三角形です。形と模様が171,242三角形、輪郭線が112,168三角形です。GLBは26メッシュ、VRMは手と腕を合わせて24メッシュです。どちらも骨は73本あります。
- VRMの人型の骨は52本です。残りの21本は髪に3本、ピアスに2本、スカートに16本を使います。揺れの終端を示す11点はこの本数に含めていません。
- 作者名と利用条件は指定がなかったので、VRMの作者欄は「未設定」、利用は作者本人、個人の非営利利用、再配布不可の仮設定です。公開や配布に使う際は、権利者の意向に合わせて `vrm.h` の `meta` を更新し、再出力してください。

## 確認したこと

同じカメラでv1とv2を撮り、原画の該当部分と並べました。比較画像の上段は顔と髪、下段は全身です。原画の顔は拡大しているため、細い線はややぼやけて見えます。

- [GLBの形式検査](../out/v2/validator_glb.json) と [VRMの基礎部分の検査](../out/v2/validator_vrm.json) には glTF Validator を使いました。VRM固有の項目には [別の検査](../out/v2/schema_vrm.json) を行いました。[VRM 1.0](https://github.com/vrm-c/vrm-specification/tree/master/specification/VRMC_vrm-1.0) と [SpringBone](https://github.com/vrm-c/vrm-specification/tree/master/specification/VRMC_springBone-1.0) の公開スキーマで確認し、表情や揺れが参照する骨とメッシュも調べました。
- [GLB読み込み結果](../out/v2/test_glb.json) と [VRM動作テスト](../out/v2/test_vrm.json) には Three.js と three-vrm を使いました。VRMでは各表情の反応を確かめ、首、胸、脚、まばたき、口を動かして240フレーム分の関節の回転と、一定間隔で選んだ頂点の位置を調べました。
- 原画と比べると、横から見た瞳の幅、髪の先の分かれ方、裾のひだには差があります。揺れは骨と簡単な当たり判定で表現しています。深く座る、走るなどの大きな動きでは、髪や服が体に重なることがあります。他のアプリでの表示や動作は未確認です。

## 再生成

`cpp_avatar` フォルダから実行します。v2用の生成プログラムと出力先はv1と分けています。比較画像を作るときは、既存の `out/minase_v1.glb` を読み込みます。

| コマンド | 作るもの |
| --- | --- |
| `make -f v2/Makefile model` | v2のGLB |
| `make -f v2/Makefile preview` | GLBと確認画像、比較画像 |
| `make -f v2/Makefile vrm` | 上記すべてとVRM、VRMのテスト結果、ポーズ画像 |

生成にはg++のC++17対応版、make、libpng、`../art/minase3d/face.png` を使います。画像の確認と検査には `ref_turnaround.webp`、Node.js、Playwright、Chromium、Python 3、Pillow、jsonschema、referencing、Noto Sans CJK、Noto Serif CJK が必要です。初回はnpmのライブラリと検査用の公開スキーマをこのフォルダ内の `.cache/` に保存します。

## 主なソース

| ファイル | 役割 |
| --- | --- |
| `face.h`、`features.h`、`lips.h`、`morph.h`、`portrait.h` | 顔、表情、耳とピアス |
| `hair.h`、`comb.h`、`shadow.h` | 毛束の形、光沢、髪の線、前髪の影 |
| `anatomy.h`、`wardrobe.h`、`boots.h` | 体、指、衣装、靴 |
| `mesh.h`、`rig.h`、`glb.h`、`vrm.h` | 曲面、骨、GLB、TポーズとVRMの設定 |
| `render.cjs`、`compare.py`、`validate_vrm.py` | 読み込みと動作確認、画像の比較、VRMの検査 |
