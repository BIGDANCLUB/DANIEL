# DM-004 の素材と利用条件

## 外部の美術素材

今回使った外部の画像素材は下の7点です。すべて [Poly Haven](https://polyhaven.com/license) の [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/deed.ja) です。[DM-002 の素材表](../highway3d/LICENSES.md) と [町の取得記録](../town3d/LICENSES.md) にある保存済みのデータを使いました。

| 素材 | 制作者 | 使用箇所 |
| --- | --- | --- |
| [Clean Asphalt](https://polyhaven.com/a/clean_asphalt) | Dimitrios Savva | 路面の色、法線、粗さと遮蔽。白線の細かな凹凸 |
| [Asphalt 04](https://polyhaven.com/a/asphalt_04) | Jenelle van Heerden、Sergej Majboroda | 路面の色むら |
| [Asphalt 02](https://polyhaven.com/a/asphalt_02) | Rob Tuytel | 補修跡 |
| [Concrete Floor 01](https://polyhaven.com/a/concrete_floor_01) | Rob Tuytel | 中央分離帯、柵の基礎、合流手前の島の縁石 |
| [Concrete Block Wall](https://polyhaven.com/a/concrete_block_wall) | Charlotte Baglioni | 防音壁 |
| [Gravel Floor 03](https://polyhaven.com/a/gravel_floor_03) | Charlotte Baglioni | 草地とのり面 |
| [Kloofendal 48d Partly Cloudy](https://polyhaven.com/a/kloofendal_48d_partly_cloudy) | Greg Zaal | 昼の空と照明。描画時に [day.hdr](../town3d/out/day.hdr) を読み込み |

舗装などの色と縮尺は道路に合わせて調整しています。新しい写真や外部の車両、人物、標識のモデルはダウンロードしていません。

## このプロジェクトのデータ

- [highway3d](../highway3d/) の路面、柵、草木、遠景と [town3d のメッシュ出力](../town3d/mesh.py) を利用しました。加速車線、合流の白線や矢印、標識の図柄、窓越しに見える運転手、三角表示板、擦り傷と動きの制御は今回作成しました。
- 黒いミニバンとミントの軽は [cars3d](../cars3d/LICENSES.md)、セダンと周囲の車は [highway3d](../highway3d/LICENSES.md) の既存の GLB です。車体の変形は [slope3d](../slope3d/impact.mjs) の方法をもとに、この2台のバンパー用に調整しました。
- [水無瀬 v4](../cpp_avatar/out/minase_v4.vrm)、[金森 v2](../cpp_avatar/kanamori/out/kanamori_v2.vrm)、[警察官 v2](../cpp_avatar/police/out/police_v2.vrm) はプロジェクト内の VRM から撮影時に読みます。新しい GLB に人物の VRM や既存の車は含めていません。各人物の利用条件は各 VRM と [警察官の案内](../cpp_avatar/police/LICENSES.md) を参照してください。
- 標識の「合流注意」「車間注意」と一覧の見出しは、制作環境の Noto Sans CJK JP を使って描画しました。フォントは SIL Open Font License 1.1 で、フォントファイルの同梱はありません。図形の標識は線と立体で作りました。
- 上の CC0 は表の7点に適用されます。プロジェクトのコード、人物、車などの扱いは元の利用条件に従います。
