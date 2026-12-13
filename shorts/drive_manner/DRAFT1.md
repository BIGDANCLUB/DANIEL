# 案1　傷を嫌って　２台分とめる男

[42コマの一覧](scenes/draft1_contact.jpg) ・ [EEVEE の5コマ](scenes/draft1_eevee.jpg) ・ [声の時間表](audio/TIMING.md) ・ [Colab で本番を書き出す](colab/README.md)

**音付き試写** は `/home/user/out/drive_manner/draft1_preview.mp4` です。50秒、540×960、15 fps、750コマ。全31カットで平均1.61秒です。冒頭では白線が黒い車の下に入り、停め直した後にはオレンジの軽が右隣に入ります。最後の「駐車２台分」「プリン０個」は47.28秒と48.54秒を過ぎたコマから順に出ます。

## 編集する

[本編の Blender ファイル](scenes/scene_01.blend) を Blender 5.3.1 で開きます。30 fps、1〜1500コマ。下の時間軸に31個のマーカーがあります。人物の顔、店の札、声と効果音も本編に入っています。音に合わせて動きを調整する場合は時間軸で再生します。セリフと見出しの文字は書き出した後に重ねます。

|場所|入っているもの|
|---|---|
|[金森](models/kanamori.blend) ・ [修正後の上着](models/kanamori_jacket.png)|赤黒いノイズを外し、規則的なうろこと光沢をつけた上着。以前のポーズ一覧は修正前のものです。|
|[水無瀬](models/minase.blend)|承認済みの v3。原本をそのまま使い、本編に読み込んだ人物にだけ演技と口の動きを足しています。|
|[黒い車](models/van.blend) ・ [軽自動車](models/kei.blend)|車の前は −Y、運転席は −X 側。空オブジェクト `Driver • frame 25` の位置が各人物の運転ポーズの原点です。運転席側の `Driver door` を Z 軸で正方向に回すと開きます。|
|[町と喫茶店](models/cafe_lot.blend)|4枠の駐車場、歩道、街路樹、喫茶店、入口とベル、3種類の札、カウンター、ケース、プリン、皿、スプーン、店員。完売の札は本編の後半で出ます。|
|[本編の組み立て](scenes/build_scene.py)|2人の骨の動き、表情、カメラ、車と小物。待機車はオレンジ、反対端に駐車済みの車は青にしました。|
|[セリフ別の音声](audio/takes) ・ [音声と効果音](audio/mix.wav)|VOICEVOX:四国めたん（あまあま 0）、VOICEVOX:青山龍星（不機嫌 82）、VOICEVOX:雀松朱司（ノーマル 52）。効果音は [Python](voice_draft1.py) で合成しています。|

[ミニバンの下絵](art/cars/van.png) と [軽の下絵](art/cars/kei.png) は内蔵の画像生成を1枚ずつ別の codex exec で使いました。指示文は [ミニバン用](art/cars/van.txt) と [軽用](art/cars/kei.txt) にあります。車体、内装、車輪、グリルはすべて Blender の立体です。軽の色違いは同じ形を使っています。

## もう一度作る

以下は `shorts/drive_manner` での操作です。各作成スクリプトは同名の出力を更新します。手作業の変更がある場合は別名で保存してください。すでにある本編を Colab に送るだけなら `python3 colab/pack.py` だけで足ります。

この環境は Python 3.13、bpy 5.3.1、NumPy、Pillow、FFmpeg、Xvfb、Mesa、ModernGL です。店の札と見出しには Noto Sans CJK JP Black、字幕には `../fonts/MPLUSRounded1c-ExtraBold.ttf` を使います。

```bash
python3 models/build_kanamori.py
python3 models/build_cars.py
python3 models/build_lot.py
python3 voice_draft1.py
python3 scenes/build_scene.py
python3 colab/finish.py --bake
python3 colab/pack.py
```

音声は同じセリフの録音を再利用します。録り直す場合は VOICEVOX を 127.0.0.1 のポート 50021 で起動して `python3 voice_draft1.py --fresh` を実行し、本編以降を作り直します。

### 軽い試し書き

```bash
python3 -m pip install --target .work/d1/gl moderngl
PYTHONPATH=.work/d1/gl LIBGL_ALWAYS_SOFTWARE=1 xvfb-run -a python3 scenes/preview.py --scale 2 --replace
python3 colab/finish.py --preview --frames .work/d1/frames --output /home/user/out/drive_manner/draft1_preview.mp4
python3 scenes/review.py
```

途中から再開する場合は `--replace` を外します。試写は Blender の奇数コマの変形済みの立体とカメラを読み、OpenGL で描いて縮小します。本番の EEVEE とは影、髪、赤い上着、ガラス、金属の反射に違いがあります。カットや字幕は同じタイミング表を使います。15 fps では30 fpsの偶数コマから始まる切り替えが 1/30 秒後に見えます。

### 確認した範囲

- 完成した MP4 から42コマを抜き、全31カットを確認しました。字幕が目や口を隠す箇所、同じ人物の二重表示、車名やロゴ、ナンバーの文字は見当たりませんでした。髪の上に字幕がかかる構図はあります。
- 日本語の札と、白線をまたぐところから停め直すまでの位置関係を確認しました。音声は19本とも予定の枠内です。映像・音声は各50.00秒で、最終音声と元の WAV の相関は 0.9999 でした。
- 口は声の強さに合わせた簡単な開閉です。店員の手渡しは皿が滑る演出で、指と食器の動き、歩行は簡略化しています。
- EEVEE はローカルで一部のコマを確認しました。Colab の GPU での全編の書き出しは未確認です。
