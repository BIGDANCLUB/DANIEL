# 素材の出どころ

## 車両データ

3台の形状、内装、ホイール、灯具は、このフォルダのコードから生成しました。GLB 内のシボ、織り目、タイヤの細い切れ込みの法線マップは数式で作成し、遮蔽の濃さを車体の形から計算しています。外部の自動車モデル、商標、文字入りプレート、写真の切り抜きは使用していません。

## 確認画像の屋外光と路面

[Poly Haven のライセンス表示](https://polyhaven.com/license)に基づき、以下の各素材を [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) で使用しています。配布元はすべて Poly Haven です。取得用の `light.py` は API のファイル情報とダウンロードしたデータの MD5 を照合します。

| 素材と作者 | 取得先 | 使用箇所 |
| --- | --- | --- |
| [Studio Garden](https://polyhaven.com/a/studio_garden) ／ Sergej Majboroda | [API](https://api.polyhaven.com/files/studio_garden) ・ [4K HDR](https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/studio_garden_4k.hdr) ・ [2K HDR](https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/studio_garden_2k.hdr) | 庭、植栽、建物の反射と背景 |
| [Symmetrical Garden](https://polyhaven.com/a/symmetrical_garden) ／ Greg Zaal | [API](https://api.polyhaven.com/files/symmetrical_garden) ・ [4K HDR](https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/symmetrical_garden_4k.hdr) ・ [2K HDR](https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/symmetrical_garden_2k.hdr) | 空、昼光、縦構図の背景 |
| [Asphalt 02](https://polyhaven.com/a/asphalt_02) ／ Rob Tuytel | [API](https://api.polyhaven.com/files/asphalt_02) ・ [色](https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/asphalt_02/asphalt_02_diff_2k.jpg) ・ [法線](https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/asphalt_02/asphalt_02_nor_gl_2k.jpg) | 駐車場の床 |

HDRI は露出と向きを変え、空の部分を合成しました。直射日光は影を落とす平行光源で表現し、縦構図では手前の路面に木漏れ日を加えました。白線と接地影はコードで作成しています。照明、地面、背景は確認用で、車両の GLB には含めていません。

照明テストで次の CC0 素材も試しました。仕上げの画像には使用していません。

- [Park Parking](https://polyhaven.com/a/park_parking) ／ Andreas Mischok
- [Bloem Olive House](https://polyhaven.com/a/bloem_olive_house) ／ Jenelle van Heerden、Greg Zaal
- [German Town Street](https://polyhaven.com/a/german_town_street) ／ Alexander Scholten
- [Abandoned Parking](https://polyhaven.com/a/abandoned_parking) ／ Sergej Majboroda

## プロジェクト内の素材

- 車両デザインの参考は `../art/van.png`、`../art/cars/van.png`、`../art/cars/kei.png` と `../scripts.md` の案1です。原画比較の左側は `../art/van.png` です。
- 乗車カットには指定された `../cpp_avatar/out/minase_v3.vrm` と `../cpp_avatar/kanamori/out/kanamori_v1.vrm` を読み込みました。水無瀬の運転姿勢は VRM 内の Drive と `../cpp_avatar/v3/stage.mjs` の寸法、金森は `../cpp_avatar/kanamori/out/poses.json` の drive を参照しています。乗員や乗車時のベルトは車両データに含めていません。
- プロジェクト内の原画・人物・コードの権利は元の取り扱いに従います。上の CC0 は Poly Haven の各素材に適用されます。
