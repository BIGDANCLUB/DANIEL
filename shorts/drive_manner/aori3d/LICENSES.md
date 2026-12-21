# DM-006　舞台、画像、動画の素材と利用条件

## 外部の美術素材

道路、町の表面、樹皮と昼の空に、プロジェクトにある [town3d の画像](../town3d/LICENSES.md) と [oneway3d の設定](../oneway3d/LICENSES.md) を再利用しました。下表はすべて [Poly Haven の素材利用条件](https://polyhaven.com/license) に基づく [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) の素材です。

| 素材・配布元 | 作者 | 用途 |
| --- | --- | --- |
| [Clean Asphalt](https://polyhaven.com/a/clean_asphalt) | Dimitrios Savva | 車道、白線、細かな凹凸と粗さ |
| [Asphalt 04](https://polyhaven.com/a/asphalt_04) | Jenelle van Heerden、Sergej Majboroda | 車道の色むら |
| [Asphalt 02](https://polyhaven.com/a/asphalt_02) | Rob Tuytel | 粒の違う舗装を重ねる |
| [Concrete Floor 01](https://polyhaven.com/a/concrete_floor_01) | Rob Tuytel | 歩道、縁石と基礎 |
| [Concrete Block Wall](https://polyhaven.com/a/concrete_block_wall) | Charlotte Baglioni | 塀と門柱 |
| [White Plaster 02](https://polyhaven.com/a/white_plaster_02) | Rob Tuytel | 外壁 |
| [Brick Wall 09](https://polyhaven.com/a/brick_wall_09) | Rob Tuytel、Matterfield | 商店の外装 |
| [Oak Wood Planks](https://polyhaven.com/a/oak_wood_planks) | Dimitrios Savva | 木部 |
| [Japanese Zelkova Bark](https://polyhaven.com/a/japanese_zelkova_bark) | Charlotte Baglioni | 公園と街路の木の幹 |
| [Grey Roof Tiles](https://polyhaven.com/a/grey_roof_tiles) | Rob Tuytel | 共通の材質準備で読み込み。今回の GLB に未使用の屋根材は含まれません |
| [Kloofendal 48d Partly Cloudy](https://polyhaven.com/a/kloofendal_48d_partly_cloudy) | Greg Zaal | [day.hdr](../town3d/out/day.hdr) を描画時に読み、空、昼光、反射に使用 |

道路は粒の大きさや色の違う画像を重ね、路面標示や跡をコードで描いています。HDRI は空の下部をぼかし、光量を調整しています。今回、新たに外部から美術素材を取得していません。

## 自作したものと既存の部品

- 舞台の構成、公園の入口と遊具、[あおば公園の文字と芽の図案](aoba.svg)、[赤ちゃんの絵と文字](../wagon3d/baby.svg)、仮人形、動き、カメラはこの回用に作りました。地図、実在の公園や店の写真、既製のステッカー、外部の人物・車モデル、音源は使っていません。
- 建物、街路樹、路面、車、照明とミラーの部品は [town3d](../town3d/LICENSES.md)、[slope3d](../slope3d/LICENSES.md)、[oneway3d](../oneway3d/LICENSES.md)、[highway3d](../highway3d/LICENSES.md)、[cars3d](../cars3d/LICENSES.md)、[merge3d](../merge3d/LICENSES.md) から使用しています。[白いワゴン](../wagon3d/LICENSES.md) と [夫](../cpp_avatar/husband/LICENSES.md) の内訳は各フォルダにあります。
- [水無瀬 v4](../cpp_avatar/out/minase_v4.vrm)、[警察官 v2](../cpp_avatar/police/LICENSES.md)、[店員 v2](../cpp_avatar/staff/README.md) を基にした夫の VRM にはそれぞれの利用条件があります。利用者は作者のみ、商用利用は個人の収益化の範囲で、モデルの再配布は不可です。人物は元の場所から読み込み、舞台の GLB には含めていません。
- 確認ページと画像や動画の見出しは実行環境の日本語フォントで表示しています。フォントファイルは収録していません。Three.js、three-vrm、FFmpeg などの実行用ソフトウェアにはそれぞれの利用条件があります。

表の CC0 は表に挙げた外部の美術素材に適用されます。プロジェクトのモデル、コード、確認画像や映像に新たな利用許諾を設定していません。
