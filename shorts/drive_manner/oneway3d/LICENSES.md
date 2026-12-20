# DM-005 の素材と利用条件

## 外部の美術素材

町の表面と昼の空に使った外部素材は下の11点です。すべて [Poly Haven のライセンス](https://polyhaven.com/license) による [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) の素材です。[town3d の素材表](../town3d/LICENSES.md) にある元画像と [昼の HDRI](../town3d/out/day.hdr) を読みました。外部の車両・人物・建物モデル、地図、店舗の写真、ロゴ、録音は使っていません。

| 素材と配布元 | 作者 | この場面での使用箇所 |
| --- | --- | --- |
| [Clean Asphalt](https://polyhaven.com/a/clean_asphalt) | Dimitrios Savva | 車道と路面標示の下地、粒の凹凸、粗さと陰影 |
| [Asphalt 04](https://polyhaven.com/a/asphalt_04) | Jenelle van Heerden、Sergej Majboroda | 広い範囲の舗装の色むら |
| [Asphalt 02](https://polyhaven.com/a/asphalt_02) | Rob Tuytel | 粒の違う舗装を重ねた部分 |
| [Concrete Floor 01](https://polyhaven.com/a/concrete_floor_01) | Rob Tuytel | 歩道、縁石、電柱と基礎 |
| [Concrete Block Wall](https://polyhaven.com/a/concrete_block_wall) | Charlotte Baglioni | 塀と門柱 |
| [White Plaster 02](https://polyhaven.com/a/white_plaster_02) | Rob Tuytel | 外壁の塗り |
| [Brick Wall 09](https://polyhaven.com/a/brick_wall_09) | Rob Tuytel、Matterfield | 店の外壁 |
| [Grey Roof Tiles](https://polyhaven.com/a/grey_roof_tiles) | Rob Tuytel | 住宅の屋根 |
| [Oak Wood Planks](https://polyhaven.com/a/oak_wood_planks) | Dimitrios Savva | 住宅の玄関 |
| [Japanese Zelkova Bark](https://polyhaven.com/a/japanese_zelkova_bark) | Charlotte Baglioni | 街路樹の樹皮 |
| [Kloofendal 48d Partly Cloudy](https://polyhaven.com/a/kloofendal_48d_partly_cloudy) | Greg Zaal | 画面の空、環境光と反射 |

道路用の画像は色、縮尺、凹凸を調整し、タイヤの跡や補修跡をコードで加えました。HDRI は撮影時に別に読みます。

## 今回作った部分

- 丁字路、標識、路面の矢印、商店の陳列と看板、排水溝、車載モニターのガイド線、自転車と乗り手はコードで作りました。看板は短い線を組み合わせた架空の模様です。車のプレートには文字を入れていません。
- 標識の寸法と向きの参考資料は [README の標識の項](README.md#標識と路面の矢印) にあります。図や写真の画像データは収録していません。
- [クラクション](out/horn.wav) と [バックの警告音](out/reverse.wav) は [movie.py](movie.py) で波形から合成しました。確認ページの文字はブラウザの日本語フォントで表示します。見本画像の文字も同じページの表示です。フォントファイルは収録していません。

## プロジェクト内の部品

- [town3d](../town3d/LICENSES.md) の建物・植栽・出力処理、[slope3d](../slope3d/LICENSES.md) の住宅、舗装と信号、[highway3d](../highway3d/LICENSES.md) の昼光と一般車5種を使用しています。
- [cars3d](../cars3d/LICENSES.md) のミニバン、[merge3d](../merge3d/LICENSES.md) の黒い高級セダン、一般車の運転手、灯火用コードを参照しています。各車の GLB は元のフォルダから読みます。
- [金森 v2](../cpp_avatar/kanamori/README.md)、[こわもての男 v1](../cpp_avatar/kowamote/LICENSES.md)、第2稿用の [店員 v2](../cpp_avatar/staff/README.md) は既存の人物です。各 VRM に設定された利用条件が適用されます。アバターの利用は作者のみ、商用利用は個人の収益化の範囲で、モデルの再配布はできません。人物の VRM はこのフォルダに複製していません。
- 表の CC0 は外部の美術素材11点に適用されます。プロジェクトの部品、コード、実行に使うライブラリにはそれぞれの利用条件があります。
