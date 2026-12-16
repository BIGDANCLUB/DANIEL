# DM-003 で使った素材

## 外部の美術素材

外部からの美術素材は下の11点です。[Poly Haven の利用条件](https://polyhaven.com/license)で [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) とされている素材を、前作の保存データから読みました。素材名は各配布ページにリンクしています。元ファイルの解像度、取得先と作者は[町の素材表](../town3d/LICENSES.md)と[取得コード](../town3d/sources.py)でも確認できます。

| 素材 | 作者 | 今回の使い方 |
| --- | --- | --- |
| [Clean Asphalt](https://polyhaven.com/a/clean_asphalt) | Dimitrios Savva | 道の骨材と白線の下地。色、法線、遮蔽と粗さ |
| [Asphalt 04](https://polyhaven.com/a/asphalt_04) | Jenelle van Heerden、Sergej Majboroda | 舗装の色むら |
| [Asphalt 02](https://polyhaven.com/a/asphalt_02) | Rob Tuytel | 粒の大きさの違う舗装と補修部分 |
| [Concrete Floor 01](https://polyhaven.com/a/concrete_floor_01) | Rob Tuytel | 歩道、縁石、電柱と基礎の色と法線 |
| [Concrete Block Wall](https://polyhaven.com/a/concrete_block_wall) | Charlotte Baglioni | 境界の塀と門柱の色と法線 |
| [White Plaster 02](https://polyhaven.com/a/white_plaster_02) | Rob Tuytel | 住宅の外壁の色と法線 |
| [Grey Roof Tiles](https://polyhaven.com/a/grey_roof_tiles) | Rob Tuytel | 寄棟屋根の色と法線 |
| [Oak Wood Planks](https://polyhaven.com/a/oak_wood_planks) | Dimitrios Savva | 玄関ドアの色と法線 |
| [Japanese Zelkova Bark](https://polyhaven.com/a/japanese_zelkova_bark) | Charlotte Baglioni | 街路樹の幹の色と法線 |
| [Gravel Floor 03](https://polyhaven.com/a/gravel_floor_03) | Charlotte Baglioni | 空き地の地面の色むら |
| [Kloofendal 48d Partly Cloudy](https://polyhaven.com/a/kloofendal_48d_partly_cloudy) | Greg Zaal | [昼の HDRI](../town3d/out/day.hdr)。空、環境光と反射 |

舗装や建物は色味、縮尺、凹凸を調整して道路の GLB に収録しました。空と環境光は撮影時に読みます。素材サイトのロゴや作例写真、外部の車両・建物モデルは使っていません。

## プロジェクト内のデータ

- 住宅、電柱、街路樹の枝、葉と出力処理には [town3d](../town3d/) のコードを使いました。草、遠くの木、照明、遠景の車3台には [highway3d](../highway3d/LICENSES.md) を使いました。信号とガードレールの形、車の変形と動き、車内の追加部品はこの場面用です。
- ミニバンとミントの軽は [cars3d](../cars3d/LICENSES.md) から読みます。確認画像では [水無瀬 v3](../cpp_avatar/v3/README.md) と [金森 v1](../cpp_avatar/kanamori/README.md) のトゥーン調のモデルと運転姿勢を使いました。人物のモデルは新しい GLB に含めていません。
- 車内の「録画中」「P」「OFF」「ON」「N」は線や立体で作図しました。家の表札は短い線の組み合わせです。フォントファイルは収録していません。確認ページと一覧の見出しは閲覧環境の日本語フォントで表示します。
- 上の CC0 の対象は表に挙げた11点です。プロジェクトのモデル、人物の利用設定、コードと作成物には各データの利用条件が適用されます。
