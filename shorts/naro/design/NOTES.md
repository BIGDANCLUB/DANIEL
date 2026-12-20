# なろう系もしも　キャラクターデザイン

A「かっちり」は角の残る頭と直線的な袖・靴、B「ぷにっと」は丸い頬とふくらんだ袖・親指付きミトンが目印。集合と四方向は同じカメラで撮影した。まどかの目はティール、星ピンは正面から見て右。九条は白の上着に赤い腕章を付けた。

## 書き出し

リポジトリのルートで実行する。必要なものは Python 3、bpy 5.3、Pillow、NumPy と同梱の丸ゴシック。シート用のスクリプトはシーンをリセットするので独立したプロセスで使う。

```bash
python3 shorts/naro/design/make_sheet.py
python3 shorts/naro/design/make_sheet.py --only sheet_A --force
```

ファイル名は拡張子を外して指定する。既存の PNG はスキップし、最後まで書けた画像だけを出力先に移す。全10枚とも 1920×1080。屋上は人物・フェンス・立体文字を Blender で撮り、空・雲・遠景の校舎と発光のにじみをコードで合成した。

## 部品の使い方

```python
from math import radians
from shorts.naro.chars import SPECS, build_character, pose, set_face

m = build_character({**SPECS["madoka"], "hair": "f7b9af"}, style="B")
pose(m, "wave")
set_face(m, "smile")
m["head"].rotation_euler.z = radians(12)
m["flow0"].rotation_euler.y = radians(8)
m["arm.L"].keyframe_insert(data_path="rotation_euler", frame=1)
```

- 足元が原点、正面は −Y、上は +Z。プリセットは `you`、`madoka`、`daichi`、`kujo`。色は `hair`、`eyes`、`skin`、`coat`、`accent`、`bottom` に sRGB 6桁で指定する。
- `haircut` は `messy / long / crop / part`、`outfit` は `blazer / cardigan / open / council`。星は `pin=True`。髪型に合わせて目の形も変わる。
- `pose` は `stand / walk / surprised / wave`。首は `head`、肩と股は `arm.L / arm.R / leg.L / leg.R`。まどかの後ろ髪は `flow-3` から `flow3`、横髪は `side-1 / side1` で根元を回せる。
- `set_face` は `neutral / smile / surprised / blush / sad / angry`。PIL で描いた 1024 角の画像を共有し、各人のマテリアルで差し替える。表情を変えるコマのレンダー前に呼ぶ。ポーズも表情も自動でキーは打たない。


## 速度と画質

bpy 5.3.1、CPU 4 スレッド、Cycles、デノイズ有効。屋上は 5 サンプル、ほかは 4 サンプル。単位は秒。レンダー欄は Blender の PNG 書き込みまで、合計欄はシーン生成から文字入れ・合成・最終保存までの実測。表情は 1920×466 の上下 2 回を足した。

|画像|A レンダー|A 合計|B レンダー|B 合計|
|---|---:|---:|---:|---:|
|sheet|6.35|8.24|6.72|8.52|
|turn_madoka|6.40|7.50|6.64|7.85|
|faces_madoka|3.69|5.84|3.97|6.08|
|faces_you|3.62|5.59|3.46|5.34|
|hook_test|5.98|7.55|6.08|7.64|

屋上と同程度の約 6 秒で 36,000 コマを直列レンダーすると約 60 時間。これは静止画からの概算で、合成や動画化の時間を含まない。本編は同じカット内でモデルとテクスチャを使い回し、動く髪の影やフェンスにちらつきが出ないか連番で確認したい。


### EEVEE の確認

Lavapipe で動作した。環境変数 `VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json` と `LP_NUM_THREADS=4` を設定し、シート用スクリプトの `--engine BLENDER_EEVEE` と同じ 6 サンプルで集合 A を試した。初回 19.15 秒。シェーダーキャッシュを使った最終比較では 10.91 秒、同じシーンでカメラを少し移動した次のコマは 10.24 秒。いずれもテロップ合成前のフル HD レンダー時間。

人物は両エンジン共通の Principled BSDF。色とシルエットは近いが、EEVEE は前髪の下と襟元の影に粒が残り、床の接地影が薄くなった。この CPU 環境では Cycles の方が速く、影もなめらかだったので全10枚に採用した。

## 確認したことと注意点

- 10枚を開いて確認した。横顔に出たテクスチャの点、カーディガンの裾とスカートの干渉、数字の光のずれを修正した。通常の立ち姿で星ピンと両目が読める。主人公は長い前髪で眉の一部が隠れる。
- 手振り、歩き、驚きは別途試し撮りした。歩きは中間姿勢の例で、接地の自動補正はない。髪と袖は手付けで動かす構成なので、大きく首を回すカットでは横髪と肩の位置を調整する。
- 屋上の空と数字の光は今回のカメラ位置に合わせてある。動くカットでは発光の抽出範囲と光の粒を数字の投影位置に追従させる必要がある。


## B「ぷにっと」改訂版 v2

上の記録は初版のもの。新しい B は `chars.py` の `build_character(spec, style="B")` で生成する。前回の PNG はそのまま残した。`design/make_sheet.py` は初版の再現用に `legacy=True` を使う。A はこれまでどおり。

### 書き出しと比較

```bash
python3 shorts/naro/design/make_sheet_v2.py
python3 shorts/naro/design/make_sheet_v2.py --only madoka_M2_close --force
python3 shorts/naro/design/make_sheet_v2.py --only madoka_M1_close --fast --force
```

出力先は `design/v2/`。全8枚とも 1920×1080 PNG。`--only` は拡張子を除くファイル名。既存のファイルは `--force` を付けたときだけ置き換える。`--fast` は同じ解像度で `v2/fast/` に分けて保存する。初版と同様、シート作成時はシーンを初期化する。

[3案比較](v2/madoka_compare.png)ではカメラとポーズを統一した。全案で向かって右に金の星ピンを残した。

|キー|キービジュアル|髪と制服|瞳|
|---|---|---|---|
|madoka_m1|[M1 王道](v2/madoka_M1_close.png)|ピンクベージュのぱっつんロング、クリームのカーディガンと赤いリボン|ティールとミント|
|madoka_m2|[M2 清楚](v2/madoka_M2_close.png)|白銀から淡い水色のウェーブ、片側の編み込みと水色リボン、紺のカーディガン|青紫と水色|
|madoka_m3|[M3 華やか](v2/madoka_M3_close.png)|ミルクティーからピンクのツーサイドアップ、左右の小リボンとアイボリーのカーディガン|ティールと金|

[M1 四方向](v2/madoka_M1_turn.png)・[8表情](v2/madoka_M1_faces.png)・[4人集合](v2/cast_v2.png)・[夕やけの屋上](v2/hook_v2.png)

### 本編で使うとき

```python
from shorts.naro.chars import SPECS, add_beauty_lights, build_character, pose, set_face

m = build_character(SPECS["madoka_m1"], style="B")
pose(m, "stand")
set_face(m, "wink")
lights = add_beauty_lights((0, 0, 2.41))
```

- 従来の `SPECS["madoka"]` は従来の指定色を引き継ぐ。比較画像と同じ配色は `madoka_m1` を選ぶ。新しい案は `variant` で髪型、`tip` で毛先、`glow` で虹彩下部の色を指定する。初版の4人だけを順に呼ぶには `CAST` を使う。
- 改訂版は足元を原点に、頭の中心が高さ 2.849、アホ毛を含む身長が約 3.67。いずれも個別の `height` 倍する前の値。初版のカメラを流用する場合は注視点と画角を合わせる。
- 目を開けたほほえみは `neutral`、目を閉じて笑う表情は `smile`。ほかに `surprised / blush / sad / angry / wink / teary`。顔は4096角で描いて2048角に縮小し、前面に投影する。まつ毛と反射光はテクスチャに描き込んだ。肌は暖色の補光、髪の光の帯は頭基準の色グラデーションで表現した。
- `add_beauty_lights(target)` はワールド座標を受け取り、キー、フィル、暖色と寒色の輪郭光の4灯を返す。1シーンに1回でよい。屋上は夕景専用の照明で前景と遠景を分けて撮影した。
- 後ろ髪17束と細束を従来の7つの `flow` にまとめ、横髪は `side-1 / side1` に追従させた。屋上専用の `wind` は束を回転し、頭頂側の頂点を元の位置に戻す静止画用の処理。メッシュを直接変更するため、同じモデルに毎フレーム重ねて適用しない。

### 見直しと実測

初回のアップと全身で眉、編み込み、リボンの位置とスカート・靴下の重なりを修正。次の確認で前髪の先の折れ、背景ボケの暗い縁、屋上で髪が「100」に重なる問題を調整した。最終画像で目と星の向き、首元、横顔、後ろ髪の段差を確認した。真横では横髪が頬の一部にかかる。表情を読ませるカットには正面から斜めがおすすめ。

bpy 5.3.1、CPU 4スレッド、Cycles、デノイズ有効。レンダー欄は Blender の PNG 書き込みまで、合計欄はシーン初期化から背景・文字合成と最終保存までの秒数。表情は上下2段、屋上は遠景と前景の2回分を合算した。

|画像|サンプル数|レンダー秒|合計秒|
|---|---:|---:|---:|
|madoka_compare|6|5.29|8.00|
|madoka_M1_close|9|7.96|9.65|
|madoka_M2_close|9|8.36|9.88|
|madoka_M3_close|9|8.25|9.84|
|madoka_M1_turn|6|4.99|6.89|
|madoka_M1_faces|6|6.96|11.88|
|cast_v2|6|4.72|7.70|
|hook_v2|6|8.64|11.46|
|[M1 高速版](v2/fast/madoka_M1_close.png)|2|2.91|4.43|

同一構図で通常版と高速版を比較した。全画面のRGB各成分の絶対差は平均 0.61 / 255。高速版は細い毛先の縁にわずかなざらつきがあるが、瞳の星やまつ毛、頬の色は保てた。静止画1枚の比較で、動く髪や影のちらつきは未検証。
