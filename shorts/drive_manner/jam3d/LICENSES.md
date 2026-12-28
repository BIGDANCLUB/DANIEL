# DM-018 の町

`cross.glb` の元画像は [oneway3d の素材表](../oneway3d/LICENSES.md) にある Poly Haven の CC0 素材です。出典と作者名は同表を参照してください。

- 車道には Clean Asphalt、Asphalt 04、Asphalt 02 を使用しました。ひび、補修跡、白線の摩耗、タイヤ跡は生成時に加えています。
- 歩道と建物には Concrete Floor 01、Concrete Block Wall、White Plaster 02、Brick Wall 09、Grey Roof Tiles、Oak Wood Planks、樹皮には Japanese Zelkova Bark を使用しました。
- 空と照明は確認画像の描画時に Kloofendal 48d Partly Cloudy を読みます。信号柱も確認時だけ `oneway3d/out/oneway.glb` から読みます。どちらも町の GLB には含めていません。
- 店の業種と「止まれ」の文字は [Noto Sans CJK と Noto Serif CJK](https://github.com/notofonts/noto-cjk) の日本語書体（SIL Open Font License 1.1）で描いて画像にしています。フォント本体は含めていません。

[oneway3d](../oneway3d/LICENSES.md) の商店、排水設備、自転車、[town3d](../town3d/LICENSES.md) の植栽、電柱、自動販売機、メッシュの生成と出力、[highway3d](../highway3d/LICENSES.md) の素材処理と昼光を使用しました。外部の建物モデル、店舗写真、企業ロゴは使っていません。

## 再生成

`jam3d` で `taskset -c 0,1 python cross.py`、続いて `taskset -c 0,1 node cross_views.cjs` を実行します。Blender の Python モジュール bpy と既存の素材キャッシュを利用します。確認画像は a から g の順に並びます。
