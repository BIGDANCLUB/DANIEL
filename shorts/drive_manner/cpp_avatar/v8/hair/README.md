# 水無瀬の髪 H5

本編用は `hair.glb`。編集用の `hair.blend` は毛束ごとにオブジェクトを分け、四角面のまま保存した。バインド時の頭頂は 1.657 m。骨は v7 の84本、髪を動かす骨は head、HairNape、HairMid、HairEnds、HairTip。材質名は Hair、HairInner。髪の色・テクスチャと座位の補正関数は従来どおり。Blender では Minase のカスタムプロパティ `seatDrape` を 0 から 1 にして座位の変位を確認できる。

`preview.glb` は組み込み済みの `../../out/minase_v8n.vrm` から顔・首・耳・耳飾りを取り出してH5と合わせたもの。体はレビュー時に同じ VRM から読み込む。どちらの読み込みでも VRM 内の古い髪を除く。VRM や他の担当フォルダには書き込まない。

## 見比べる

- [もみあげの比較](out/sideburn.jpg) の上段は左から動画の拡大、同じ場面の全体、H5の寄り。下段は正面、−32°、＋32°、＋90°、背面、−90°。
- [8方向](out/views.jpg)、[m3_14](out/video_m3_14.jpg)、[m6_20](out/video_m6_20.jpg)、[座位](out/seated.jpg)、[車内](out/cockpit.jpg) を用意した。各方向単独の画像は 1200×1200 px。動画とのカメラ合わせは目視で、表情や照明は本編のもの。
- [見直しの記録](VIDEO.md) に、修正前の比較と試作ごとの所見を記載した。

## 再生成と検査

このディレクトリで実行する。Python 3.13、NumPy、Pillow、bpy 5.1、Node.js 22.23、Playwright Chromium を使用。bpy は `.bpy51`、`../body/.work/b51`、普通の Python 環境の順に探す。画像は同時に1枚だけ描く。

```sh
mkdir -p .work
export TMPDIR="$PWD/.work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
nice -n 10 python3 -B build.py
nice -n 10 node validate.cjs
nice -n 10 python3 -B audit.py
nice -n 10 python3 -B review_views.py all side seat rear ends forehead crown_high
nice -n 10 python3 -B cockpit.py
nice -n 10 python3 -B motion_test.py --turn
```

`build.py --quick` は試作用の preview.glb だけを再生成する。顔だけ更新されたときは `build.py --preview`。車内確認の `cockpit.py` は `../merge/assemble.py` の出力先を `hair/.work/car.vrm` に指定し、撮影後に消す。第19話の運転姿勢と座位補正の値は `out/cockpit.json` に残る。実際のハンドルを握る姿勢を検査に含めるため、初回は動作検査前に車内を撮る。

| 記録 | 確認したこと |
| --- | --- |
| [counts.json](out/counts.json) | Blender で保存後に開き直した合計は23,708四角面、171部品。GLB は47,416三角面 |
| [validator.json](out/validator.json) | hair.glb と preview.glb を glTF Validator で検査。どちらもエラー0、警告0 |
| [audit.json](out/audit.json) | 出力した位置・法線の長さ・三角形の順番・UV・頂点色・骨と重み・座位変位。もみあげの実寸、面の反転、各部品内の自己交差、首振り時の距離 |
| [poses.json](out/poses.json) | 立位・Drive 36フレーム目・ハンドルを握る姿勢を各5方向。正面、左右32°、左右40°で、静止と0.15秒刻みの94時点を合わせた1,425状態 |
| [motion_check.json](out/motion_check.json) | 腕を下げた状態で前肩の束の頂点と対角線中点から服や腕までの距離を測定。毛先だけを揺らした場合と、4本の骨も動かした場合。首振りは左右30、40、45、60° |
| [views.json](out/views.json) | 描画に使ったファイルの識別値、カメラ設定と解像度 |

動作検査は、前髪・もみあげ・耳の後ろの自由な部分と、耳の下の長い髪を三角形にして、首・顔・耳・耳飾り・肩・服と照合する。座位では `seatDrape` を1にし、車側のベルトと縁も含める。髪の根元を頭に埋めた所は除く。作業中に首の調整が変わったため、組み込み済みの体に加えて、横15.5%増、のど12.5mm前、うなじ1.5mm後ろの首・肩・服も同時に検査した。すべての時点の間や、別の芝居での接触まで保証するものではない。

## 造形を直す場所

`lines.py` の Left は正面から見て画面左。独自に指定した位置は mm、頭頂を基準に下向きが正、奥行きは顔側が正。原画の座標は F が顔、T が全身正面、S が横、B が背面。1画素は F が0.68mm、T が1.636mm、S が1.613mm、B が1.638mm。

| 位置 | 原画線と各束の指定 |
| --- | --- |
| 頭頂 | SHELL、PART、PART_INK、START、RELIEF で丸み・分け目と各束の立ち上がりを調整 |
| 前髪 | FRONT と FRINGE の流れを共有する17本を BANGS で分け、TRACES と FLOAT で面に沿う細い線を追加 |
| もみあげ | CHEEK と FRAME_DEPTH がこめかみまでの線。SHOULDERS は頭頂からの高さ、横、奥行き、総幅、断面の角度。SIDE_SECTIONS は4枚の境と脇の毛の太さ・距離 |
| 耳の周り | HAIRLINE、ARCH、BEGIN、BURY、TUCK_INK が耳の上。BEHIND が耳の後ろから首すじの表面、UNDER_EAR が耳飾りの奥に置く内側の束 |
| 背面と裾 | FALL、GROOVE、ENDS、OPEN、SECOND_TIP、FORK_WIDTH、OVERLAY が主束と重なる中束・細い先。LINING と LINING_HEM が内側の面とその裾 |
| 浮き毛 | FLY の40本のうち20本を面の近くに寝かせ、残り20本は輪郭に出られるよう少し持ち上げた。最大幅0.42〜0.94mm、長さ約47〜114mm |

`curves.py` で原画線の位置と弧長を計算し、`sheets.py` で表裏を持つ四角の帯を作る。もみあげの4枚は共通の横断面とVを使い、互いに少し重ねて1つの先に絞る。U は各束の幅方向、V は根元0から毛先1。COLOR_0 は R が陰影、G が輪郭、B が束ごとの識別値。細い筋と光沢は本編の `../look` に従う。`build.py` で全頂点に共通の位置関数から重みを求める。耳の後ろの大きな束だけ、早めに head から HairNape に重みを移す。

原画との輪郭比較は OpenCV を使う `nice -n 10 python3 -B measure.py` で更新できる。版名を渡すと `out/iterations.csv` に数値も追記する。
