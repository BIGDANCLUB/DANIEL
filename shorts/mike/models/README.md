# Mike Always Comes Home の人物モデル

## ほかのシーンへ読み込む

Blender 5.3.1 で「ファイル → アペンド」から `_work/mike/models/mike.blend` の `Collection/mike` を選ぶ。Emily は `emily.blend` の `Collection/emily` を選ぶ。乗客の名前は `npc_man`（眼鏡と鞄）、`npc_woman`（緑のコート）、`npc_a`、`npc_b`。各コレクションに同名のアーマチュアがあり、カメラと照明はコレクションの外にある。画像はすべてファイルに内蔵した。

1 単位が 1 m、Z が上、視線はおおむね −Y、本人の左は +X。初期姿勢は腕を開いた A ポーズ。単体ファイルを開いたときは F12 でスタジオ撮影できる。細い毛、肌、汗の確認には Cycles を使う。骨を表示するにはビューポートのオーバーレイをオンにする。

### 例　立ち姿と視線

下のコードはモデルをアペンドした後に Blender のテキストエディターで実行する。パスはこの作業環境用。別の環境では `pose.py` のあるディレクトリを指定する。ポーズ操作だけなら Blender 標準の Python で使える。

```python
import bpy, sys
sys.path.insert(0, "/home/user/daniel/shorts/mike/models")
from pose import pose, part, lite, rotate, xyz_rotation, embrace

m = bpy.data.objects["mike"]
pose(m, "stand")
for eye in ("LeftEye", "RightEye"):
    rotate(m, eye, xyz_rotation(x=-3, z=6))
skin = part(m, "Skin").data.shape_keys.key_blocks
skin["Smile"].value = 0.45
skin["Smile"].keyframe_insert(data_path="value", frame=1)
bpy.context.view_layer.update()
```

同名オブジェクトが既にある場合はアペンドしたコレクション内のアーマチュアを使う。子オブジェクトは名前に連番が付いても `part` で取得できる。

### 骨と姿勢

全員に 54 本。左右は `Left` または `Right` を先頭に付ける。

|部位|名前|
|---|---|
|胴と頭|Hips、Spine、Spine1、Spine2、Neck、Head|
|目|LeftEye、RightEye|
|腕|Shoulder、Arm、ForeArm、Hand|
|手指|HandThumb、HandIndex、HandMiddle、HandRing、HandPinky の末尾に 1〜3。例は LeftHandIndex2|
|脚|UpLeg、Leg、Foot、ToeBase|

`pose(rig, action)` は初期位置と回転をリセットする。シーンでの配置、接地、視線、キーフレームは姿勢を付けた後に設定する。引数は `stand`、`walk`、`run`、`sit`、`squat`、`crawl`、`hang`、`pushup`、`hug`。初期姿勢に戻すには `rest`。各ポーズは静止状態で、歩きなどの一周期は収録していない。`hang` は Mike の肩まわりの補正キー `Overhead` を有効にする。手動で上げ下げする場合はこのキーも補間する。

`rotate(rig, "Head", xyz_rotation(x=3, z=12))` の角度は度。親の姿勢から、アーマチュアの静止時の座標軸を基準に回す。指は `pose.py` の `curl(rig, "Left", 30)` でまとめて曲げられる。左右の手首を相手に合わせる 2 人用の抱擁には `embrace(m, e)` を使う。腕の届く範囲で手首の目標、ひじを向ける点、指の方向、手のひらの法線を `reach` に渡している。実際の床へ合わせる例は `scene.py` の `hug` にある。

Mike の上腕の補正は `Skin` の末尾に追加した `Flex.Left` と `Flex.Right`。左右の `ForeArm` の親に対する回転に応じてドライバーが動かす。前腕のひねりも回転量に含む。上腕だけでなく、シャツ本体 `Henley` と袖口の縁取りも連動する。手動でキーフレームを打つ必要はない。

シャツは肩と袖を一続きにした。首に沿う約2 cm のリブと前立ての上ボタンは開いた状態で固定している。ワッフル織り、ラグランの縫い目、ジーンズの色落ちは衣装の座標に固定されている。今回の更新で既存の骨・部品・キーの名前は維持したが、シャツの頂点配列は変わっている。すでにアペンドしたモデルは保存済みの複製なので、新しい衣装や表情を使うには更新版のコレクションを読み込む。

### 表情と救出後の切替

主役の `Skin` でキーを 0〜1 にする。歯、舌、まぶたなどの追従はドライバーで設定済み。笑顔は `Smile`、真剣は `Focus`、叫びは `Shout`、痛みは `Pain`、安堵は `Relief`、閉眼は `CloseEyes`、まばたきは `Blink`、開口は `OpenMouth`。まばたきは 0 → 1 → 0 を数フレームで打つ。閉眼同士や叫びと開口の重ね過ぎは避ける。目線には上記の目の骨を使う。

```python
m["Rescue"] = True
m.update_tag()
bpy.context.view_layer.update()
```

Mike の顔と服のすす、薄い汗のつや、シャツの小さな裂け目が同時に出る。`False` で通常に戻る。左手首の赤いヘアゴムと右手首の黒い時計は常時表示する。

#### Emily が気づいて涙ぐむ場面

Emily の `Skin` にだけ `JoyTears` を加えた。値を上げると目が大きく開き、眉頭が寄りながら上がる。下まぶたのふちが光り、口が少し開いて笑い始める。自然に笑顔へ移すには `JoyTears` を下げながら `Smile` を上げる。次の例は読み込んだ直後の Emily を使用する。

```python
e = bpy.data.objects["emily"]
face = part(e, "Skin").data.shape_keys.key_blocks
for frame, joy, smile in [(1, 0, 0), (10, 0.67, 0), (17, 1, 0), (30, 0, 0.7)]:
    for name, amount in [("JoyTears", joy), ("Smile", smile)]:
        face[name].value = amount
        face[name].keyframe_insert(data_path="value", frame=frame)
```

[表情一覧](../../../_work/mike/models/expressions.jpg) の最下段は `JoyTears` の正面 0.33、0.67、1 と、斜め 27 度での 1。検査用スクリプトでは `gallery.expression(e, JoyTears=1)` で呼び出せる。この関数は指定のない表情をゼロに戻す。

Emily の目尻の涙は `e["Tear"]` で切り替える。`embrace(m, e)` はオンに、`pose(e, action)` はオフにする。手動で変更したら `e.update_tag()` と `bpy.context.view_layer.update()` を実行する。抱擁時は `CloseEyes` を 1、`Smile` を 0.04 にする。旧ファイルを読み込んだシーンでも `embrace` を使える。

### 髪と軽量版

```python
e = bpy.data.objects["emily"]
lite(m, True)
lite(e, True)
keys = part(e, "Flow controls").data.shape_keys.key_blocks
keys["SwayLeft"].value = 0.35
keys["FallForward"].value = 0.15
bpy.context.view_layer.update()
```

`lite(rig, False)` で通常の本数に戻る。通常版と軽量版は同じファイルに入り、表示とレンダーを切り替える。遠景用の乗客は 1 種類。Emily の `Flow controls` はガイドの補助メッシュで、首と上体の動きを Geometry Nodes で髪に渡す。なびきは `SwayLeft`、`SwayRight`、`FallForward`。肩へのかけ方は `DrapeRight` と `TuckBack`。これらは手動の演出用で、カメラ角度から自動選択しない。衝突シミュレーションは行わない。

## 再生成

リポジトリのルートで以下を実行すると 6 個の .blend を作り直し、再読込検査をする。出力先は `_work/mike/models/`。各ファイルは同じディレクトリの一時ファイルに書き、保存が完了してから mv で置き換える。編集したモデルを残す場合は別名で保存しておく。

```sh
bash shorts/mike/models/rebuild.sh
```

`--checks` を付けると測定表、腕の比較画像、最終比較画像、姿勢、表情、集合写真、抱擁、回転映像も再生成する。途中で確認済みの段階画像、合図用ファイル、手書きの報告書は更新しない。作業用の画像は出力先の `tmp/` を使う。

- 動作環境は Python 3.13、bpy 5.3.1、NumPy、Pillow、OpenCV、SciPy、g++。検査画像と動画には DejaVu Sans Bold と FFmpeg が必要。SciPy がなければスクリプトが出力先の `.deps/` に入れる。
- 入力は `_work/mike/assets/{mpfb_data,mh_system}` の CC0 データと `_work/mike/turn/` のオリジナル設定画。体の比較はその下の `source/` を使う。読み込みと対応付けはこのディレクトリのコードで行う。
- `landmarks.py` と `solve.py` は 3 方向同時の最小二乗と薄板スプライン。`bake.py` は顔の投影と UV 焼き込み。`hair.py` は毛の生成、`haircheck.py` は比較用の色とマスクの独立描画。`build.py` は服、表情、骨を含めて保存する。
- `gallery.load(name, light=True)` でアペンドし、`gallery.ground(rig)` で最低点を床に合わせられる。`studio.reset()` はシーンを初期化するため、検査スクリプトは独立した Python プロセスで実行する。
- 最終画像を再現するコマンドは `rebuild.sh` に記載。`turn.py` は 16 方向の Cycles 撮影と各フレームの 3D 深度計算を使う。髪は基本形で固定し、軽量版を使う。
- `jersey.py` は Mike のシャツ、`physique.py` は体、法線マップと肘の補正、`oral.py` は口腔と閉眼時のまつげを扱う。`girth.py` は衣装込みの水平断面を比較し、`arms.py` は上段に設定画、中段に同じ向きのモデル、下段に屈曲と拡大を並べる。続く `cloth_check.py` は左右の袖口の径と正面・背中のシャツの色差を [shirt.md](../../../_work/mike/models/shirt.md) に記録する。
- 既存データと照合する場合は、変更前にこのディレクトリで `python contract.py record` を実行し、作り直した後で `python contract.py` を実行する。既存の関数の引数、骨、部品とキーの名前を照合する。
- `python scene.py bench` は軽量髪と3サンプルで2人の抱擁を計測する。`python scene.py draft` は同じ構図で1サンプル、カーブとメッシュの追加分割なし、直接照明のみの下書き用。どちらも 720×1280。顔と手を確認するときは `python scene.py final` を使う。
- `python scene.py draft sequence` は下書き1枚の後でカメラを0.5度ずつ回した2枚を追加し、Cycles のシーンデータを再利用する連続撮影を計測する。
