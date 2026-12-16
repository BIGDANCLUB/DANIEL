# LB-007　ただのプラスチックの箱を、猫のトイレにする方法

[完成版 1080×1920](../../../_work/overseas/out/LB-007.mp4) ・ [軽量版 720×1280](../../../_work/overseas/out/LB-007_720p.mp4)

**138.40秒、30fps、4,152コマ**。両方ともH.264、BT.709、yuv420p、音声はAAC、48kHz、ステレオです。

|動画|バイト数とffprobe|映像・音声の長さと表示時刻|全体の音量|真のピーク|
|---|---:|---:|---:|---:|
|[LB-007](../../../_work/overseas/out/LB-007.mp4)|[72,992,770](../../../_work/overseas/litterbox/LB-007_probe.json)|[138.40秒](../../../_work/overseas/litterbox/LB-007_pts.txt)|[-13.9 LUFS](../../../_work/overseas/litterbox/LB-007_levels.txt)|-2.0 dBTP|
|[LB-007_720p](../../../_work/overseas/out/LB-007_720p.mp4)|[30,724,517](../../../_work/overseas/litterbox/LB-007_720p_probe.json)|[138.40秒](../../../_work/overseas/litterbox/LB-007_720p_pts.txt)|[-13.9 LUFS](../../../_work/overseas/litterbox/LB-007_720p_levels.txt)|-2.0 dBTP|

## 完成版で確かめたこと

- 2本とも ffprobe で映像・音声・ファイル全体の長さが一致し、表示時刻の重複や欠落もありません。音量と真のピークは完成動画をデコードして ebur128 で測定しました。圧縮前の音と1秒ごとに比べた左右の相関係数は[1080版](../../../_work/overseas/litterbox/LB-007_audio.txt)と[720版](../../../_work/overseas/litterbox/LB-007_720p_audio.txt)でともに最小0.99814です。
- [字幕](../../../_work/overseas/litterbox/text.json)は白の1語ずつ、見出しは白、名前は黄の6種類です。Figtree の太さは900。いちばん長い DEEP ENOUGH TO DIG に合わせて名前の基準をすべて73pxにしました。数字を入れた表示は 1.5x と cats + 1 だけです。全420語が順番どおりで最短3コマ。延べ5,141個の文字枠で画面外へのはみ出し、頭、ほかの文字、器、かご、敷物と手前の小物との重なりは0件です。頭の枠は延べ2,127個で、画面の外に出たものはありません。[検査結果](../../../_work/overseas/litterbox/verification.json)
- [黒い面の検査](../../../_work/overseas/litterbox/surfaces.csv)は全4,152コマ中 **0件**。第5話と同じ面の再投影と8方向の連結判定です。広い三角形は各走査線で候補範囲を狭め、見本の1コマは最適化前後で同じ画素になることを確認しました。文字や境界などを除いた計4,628,382,188画素のうち、RGBすべて55以下の点が1,271画素ありましたが、32画素以上連なった黒い面はありません。暗い点が多い[2277コマ目付近の拡大](../../../_work/overseas/litterbox/pixel_2277.png)では箱の前のひげが見えます。
- [立体の検査](../../../_work/overseas/litterbox/geometry.json)では猫の頂点を全コマで再計算し、ふち・底・床・壁・戸口・洗濯機・器の該当面と比べました。足裏などの接触に2mmの許容幅を設けています。初回は器に6コマ、箱から出る際のふちに2コマで超過し、食器から鼻を離し、後ろ足の軌道を高くしました。最終版で2mm超は0件です。
- 描画は552コマ、2,513コマの時点で中断し、いずれも再開できました。[再描画の比較](../../../_work/overseas/litterbox/repeatability.txt)で13枚の絵と検査記録が一致しました。前の回のファイルや既存の動画には変更を加えていません。今回の中間ファイルを含む使用量は約1.65GBです。

## 目で見直したところ

1080版を読み戻し、0秒から138秒まで1秒ごとに139枚を確認しました。台詞と絵の時刻、猫の大きさと横顔、体や足の境目、画面の下の余白、字幕や名前の位置を見ました。初回の見直し後、5場面233コマを描き直し、再圧縮した区間の36枚と[回転・入る動きの拡大](../../../_work/overseas/litterbox/redo_side.jpg)を再確認しました。最長の場面は97コマ、約3.23秒です。

|時刻と一覧|見直した内容|
|---|---|
|[0〜19秒](../../../_work/overseas/out/lb_final_sheet_01.jpg)|4秒で砂を入れた箱へ引き、But で後ろ足が外に残る絵に切り替わります。最初の完成版で、一回転の途中に目が頭上にのぞきました。カメラを下げて後ろを向くときにあごを引きました。|
|[20〜39秒](../../../_work/overseas/out/lb_final_sheet_02.jpg)|花の印から鼻へ寄り、無香料に替えて同じ角度で鼻を追います。薄い砂の下に箱の底が見えます。|
|[40〜59秒](../../../_work/overseas/out/lb_final_sheet_03.jpg)|掘るとくぼみができ、砂をかけると消えます。ふちの足先、スコップの灰色の丸、洗う手を確認しました。|
|[60〜79秒](../../../_work/overseas/out/lb_final_sheet_04.jpg)|毎日すくう場面と紫の箱に入る場面は、黄色い文字の後ろにタオルや葉が入らない角度に直しました。「完璧」の直後に戸口で止まります。|
|[80〜99秒](../../../_work/overseas/out/lb_final_sheet_05.jpg)|未使用の箱と紫の箱を見比べ、巻き戻しから赤丸までを確認。巻き戻しにも修正した引きの絵を反映しました。|
|[100〜119秒](../../../_work/overseas/out/lb_final_sheet_06.jpg)|再び跳ね、器を移し、居間へ。最後の名前は後ろの額絵と重なったため画角を調整しました。|
|[120〜138秒](../../../_work/overseas/out/lb_final_sheet_07.jpg)|今日の確認、獣医への相談、言いかけから最初の空箱までを確認しました。|

[冒頭33枚](../../../_work/overseas/out/lb_opening_sheet.jpg)と[ループ25枚](../../../_work/overseas/out/lb_loop_sheet.jpg)は0.25秒ごとの最も近いコマです。[伏線14枚](../../../_work/overseas/out/lb_clue_sheet.jpg)では冒頭・花の砂・固まりの引きで、洗濯機、箱と器が同時に見えます。[顔の拡大24枚](../../../_work/overseas/out/lb_side_sheet.jpg)で横顔の目の光、まばたき、上から見た顔と後ろ姿も確認しました。[抽出コマの一覧](../../../_work/overseas/litterbox/review.json)

## まだ気になるところ

- 65語は最短の3コマ、0.10秒で切り替わります。声なしで字幕だけを追うと速い箇所があります。発音と抑揚の確認は原稿なしの自動認識までで、人の耳での評価はしていません。
- 部屋を見せる広い絵では猫が小さくなり、鼻や前足を見せる寄りではしっぽや箱の端が画面の外に出ます。顔と字幕は離しました。砂粒や泡、衣類は形を簡略化しています。
- 接触判定は指定した面と猫の頂点が対象です。床で最大約1.62mm、ふちで1.40mm、器で約1.77mmの接触があります。コマ間の動きや砂粒、手指と道具の細部までは判定していません。

[配役と道具](../../../_work/overseas/litterbox/look/cast.png) ・ [洗濯室と居間](../../../_work/overseas/litterbox/look/rooms.png) ・ [6つの動き](../../../_work/overseas/litterbox/look/moves.png) ・ [題名の案と概要欄](DESCRIPTION.md)

## 収録と照合

Gemini 3.8 Flash TTS（`gemini-3.8-flash-tts`）の Orus。全8段落、76場面、420語です。TTSは[送信記録](../../../_work/overseas/litterbox/voice/flash/calls.jsonl)のとおり計5回。ほかの音声モデルは使っていません。日次上限には当たりませんでした。

- 1回目に [voice_batch.prefill](../voice_batch.py) で8段落を一括収録しました。[全編の認識結果](../../../_work/overseas/litterbox/voice/flash/batch_00-09_28419e9_0.txt)は420語一致しました。語の時刻で切り分けて段落別に照合すると、[そのまま使えたのは5段落](../../../_work/overseas/litterbox/voice/flash/prefill.json)でした。
- 2回目は長さの表現が抜けた第1段落、3回目は冒頭の But が抜けた第3段落を個別収録しました。第6段落の Where has が短縮形で認識されたので4回目に録り直しました。その音声では does が did と認識されたため、5回目を採用しました。差は自動認識の結果で、発音だけに起因するとは限りません。
- [採用8本](../../../_work/overseas/litterbox/voice/flash/selected.json)の長い間を詰め、音の高さを保って速さを整えました。[最終音声](../../../_work/overseas/litterbox/voice/flash/Orus.wav)は毎分182語。Gemini 3.8 Flash に音と文字起こしの一般的な指示だけを渡し、[原稿なしの書き起こし](../../../_work/overseas/litterbox/voice/flash/master_asr.txt)と照合しました。大文字小文字と句読点を除き、全420語の内容と順番が一致しました。PocketSphinx で編集後の声に合わせた [timing.json](timing.json) に WAV の SHA-256 も保存しています。
- BGM、録音した環境音ともにありません。砂を注ぐ音、掘る音とかける音、プラスチックのこすれ、スコップ、泡、くしゃみ、足音、洗濯機の水音と脱水音、のどを鳴らす音を波形とノイズから合成しました。声に合わせて効果音を下げ、離れた部屋での脱水音は小さくしています。[効果音の時刻](../../../_work/overseas/litterbox/cues.json) ・ [圧縮前の計測](../../../_work/overseas/litterbox/sound.log)

## 絵で選んだこと

- 第5話の [猫A](../catshelter/cat.py) を読み込み、この回だけ青緑の首輪をつけました。歩く、鼻を寄せる、まばたきなどは前の回と共通です。前足の行き先を変えるときは肩との間をつなぎ直しています。狭いところではしっぽを背中に近づけます。
- ミント色が最初の箱、薄紫がろうかの箱です。色を変えたのは朝の比較で区別できるようにするためです。花の印の袋は香りの演出です。汚れは灰色の丸にとどめ、そそうや用を足している最中の姿は出していません。
- 冒頭の洗濯機は停止中です。かごと器も入れたまま、猫の大きさ、鼻、白い前足へ順に視線を移します。巻き戻して初めて赤い丸を出します。箱を少しずらしても音がし、器を別室に移してから、箱を居間の角へ運びます。最後は空箱へ戻します。
- [事実の表](FACTS.md) は変更していません。砂の深さには数値を付けず、ふたの優劣も扱いません。猫が片方だけを選んだ理由は物語の演出です。箱や砂の条件は[オハイオ州立大学獣医学部](https://indoorpet.osu.edu/cats/basic-indoor-cat-needs/litter-boxes)、受診の呼びかけは[コーネル大学獣医学部](https://www.vet.cornell.edu/departments-centers-and-institutes/cornell-feline-health-center/health-information/feline-health-topics/feline-behavior-problems-house-soiling)も参照しました。指定の注意文は概要欄と音声に全文を入れました。

## 途中からの再開

リポジトリの先頭で `bash shorts/overseas/litterbox/run.sh` を実行します。収録済みの声と時刻表を使うので、描画時にAPIキーは不要です。途中で止まった場合は同じコマンドで続けます。描画中の状況だけを見る場合は下の `python progress.py` までです。

```bash
cd shorts/overseas/litterbox
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_THREAD_LIMIT=1
export TMPDIR="$PWD/../../../_work/overseas/litterbox"
python progress.py
python transcript.py
python film.py --resume --jobs 4
python verify.py
python geometry.py
python sound.py > "$TMPDIR/sound.log"
python delivery.py --resume
python review.py
```

- `python studies.py` が段階1の見本、`python film.py --preview` が各場面の見本です。`python preflight.py 1` で描画前に文字の位置を全コマ調べられます。
- 部分修正は上の描画行を `python film.py --scenes dig cover` のように置き換えます。秒で指定する場合は `python film.py --from 41 --to 44.6` です。部分描画には `--resume` を付けません。その後は検査と圧縮、画像一覧の作成を同じ順に進めます。
- コマは `_work/overseas/frames_lb/` の可逆WebPとJSONの組です。両方が完成した組だけを再利用します。動画は6秒ごとに両方の解像度を同時に圧縮し、変更された区間を再作成します。途中のファイルはこの回の作業場所にあります。
- 収録済みの段落を使った声の再構成は `python record.py --master` です。新たな書き起こしは `python record.py --verify`、検査と時刻表の反映は `python transcript.py --install` です。書き起こしにはAPIキーが必要です。音声を変更する際には、現在の音声、時刻表、コマと圧縮済み区間を別に保存してください。既存の呼び出し記録はそのまま残します。

## 台本と場面

英語は読み上げ順です。番号は [事実の表](FACTS.md) に対応します。場面名は部分描画に使います。

|開始秒|場面|英語|日本語の意味|FACTS|
|---:|---|---|---|---|
|0.00|plain|Even a plain plastic tub,|ただのプラスチックの箱でも、|1,6,7|
|2.40|pour|once you pour in some litter,|砂を入れたら、|2,3|
|4.00|home|is already a litter box.|もう猫のトイレです。|1,6,7|
|6.13|front|But only half the cat fits.|でも、猫が半分しか入らない。|1|
|8.17|back|The other half is still waiting.|残りの半分はまだ順番待ち。|1|
|10.07|stuck|She tries to turn around. No luck.|向きを変えようとしても、無理。|1|
|12.10|swap|So give her a bigger tub.|そこで、大きい箱を用意します。|1|
|14.13|length|Aim for at least one and a half times her length.|目安は体の長さの少なくとも1.5倍。|1|
|16.83|turn|Same cat. One full turn.|同じ猫が、ぐるりとひと回り。|1|
|18.63|size|Big enough.|これなら十分な広さ。|1|
|19.37|flowers|But why does it smell like roses?|でも、どうしてバラの香りがするの？|2|
|21.43|sniff|One sniff...|ひと嗅ぎして…|2|
|22.33|sneeze|and there goes the whole cat.|今度は丸ごと逃げちゃった。|2|
|24.03|fine|Most cats prefer fine, unscented litter that clumps.|多くの猫は香りのない、細かく固まる砂が好き。|2|
|27.27|mix|Mix the new litter in a little at a time.|新しい砂は少しずつ混ぜてね。|12|
|29.43|again|Same nose. Another sniff.|同じ鼻でもうひと嗅ぎ。|2|
|31.13|enter|In she goes.|入りました。|2|
|32.00|scent|Unscented.|無香料です。|2|
|32.90|sound|But listen to that little paw.|でも、あの小さな足の音を聞いて。|3|
|35.20|scrape|She's scratching the plastic.|プラスチックをひっかいてる。|3|
|37.67|thin|There's barely enough litter to move.|動かせる砂がほとんどありません。|3|
|39.73|more|So pour in some more.|そこで、もう少し足します。|3|
|41.03|dig|Same paw. Now she can dig a hole|同じ前足で、今度は穴が掘れて、|3|
|43.10|cover|and cover it right back up.|すぐにまた埋められます。|3|
|44.57|depth|Deep enough to dig.|掘れる深さです。|3|
|45.77|days|But skip a few days...|でも、何日か放っておくと…|4|
|47.47|clumps|and the clumps take over.|固まりだらけ。|4,6,7|
|48.87|paws|Count the paws on that rim.|ふちの足を数えてみて。|4|
|50.33|four|All four.|全部、4本。|4|
|51.00|scoop|So scoop out the clumps every day.|だから固まりは毎日すくいます。|4|
|53.30|soap|Regularly empty the box and wash it|定期的に中身を空にして、箱を洗います。|4|
|55.27|mild|with mild, unscented soap.|香りのない、おだやかな石けんで。|4|
|57.47|clean|Add fresh litter. Where are those paws now?|新しい砂を入れたら、あの足はどこ？|4|
|59.63|inside|All four inside.|4本とも中です。|4|
|60.90|daily|Scoop every day.|毎日すくおう。|4|
|62.23|only|But that's her only box.|でも、箱はこれだけ。|5|
|64.03|far|What if she's way across the house|家の反対側にいて、|5|
|65.83|hurry|and she needs to go right now?|今すぐ行きたくなったら？|5|
|68.23|count|Plan for one box per cat, plus one.|猫1匹にひとつ、それにもうひとつ用意します。|5|
|70.83|hall|For her, that's two boxes in separate spots.|この子には別々の所にふたつ。|5|
|73.67|near|Same long hall. Now it's a short walk.|同じ長いろうかでも、少し歩けば着きます。|5|
|75.93|extra|One extra box.|もうひとつの箱です。|5|
|77.37|perfect|There. Perfect.|よし、これで完璧。|1,2,3,4,5|
|78.83|pause|So why does she stop at the door...|じゃあ、どうして戸口で止まって…|6,7|
|80.97|away|and walk away?|行ってしまうの？|6,7|
|82.17|morning|By morning, this box is spotless.|朝になっても、こっちはぴかぴか。|6,7|
|84.73|used|Only the second one has been used.|使ったのはもうひとつだけ。|5,6|
|86.53|rewind|Rewind. Look past the cat.|巻き戻そう。猫の向こうを見て。|6,7|
|88.13|where|Where has that first box been all along?|最初の箱は、ずっとどこにあった？|6,7|
|90.57|drum|Right beside the washing machine.|洗濯機のすぐ横。|7|
|92.20|meals|And right next to her food and water.|しかもごはんと水のすぐ隣。|6|
|94.60|spin|Here comes the spin cycle.|脱水が始まるよ。|7|
|96.57|bolt|There goes the cat.|猫はとんでいっちゃった。|7|
|97.63|step|So slide the box a step away.|箱を一歩分ずらしてみよう。|7|
|99.93|rattle|Another rattle. Another jump.|またガタガタ。やっぱりびくっ。|7|
|101.97|separate|Let's move her bowls to another room.|器は別の部屋に移そう。|6|
|103.80|dinner|She can eat here.|ここでごはん。|6|
|104.63|corner|Now give the box a quiet corner,|今度は箱を静かな角に置きます。|6,8|
|107.00|view|away from busy feet, with a view of the room.|人があまり通らず、部屋を見わたせる所。|6,8|
|109.70|distant|Same spin cycle. Can you even hear it?|同じ脱水音。聞こえるかな？|7|
|112.33|slow|She takes her time.|ゆっくり入ります。|6,7|
|113.50|dig2|A little digging.|少し掘って、|3,6|
|114.57|cover2|A little covering.|少しかけて、|3,6|
|115.73|tail|And up goes that tail.|しっぽがぴん。|6,7|
|117.40|quiet|A quiet corner.|静かな角です。|6,7,8|
|119.00|today|Check your setup today.|今日、確かめてみて。|1,2,4,5,6,7|
|120.17|checksize|At least one and a half times her length?|体の長さの1.5倍以上？|1|
|122.17|checkfine|Unscented litter?|砂は無香料？|2|
|123.33|checkclean|Scooped every day?|毎日すくってる？|4|
|124.50|checkcount|One box per cat, plus one?|猫の数にもうひとつ？|5|
|126.50|checkroom|Far from noisy machines and meals?|うるさい機械やごはんから離れてる？|6,7|
|128.63|simple|This is a simplified animation.|これは簡略化したアニメです。|9|
|130.60|different|Every cat is different.|猫によって違います。|9|
|132.00|stop|If your cat suddenly stops using the litter box,|急にトイレを使わなくなったら、|11|
|134.73|vet|call your vet first.|まず獣医さんに電話してね。|11|
|135.97|loop|And to think, it all started with...|そういえば、すべての始まりは…|1,6,7|
