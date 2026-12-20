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

## C　放課後の教室 v3

[教室で3案の全身を比較](v3/madoka_v3_compare.png)　／　[C1の8表情](v3/madoka_C1_faces.png)　／　[四方向](v3/madoka_C1_turn.png)　／　[4人集合](v3/cast_v3.png)　／　[夕やけの屋上](v3/hook_v3.png)

|プリセット|振り向き|髪と瞳|制服|
|---|---|---|---|
|`madoka_c1`|[C1](v3/taste_C1.png)|はちみつ色のミルクティー、青緑の瞳|ゆったりした白シャツ、紺のベストとプリーツ、えんじの細いリボン|
|`madoka_c2`|[C2](v3/taste_C2.png)|青みのある黒、耳の下から水色、グレーがかった水色の瞳|ライトグレーのカーディガン、白シャツ、紺のタイ、黒のプリーツ|
|`madoka_c3`|[C3](v3/taste_C3.png)|くすみピンクの外はね、こはくの瞳|フード付きの白いカーディガン、黒リボン、黒のプリーツ|

3案でカメラ、ポーズ、窓からの光をそろえた。星ピンは画面の左側。前髪を右へ流し、顔の下半分に小さめの目と口を置いた。C の `smile` は目を開けたほほえみ。表情名は従来の `FACES` と共通。

### 書き出し

リポジトリのルートで次のコマンドを実行する。シート用スクリプトはシーンを初期化する。既存ファイルはスキップし、`--force` で上書きする。`--only` は拡張子を除いたファイル名。通常版は `design/v3/`、高速版は `design/v3/fast/` に 1920×1080 の PNG で保存する。

```bash
python3 shorts/naro/design/make_sheet_v3.py
python3 shorts/naro/design/make_sheet_v3.py --only taste_C1 --force
python3 shorts/naro/design/make_sheet_v3.py --only taste_C1 --fast --force
```

### キャラクターと教室

```python
from shorts.naro.chars import SPECS, build_character, pose, set_face
from shorts.naro.sets import build_classroom

room = build_classroom()
madoka = build_character(SPECS["madoka_c1"], style="C")
pose(madoka, "stand")
set_face(madoka, "smile")
```

- 集合の男子3人は順に `you_c`、`daichi_c`、`kujo_c`。A・B 用のプリセットと `CAST` は従来のまま。v2 の M1 高速版を再レンダーし、既存 PNG と RGB 全画素が一致することを確認した。C でも `head`、左右の肩と股の操作は共通。
- 教室は窓が +Y 側、人物の足元が原点。木の床、机と椅子、黒板、ロッカー、青緑のカーテン、窓外の街と木々を生成する。返り値は教室全体の親オブジェクト。カメラと照明は撮影側の `make_sheet_v3.py` で設定する。
- 振り向きは教室を 960×540 で別撮りし、拡大して半径 7 px のガウスぼかしをかけ、フル HD の人物と合成する。被写界深度を2層で近似した。床との接地が見える全身比較と集合は、人物を教室に置いて同時に撮影した。
- 参考画像と試写を並べて、初回は額で波打つ前髪の流れと頬の見える幅を修正。次に袖に入る毛束を肩の後ろに流し、空の明るさとカーテンの位置を変更した。3案比較で C2 の水色が頭頂に出るのを抑え、C3 のピンクの彩度を下げた。四方向の試写で襟の奥のすき間を見つけ、シャツと襟に厚みを付けた。
- 真横では長い横髪が目を覆う。表情を見せるカットは正面から斜めを使う。髪の衝突は自動補正しない。屋上の `wind` は `flow-3` から `flow3` と `side-1` 配下の頂点を動かす静止画用で、同じモデルへの繰り返し適用は避ける。

### 教室付きの実測

bpy 5.3.1、Cycles、CPU 4 スレッド、デノイズ有効。各画像を単独で1回ずつ計測した。レンダー秒は Blender の PNG 書き込みまでで、振り向きは背景と人物の合計。合計秒にはシーン初期化、モデル生成、合成、最終保存も含む。Python の起動時間は含まない。

|画像|サンプル数（教室＋人物）|レンダー秒|合計秒|
|---|---:|---:|---:|
|C1|4＋10|7.69|9.64|
|C2|4＋10|8.04|10.08|
|C3|4＋10|8.02|10.07|
|[C1 高速版](v3/fast/taste_C1.png)|2＋2|3.86|5.94|
|3案の全身比較|6（同時）|13.60|17.69|
|4人集合|6（同時）|13.38|17.00|

C1 の通常版と高速版で全画面の RGB 各成分の絶対差は平均 1.26 / 255。高速版は毛先や窓枠などの細い境界でわずかにざらつく。連番でのちらつきは未検証。

## C　白雪まどか確定版 v4

[前後比較](v4/before_after.png)　／　[振り向き](v4/taste_v4.png)　／　[全身](v4/madoka_v4_full.png)　／　[四方向](v4/madoka_v4_turn.png)　／　[8表情](v4/madoka_v4_faces.png)　／　[夕やけの屋上](v4/hook_v4.png)　／　[教室の4人](v4/cast_v4.png)

本編では `madoka_c4` を指定する。旧版の `madoka` と v3 の C1〜C3 は従来通り。ミルクティーベージュの髪、青緑の目、星ピンと右へ流す前髪は C1 から引き継いだ。制服は C2 のライトグレーのカーディガン、白シャツ、紺のネクタイ、黒の無地プリーツスカート、紺のハイソックス。

```python
from shorts.naro.chars import SPECS, build_character, set_face

madoka = build_character(SPECS["madoka_c4"], style="C")
set_face(madoka, "smile")
```

### 書き出し

リポジトリのルートから実行する。通常版は `design/v4/`、高速版は `design/v4/fast/` に 1920×1080 の PNG で保存する。既存画像はスキップし、`--force` で再生成する。`--only` は拡張子を除いたファイル名を指定する。

```bash
python3 shorts/naro/design/make_sheet_v4.py
python3 shorts/naro/design/make_sheet_v4.py --only taste_v4 --force
python3 shorts/naro/design/make_sheet_v4.py --only before_after --force
python3 shorts/naro/design/make_sheet_v4.py --only hook_v4 --fast
```

前後比較は同じカメラの `taste_C1.png` と `taste_v4.png` から同じ範囲を等倍で切り出す。手元にない側だけ一時的に描画する。モデル更新後に比較も更新するときは上記の順で両方を再生成するか、全体に `--force` を指定する。

### 調整と確認

- 添付画像と振り向きを並べて確認した。初稿では横髪を片側8束から3束に減らしたが、同じ太さの束が重なっていた。次の試写では幅と曲がり方を変え、後ろ髪も C1 の39束から初稿19束、最終17束に絞った。腰より下で毛先の長さと向きを変え、肩と背中が束の間から見えるようにした。
- 頭の形に合わせて地髪を作り、根元の段差を抑えた。直立時の頭部ローカル座標で頭のメッシュ上端から髪の最高点までの差は C1 の約 0.134 から約 0.028 に減った。額と眉が見えるよう前髪を短くし、真横で目の端が見えるよう頬の束を下げた。
- 肩の回転軸をカーディガンと同色の生地で覆った。長い髪は Blender の Hook モディファイアで肩に近づくにつれて胴体の向きにも追従させた。直立、全身、教室と屋上の振り向き、左腕を上げて顔を約29度回した姿勢で、長い毛束と袖・袖口・身頃のメッシュが交差しないことを確認した。任意の動きに対する衝突判定は行わない。屋上の風は v3 と同じく静止画用。
- 旧版の確認として v3 の C1 高速版を一時ファイルに再描画し、既存 PNG と RGB 全画素の一致を確認した。
