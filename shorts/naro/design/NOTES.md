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

