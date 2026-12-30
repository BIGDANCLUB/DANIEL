# 水無瀬の髪 H7

本編用は `hair.glb`。編集用の `hair.blend` は毛束ごとにオブジェクトを分け、四角面のまま保存した。バインド時の頭頂は 1.657 m。骨は v7 の84本、髪を動かす骨は head、HairNape、HairMid、HairEnds、HairTip。材質名は Hair、HairInner。髪の色・テクスチャと座位の補正関数は従来どおり。Blender では Minase のカスタムプロパティ `seatDrape` を 0 から 1 にして座位の変位を確認できる。

H7 で動かしたのは前髪の下端だけ。細い束を2〜4本ずつ、画面左4組、中央5組、画面右4組に寄せた。中央は一番長い先から左端へ10.15 mm、右端へ8.75 mm短くした。左右の目じり側は目頭側から20.4 mm、21.4 mm長くした。額にかかる細い線は左2本と右1本のまま。

`build.py` が `../head/head_b.glb` と体を `../merge/assemble.py` で `hair/.work/actor.vrm` に組み立てる。H7 の確認に使った頭は F13。`preview.glb` はこのモデルの顔・首・耳・耳飾りと今回の髪を合わせたもの。体は同じ一時 VRM から読み込む。組み立てに使うファイルが変わるときは、次の描画の前に `build.py --preview` を実行する。

## 見比べる

- [毛先の比較](out/tips.jpg) は左が動画の m6_22、m1_24、m3_26。右が正面、＋32°、−32°。見かけの両目の間隔を366 pxにそろえた。動画の傾きは元のまま。毛先だけを確認するには `nice -n 10 python3 -B review_views.py tips`。
- [前髪の比較](out/bangs.jpg) は動画とH7を1段ずつ交互に配置。H7の1段目は−32°、正面、＋32°。2段目は右から見た横、17°上から見た正面、反対の横。[揺れの比較](out/sway.jpg) は0秒、0.54秒、1.65秒、2.74秒。
- [もみあげの比較](out/sideburn.jpg) の上段は左から動画の拡大、同じ場面の全体、浴衣の正面、H7の寄り。下段は正面、−32°、＋32°、＋90°、背面、−90°。
- [8方向](out/views.jpg)、[m3_14](out/video_m3_14.jpg)、[m6_20](out/video_m6_20.jpg)、[座位](out/seated.jpg)、[車内](out/cockpit.jpg) を用意した。各方向単独の画像は 1200×1200 px。動画とのカメラ合わせは目視で、表情や照明は本編のもの。
- [H7の記録](TIPS.md)、[H6の計測と見直しの記録](BANGS.md)、[H5までの記録](VIDEO.md)。

## 再生成と検査

このディレクトリで実行する。Python 3.13、NumPy、Pillow、bpy 5.1、Node.js 22.23、Playwright Chromium を使用。bpy は `.bpy51`、`../body/.work/b51`、普通の Python 環境の順に探す。画像は同時に1枚だけ描く。

```sh
mkdir -p .work
export TMPDIR="$PWD/.work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
nice -n 10 python3 -B build.py
nice -n 10 node validate.cjs
nice -n 10 python3 -B audit.py
nice -n 10 python3 -B fit_check.py --dense
nice -n 10 python3 -B review_views.py all side seat bangs sway rear ends forehead crown_high
nice -n 10 python3 -B cockpit.py
nice -n 10 python3 -B motion_test.py --turn
```

`build.py --quick` では試作用の preview.glb を更新する。顔だけ更新されたときは `build.py --preview`。車内確認の `cockpit.py` は `../merge/assemble.py` の出力先を `hair/.work/car.vrm` に指定し、撮影後に消す。組み立ての設定が更新途中のときも、車内用の一時ファイルでは確認用 VRM の顔・体のデータを使う。第19話の運転姿勢と座位補正の値は `out/cockpit.json` に残る。実際のハンドルを握る姿勢を検査に含めるため、初回は動作検査前に車内を撮る。全工程の終了後は `hair/.work/actor.vrm` を消してよい。

| 記録 | 確認したこと |
| --- | --- |
| [counts.json](out/counts.json) | Blender で保存後に開き直した合計は23,948四角面、175部品。GLB は47,896三角面 |
| [validator.json](out/validator.json) | hair.glb と preview.glb を glTF Validator で検査。どちらもエラー0、警告0 |
| [h7_delta.json](out/h7_delta.json) | H6 と H7 の GLB を照合。位置と法線が変わったのは前髪の864頂点。ほかの140部品、全頂点色、骨と重み、面の順序、材質、画像、座位変位は一致 |
| [audit.json](out/audit.json) | 出力した位置・法線の長さ・三角形の順番・UV・頂点色・骨と重み・座位変位。前髪ともみあげの実寸、面の反転、各部品内の自己交差、首振り時の距離 |
| [fit.json](out/fit.json) | 額・まゆ・まつ毛・頬・胸元との静止時の距離。正面・左右32°・左右40°・上から・動画2方向での虹彩の見え方を561時点で計測。もみあげの順序と添え毛との距離 |
| [poses.json](out/poses.json) | 立位・Drive 36フレーム目・ハンドルを握る姿勢を各5方向。正面、左右32°、左右40°で、静止と0.15秒刻みの94時点を合わせた1,425状態 |
| [motion_check.json](out/motion_check.json) | 腕を下げた状態で前肩の束の頂点と対角線中点から服や腕までの距離を測定。毛先だけを揺らした場合と、4本の骨も動かした場合。首振りは左右30、40、45、60° |
| [views.json](out/views.json) | 描画に使ったファイルの識別値、カメラ設定と解像度 |

動作検査は、前髪・もみあげ・耳の後ろの自由な部分と、耳の下の長い髪を三角形にして、首・顔・眉・まつ毛・目・耳・耳飾り・肩・服と照合する。髪の根元を頭に埋めた所は除く。座位では `seatDrape` を1にする。車のベルトと縁は `belt` に別記。組み込み済みの体に加え、以前の横15.5%増、のど12.5 mm前の首と服も検査した。1,425状態で体・服・ベルトとの交差は0。首振りに合わせて毛先を揺らす追加検査では服まで最小1.27 mmだった。

`fit_check.py` の静止距離は正面、腕を下ろした姿勢で、髪の頂点と四角面の対角線中点から各対象の面まで測る。額は頭頂から80 mm以降、胸元は310 mm以降。すべてのもみあげの終端も別に測る。瞳については、各カメラで虹彩の内側半分のうち顔・白目・まぶた等に隠れていない頂点を調べる。時刻間のすべての接触、別の表情や芝居までを保証する検査ではない。

## 造形を直す場所

`lines.py` の Left は正面から見て画面左。独自に指定した位置は mm、頭頂を基準に下向きが正、奥行きは顔側が正。原画の座標は F が顔、T が全身正面、S が横、B が背面。1画素は F が0.68mm、T が1.636mm、S が1.613mm、B が1.638mm。

| 位置 | 原画線と各束の指定 |
| --- | --- |
| 頭頂 | SHELL、PART、PART_INK、START、RELIEF で丸み・分け目と各束の立ち上がりを調整 |
| 前髪 | FRINGE で3群の左右縁、BROW_DEPTH で奥行き、BANGS・BRUSH・TUFTS で H6 の基準線を再現。H7 の毛先は中央が CENTRE_TIPS、脇が TIP_GROUPS、内側の重なりが LAP_TIP。TRACES は額の開口にある細い毛 |
| もみあげ | CHEEK と FRAME_DEPTH がこめかみまでの線。SHOULDERS は頭頂からの高さ、横、奥行き、総幅、断面の角度。SIDE_SECTIONS は4枚の境、脇の毛の太さ・距離と4本の終点 |
| 耳の周り | HAIRLINE、ARCH、BEGIN、BURY、TUCK_INK が耳の上。BEHIND が耳の後ろから首すじの表面、UNDER_EAR が耳飾りの奥に置く内側の束 |
| 背面と裾 | FALL、GROOVE、ENDS、OPEN、SECOND_TIP、FORK_WIDTH、OVERLAY が主束と重なる中束・細い先。LINING と LINING_HEM が内側の面とその裾 |
| 浮き毛 | FLY の40本のうち20本を面の近くに寝かせ、残り20本は輪郭に出られるよう少し持ち上げた。最大幅0.42〜0.94mm、長さ約47〜114mm |

`curves.py` で原画線の位置と弧長を計算し、`sheets.py` で表裏を持つ四角の帯を作る。もみあげの4枚は共通の横断面とVで少し重なり、最後の48 mmで順にほどけて別々の筆先まで続く。U は各束の幅方向、V は根元0から毛先1。COLOR_0 は R が陰影、G が輪郭、B が束ごとの識別値。細い筋と光沢は本編の `../look` に従う。`build.py` で全頂点に共通の位置関数から重みを求める。耳の後ろと、えりに触れる手前で head から HairNape へ早めに重みを移す。

原画との輪郭比較は OpenCV を使う `nice -n 10 python3 -B measure.py` で更新できる。版名を渡すと `out/iterations.csv` に数値も追記する。H6の前髪は動画に合わせて線を引き直したため、原画線の残差の集計では従来の前髪の線を除いた。前髪の比較には `out/tips.jpg`、`out/bangs.jpg`、`out/audit.json` を使う。
