# DM-007　素材と利用条件

## 外から使った美術素材

すべて [Poly Haven の CC0 1.0 素材](https://polyhaven.com/license) です。[町の素材表](../town3d/LICENSES.md) と [高速道路の素材表](../highway3d/LICENSES.md) にある取得済みのファイルを再利用しました。新たに取り寄せた画像・車・建物・人物・音源はありません。

| 素材 | 作者 | 使用箇所 |
| --- | --- | --- |
| [Clean Asphalt](https://polyhaven.com/a/clean_asphalt) | Dimitrios Savva | 本線、ランプ、補修跡、白線、店の駐車場の粒と凹凸 |
| [Asphalt 04](https://polyhaven.com/a/asphalt_04) | Jenelle van Heerden、Sergej Majboroda | 舗装の色むら |
| [Asphalt 02](https://polyhaven.com/a/asphalt_02) | Rob Tuytel | 補修部分の色 |
| [Concrete Floor 01](https://polyhaven.com/a/concrete_floor_01) | Rob Tuytel | 中央分離帯、縁石、柵と看板の基礎 |
| [Concrete Block Wall](https://polyhaven.com/a/concrete_block_wall) | Charlotte Baglioni | 対向車線側の防音壁 |
| [Gravel Floor 03](https://polyhaven.com/a/gravel_floor_03) | Charlotte Baglioni | 草地、路肩の外の斜面 |
| [Kloofendal 48d Partly Cloudy](https://polyhaven.com/a/kloofendal_48d_partly_cloudy) | Greg Zaal | [昼の空](../town3d/out/day.hdr)、環境光、車体の映り込み |

道路に合わせて表面の色、繰り返しの幅、凹凸を変えています。空は描画時に読み込み、地平線に近い部分の色と明るさを整えています。上の7点には [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/deed.ja) が適用されます。

## 作品内で作ったもの

- 分岐、出口と距離の標識、煙の模様と店、軽トラ、運転席3種、時計の文字盤、配車・動き・カメラ、確認画面はこの回用に作りました。地名は架空です。車のエンブレム、車名、ナンバーの文字、実在の看板は使っていません。
- [town3d](../town3d/) のメッシュ出力、[highway3d](../highway3d/) の舗装、中央分離帯、柵、植生、街並み、車体とタイヤの生成、昼の光、周囲の車を使いました。銀のセダンと小型車は通常版の車体に新しい内装を取り付けたものです。軽トラは車輪と材質を共用し、車台、運転室、平荷台を専用に作りました。
- 黒いミニバンとミントの軽は [cars3d](../cars3d/LICENSES.md)、灯火、車内鏡、仮の人は [merge3d](../merge3d/LICENSES.md) から使っています。[aori3d](../aori3d/LICENSES.md) の前後カメラ、検査とローカル再生の方法も参考にしています。
- [金森 v2](../cpp_avatar/kanamori/README.md)、[水無瀬 v6](../cpp_avatar/v6/merge/README.md)、差し替え用の [モブ3人](../cpp_avatar/mobs/) はプロジェクトの人物です。各 VRM の利用設定に従ってください。人物は元のファイルから撮影時に読み込みます。新しい GLB や確認ページに人物の VRM を収録していません。
- 標識、時計の数字、確認画像と動画の文字は制作環境の Noto Sans CJK JP で描画しました。フォントの利用条件は SIL Open Font License 1.1 です。フォントファイルの同梱はありません。Three.js、three-vrm、glTF Validator、FFmpeg などのソフトウェアには各配布元の利用条件が適用されます。

プロジェクトのモデルやコード、確認用の画像・動画に新たな利用許諾は設定していません。
