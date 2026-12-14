# 使用素材とライセンス

## Poly Haven

外部から取り込んだ美術素材は以下のテクスチャと HDRI です。すべて [Poly Haven の素材ライセンス](https://polyhaven.com/license) による **CC0 1.0** です。[CC0 1.0 の説明](https://creativecommons.org/publicdomain/zero/1.0/)も参照してください。

各素材名から配布ページへ、解像度のリンクからファイル一覧へ進めます。`sources.py` が `api.polyhaven.com/files/{id}` の示す `dl.polyhaven.org` からファイルを取得し、MD5 を照合します。ウェブサイトのサムネイル、作例、ロゴは使っていません。

| 素材 | 制作者 | 取得したデータ | 用途 |
| --- | --- | --- | --- |
| [Clean Asphalt](https://polyhaven.com/a/clean_asphalt) | Dimitrios Savva | [2k diff / nor_gl / arm](https://api.polyhaven.com/files/clean_asphalt) | 駐車場の粒と法線、車道 |
| [Asphalt 04](https://polyhaven.com/a/asphalt_04) | Jenelle van Heerden, Sergej Majboroda | [1k diff](https://api.polyhaven.com/files/asphalt_04) | 広い範囲の退色 |
| [Asphalt 02](https://polyhaven.com/a/asphalt_02) | Rob Tuytel | [1k diff](https://api.polyhaven.com/files/asphalt_02) | 骨材とひび周りの粒 |
| [Brick Wall 09](https://polyhaven.com/a/brick_wall_09) | Rob Tuytel, Matterfield | [2k diff / nor_gl / arm](https://api.polyhaven.com/files/brick_wall_09) | 喫茶店の外壁 |
| [Lacquered Cherry Wood](https://polyhaven.com/a/lacquered_cherry_wood) | Jenelle van Heerden, Rico Cilliers | [2k diff / nor_gl / arm](https://api.polyhaven.com/files/lacquered_cherry_wood) | 建具、カウンターの化粧板 |
| [Oak Wood Planks](https://polyhaven.com/a/oak_wood_planks) | Dimitrios Savva | [1k diff / nor_gl / arm](https://api.polyhaven.com/files/oak_wood_planks) | テーブルと木枠 |
| [Wooden Floor 02](https://polyhaven.com/a/wooden_floor_02) | Charlotte Baglioni, Rico Cilliers | [1k diff / nor_gl / arm](https://api.polyhaven.com/files/wooden_floor_02) | フローリング |
| [Concrete Floor 01](https://polyhaven.com/a/concrete_floor_01) | Rob Tuytel | [1k diff / nor_gl / arm](https://api.polyhaven.com/files/concrete_floor_01) | 縁石、車止め、電柱 |
| [White Plaster 02](https://polyhaven.com/a/white_plaster_02) | Rob Tuytel | [1k diff / nor_gl / arm](https://api.polyhaven.com/files/white_plaster_02) | 漆喰、布などの微細な凹凸 |
| [Grey Roof Tiles](https://polyhaven.com/a/grey_roof_tiles) | Rob Tuytel | [1k diff / nor_gl](https://api.polyhaven.com/files/grey_roof_tiles) | 寄棟の屋根 |
| [Terracotta Floor Tiles](https://polyhaven.com/a/terracotta_floor_tiles) | Dimitrios Savva | [1k diff / nor_gl / arm](https://api.polyhaven.com/files/terracotta_floor_tiles) | 玄関のタイル |
| [Japanese Zelkova Bark](https://polyhaven.com/a/japanese_zelkova_bark) | Charlotte Baglioni | [1k diff / nor_gl](https://api.polyhaven.com/files/japanese_zelkova_bark) | 街路樹の幹 |
| [Concrete Block Wall](https://polyhaven.com/a/concrete_block_wall) | Charlotte Baglioni | [1k diff / nor_gl](https://api.polyhaven.com/files/concrete_block_wall) | 境界の塀 |
| [Gravel Floor 03](https://polyhaven.com/a/gravel_floor_03) | Charlotte Baglioni | [1k diff](https://api.polyhaven.com/files/gravel_floor_03) | 花壇の土と遠景の地面 |
| [Kloofendal 48d Partly Cloudy](https://polyhaven.com/a/kloofendal_48d_partly_cloudy) | Greg Zaal | [2k HDR](https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/kloofendal_48d_partly_cloudy_2k.hdr) | 昼の照明と空の上半分 |

`diff` はベース色、`nor_gl` は OpenGL 向きの法線、`arm` は遮蔽、粗さ、金属度の統合画像です。色調と解像度を調整し、GLB に埋め込みました。駐車場は複数の表面の粒と手続き的に作った線や汚れを組み合わせています。HDRI は `out/day.hdr` に保存し、GLB の空にはその空部分から作った画像を使っています。

## この舞台で作ったもの

建物、備品、食器、デザート、植物、道路、背景はスクリプトで造形しました。既存の店のロゴや既製 3D モデルは使っていません。店舗名、マーク、窓の装飾、黒板のイラスト、壁の版画風の絵、飲み物のラベルはこの舞台用に作成しています。

日本語はコンテナにインストール済みの Noto Serif CJK JP と Noto Sans CJK JP を使用しています。フォントは SIL Open Font License 1.1 で提供されており、成果物には描画した文字画像だけを収録しています。

## 確認用の人物

`out/views/cast.png` はプロジェクト内の `../cpp_avatar/out/minase_v3.vrm` と `../cpp_avatar/kanamori/out/kanamori_v1.vrm` を参照して描画しています。水無瀬の付属プレイヤーと金森の付属ポーズを使用しました。人物ファイルは GLB に含めていません。上記の CC0 の記載は Poly Haven の素材に限ります。

## ハアカリパークと若葉マーク

ハアカリパークの名前、葉と種のマーク、看板、ボタン、精算画面、タイマーはこの舞台用に作りました。ロック板は [flap.py](flap.py) で造形し、塗装のかすれ、傷、金属の反射を手続き的に作っています。駐車料金やロックの時刻は台本上の設定です。

[若葉マーク付きの軽](out/kei_yellow_beginner.glb) はプロジェクトの [kei_yellow.glb](../cars3d/out/kei_yellow.glb) を元にした別ファイルです。[道路交通法施行規則](https://laws.e-gov.go.jp/law/335M50000002060) の [別記様式第五の二の図](https://legaldoc.jp/res/elaws/335M50000002060_20260401_506M60000002060/pict/2FH00000003233.pdf) を参考に、文字のない左右2色の形と縁を [beginner.py](beginner.py) で作図し、車体表面に沿わせました。資料の画像は同梱していません。

確認画像と動画には [黒いミニバン](../cars3d/out/van.glb) も使いました。車の元データについては [車の素材一覧](../cars3d/LICENSES.md) を参照してください。
