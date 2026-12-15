# DM-002 の舞台と車に使った素材

## 外部の美術素材

下の7点はすべて [Poly Haven の CC0 1.0 素材](https://polyhaven.com/license) です。[CC0 1.0 の説明](https://creativecommons.org/publicdomain/zero/1.0/deed.ja)も参照できます。前回の舞台と同じ取得済みのファイルを使いました。配布元のファイル一覧と取得方法は [町の素材表](../town3d/LICENSES.md) と [取得スクリプト](../town3d/sources.py) にあります。

| 素材と配布元 | 制作者 | 使った部分 |
| --- | --- | --- |
| [Clean Asphalt](https://polyhaven.com/a/clean_asphalt) | Dimitrios Savva | 路面の粒と凹凸、遮蔽と粗さ。色、法線、ARM |
| [Asphalt 04](https://polyhaven.com/a/asphalt_04) | Jenelle van Heerden、Sergej Majboroda | 路面の色むら。色 |
| [Asphalt 02](https://polyhaven.com/a/asphalt_02) | Rob Tuytel | 補修箇所の粒。色 |
| [Concrete Floor 01](https://polyhaven.com/a/concrete_floor_01) | Rob Tuytel | 中央分離帯などのコンクリート。色と法線 |
| [Concrete Block Wall](https://polyhaven.com/a/concrete_block_wall) | Charlotte Baglioni | 防音壁。色と法線 |
| [Gravel Floor 03](https://polyhaven.com/a/gravel_floor_03) | Charlotte Baglioni | 草地と地面。色 |
| [Kloofendal 48d Partly Cloudy](https://polyhaven.com/a/kloofendal_48d_partly_cloudy) | Greg Zaal | 昼の空と環境光。[2k HDR](../town3d/out/day.hdr) |

路面などはスクリプト内で色や縮尺を調整し、GLB に埋め込みました。HDRI は描画時に読み込みます。地平線付近を空の色になじませ、遠景の町と山は自作の形を重ねています。

## この作品のデータ

道路、車両、架空の標識、金具、バッグとクラブ、発光と変形の処理は本作向けに作成しました。外部の車両モデル、社章、実在の地名や路線名、車名、番号の文字は使っていません。画面に入れる看板とドアの文字は「出口 2 km」「警察」です。文字と一覧の見出しは環境に導入済みの Noto Sans CJK JP で描画しました。フォントは SIL Open Font License 1.1 で、フォントファイルの同梱はありません。

道路の書き出しには [town3d/mesh.py](../town3d/mesh.py) を使いました。組み立て例と画像・動画にはプロジェクト内の [車3台](../cars3d/LICENSES.md)、[水無瀬](../cpp_avatar/)、[金森](../cpp_avatar/kanamori/)、[警察官](../cpp_avatar/police/LICENSES.md) を使用しています。これらのモデルと新規の造形・コードにはプロジェクトそれぞれの利用条件が適用されます。上の CC0 は表の7点に限ります。
