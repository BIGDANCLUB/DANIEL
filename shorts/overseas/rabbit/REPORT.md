いつもの Flash TTS で録り直した


# RB-006　ただの木の小屋を、うさぎの家にする方法

[完成版 1080×1920](../../../_work/overseas/out/RB-006.mp4) ・ [軽量版 720×1280](../../../_work/overseas/out/RB-006_720p.mp4)

全76場面、144.20秒。30 fps、4,326コマです。どちらも映像は H.264、BT.709、yuv420p、音声は AAC、48 kHz、ステレオです。

[3案の比較](../../../_work/overseas/rabbit/look/candidates.png) ・ [配役とセット](../../../_work/overseas/rabbit/look/cast.png) ・ [歴代の動物](../../../_work/overseas/rabbit/look/with_pets.png) ・ [題名と概要欄](DESCRIPTION.md)

## 配役と話

主役は [B](../../../_work/overseas/rabbit/look/B_sheet.png) のピップ。大きな目と立った耳で、金網の上で戸惑う様子や、影に気づいた一瞬を見せます。友だちは [A](../../../_work/overseas/rabbit/look/A_sheet.png) のペブル。灰茶のたれ耳なので、小さな画面で顔を寄せても見分けられます。[C](../../../_work/overseas/rabbit/look/C_sheet.png) はクリーム色のたてがみがあるパフです。

前半はピップの隣に空きを残します。「完璧」と言ってから、水面にいるのが自分だと気づき、初めて空きを丸で囲みます。すみで立ち止まることや水面を眺めることは物語の演出です。行動だけで健康や孤独を判断する意味はありません。体の大きさや地域で変わる数値は出しません。別々の囲いから同居までの時間は省き、手術とゆっくりした顔合わせの両方を伝えます。

[事実の表](FACTS.md)には変更を加えていません。床と足の関係は [Rabbit.org](https://rabbit.org/health/treating-sore-hocks/)、トイレの中身は[トイレの図](https://rabbit.org/wp-content/uploads/2024/03/Your_Rabbits_Litterbox.pdf)、運動と隠れ場所、歯、暑さ、仲間については PDSA の[住まい](https://www.pdsa.org.uk/pet-help-and-advice/looking-after-your-pet/rabbits/creating-the-ideal-home-for-your-rabbits)、[歯の健康](https://www.pdsa.org.uk/pet-help-and-advice/pet-health-hub/symptoms/dental-problems-in-rabbits)、[熱中症](https://www.pdsa.org.uk/pet-help-and-advice/pet-health-hub/conditions/heatstroke-in-rabbits)、[仲間](https://www.pdsa.org.uk/pet-help-and-advice/looking-after-your-pet/rabbits/giving-your-rabbit-the-company-it-needs)も参照しました。

## 声と効果音

**Gemini 3.8 Flash TTS（gemini-3.8-flash-tts）、Orus。TTS は合計3回**です。[呼び出し記録](../../../_work/overseas/rabbit/voice/flash/calls.jsonl)には、失敗や再試行も含めて送信のたびに記録する仕組みを入れました。今回は失敗の応答も日次上限もありませんでした。書き起こしは TTS の回数に含めていません。

1. 1回目は第6話用の語の時刻合わせを設定してから [voice_batch.prefill](../voice_batch.py) に9段落478語をまとめて渡しました。語の時刻で切り分け、[段落単位の照合](../../../_work/overseas/rabbit/voice/flash/prefill.json)には **9段落中9段落が合格**しました。
2. ところが、[まとめ読み全体](../../../_work/overseas/rabbit/voice/flash/batch_00-09_4d46083_0.txt)と[最初のマスターの再照合](../../../_work/overseas/rabbit/voice/flash/first_pass/closed_asr.txt)では、第2段落の「A hutch」が「The hutch」、第7段落の「Look in」が「Looking at」などと認識されました。通して聞いたときにも言葉が明確になるよう、この2段落をそれぞれ1回録り直しました。まとめ読みからの最終採用は7段落です。台本の言いかえはありません。
3. [採用した9本](../../../_work/overseas/rabbit/voice/flash/selected.json)をつなぎ、長い無音を詰め、音の高さを保って毎分198.9語に調整しました。[最終音声](../../../_work/overseas/rabbit/voice/flash/Orus.wav)を原稿なしで[通常の書き起こし](../../../_work/overseas/rabbit/voice/flash/master_asr.txt)と[複合語の表記を指定した書き起こし](../../../_work/overseas/rabbit/voice/flash/closed_asr.txt)で照合しました。大文字小文字と句読点を除き、両方とも478語すべて順番どおり一致しました。複合語の置換もしていません。
4. PocketSphinx で調整後の声に合わせた[時刻表](timing.json)を作り、音声の SHA-256 と全語の順序を検査してから切り替えました。声の保存先を `voice/flash/` に分けたため、前回の通常版の試し録りも Lite の WAV も今回の音声に混ざりません。前回の上限の記録は `voice/lite_previous.txt` に移しました。

### Lite 版との違い

[Lite 1080版](../../../_work/overseas/out/RB-006_lite.mp4) ・ [Lite 720版](../../../_work/overseas/out/RB-006_lite_720p.mp4) ・ [元の時刻表](../../../_work/overseas/rabbit/timing_lite.json)

|項目|前回の Flash Lite|今回の Flash|
|---|---:|---:|
|長さ|144.20秒|144.20秒|
|小屋の右に空きを見せる|3.67秒|3.13秒|
|「完璧」と言う場面|94.57秒|94.67秒|
|初めて隣を丸で囲む|105.57秒|105.80秒|
|2匹が順に横になる場面|124.87秒|124.27秒|
|最短の3コマで表示する語|81語|85語|
|全体の音量|−14.1 LUFS|−14.1 LUFS|
|真のピーク|−2.1 dBTP|−1.9 dBTP|

段落ごとに同じ目標速度に合わせたため総尺は同じです。[場面ごとの比較](../../../_work/overseas/rabbit/flash_cuts.csv)では76場面中72場面の長さが変わりました。単語の表示開始は478語中454語、場面の切り替えは75か所中69か所で変わり、最大の差は1.20秒でした。配役、絵、字幕の書体と大きさはそのままで、効果音と全コマを新しい時刻で作り直しました。

作業前からあった[15本の WAV](../../../_work/overseas/rabbit/lite_backup/wav.sha256)はすべて SHA-256 が一致しています。前回のコマは空き容量に収まったため `_work/overseas/rabbit/lite_backup/frames_rb/` に移して残しました。

台本、FACTS.md、DESCRIPTION.md、voice_batch.py は変更していません。概要欄は、寸法を表示しない本編に合わせて前回の制作後に変更されていました。以前の検査が FACTS.md の定型文だけを受け付けたため、[照合コード](transcript.py)で現行の文面（09f237a）も全文照合できるようにしました。

BGM はありません。金網、着地、干し草、かじる音、紙の砂、風、遠くの犬、鼻を鳴らす音などを波形とノイズから合成しました。[効果音の時刻](../../../_work/overseas/rabbit/cues.json) ・ [圧縮前の音量](../../../_work/overseas/rabbit/sound.log)。声が出ている間だけ効果音を少し下げています。

## 台本と日本語の意味

秒はコマ単位の画面の切り替わりです。各行の番号は [FACTS.md](FACTS.md) の関連する項目です。場面の演出と動作の指示は [script.py](script.py) にあります。

|秒|英語|日本語|FACTS|
|---:|---|---|---|
|0.00|Even a plain wooden hutch,|ただの木の小屋でも、|1,2,10|
|1.57|once you set a rabbit inside,|うさぎを入れたら、|1,2|
|3.13|is already a rabbit home.|もう、うさぎの家です。|2,11|
|4.93|But watch her back feet.|でも、後ろ足を見て。|1|
|6.40|Left foot up. Right foot up.|左足、ひょい。右足、ひょい。|1|
|7.87|Standing on wire over time can hurt her feet.|長く金網に立つと、足をいためることがあります。|1|
|10.50|So slide in a solid board.|そこで、平らな板を入れて、|1|
|12.53|Roll out a soft mat.|やわらかい敷物を広げます。|1|
|13.83|Same feet. Now look how far they stretch.|同じ足が、ほら、こんなに伸びた。|1,2|
|16.17|A solid floor.|これが、板の床。|1|
|17.43|But when she tries to stand up... bonk.|でも立ち上がろうとすると、こつん。|2|
|19.90|One hop, and there's the wall.|ひと跳びで、もう壁です。|2|
|21.40|A hutch by itself is too small.|小屋だけでは狭すぎます。|2|
|23.43|So open that door into a big exercise pen.|戸を開けて、広い運動場につなげます。|2,3|
|26.47|Try standing up again. All the way!|もう一度、立ってみて。ぐんと上まで！|2|
|28.53|Now she can hop, stretch out and run.|跳ねて、体を伸ばして、走れます。|2|
|31.27|Did she just twist in midair?|今、空中でひねった？|2|
|32.87|That's room to run.|これなら走れるね。|2,3|
|34.20|Wait. Is she eating the fence?|待って。柵を食べてるの？|4|
|36.23|Her teeth keep growing her whole life.|歯は一生伸び続けます。|4|
|38.33|So give her a pile of grass hay|そこで、牧草の干し草をひと山。|5|
|40.10|about as big as she is, every day.|毎日、体と同じくらいの大きさです。|5|
|42.20|Keep it topped up so she never runs out.|いつでも食べられるように補充します。|5|
|44.67|Watch that little jaw move from side to side.|小さなあごが横に動くところを見て。|4|
|47.53|Chewing hay helps wear those teeth down.|干し草をかむと歯がすり減ります。|4|
|49.90|Hay, all day.|干し草は、一日中。|5|
|51.27|Hang on. What are those little dots?|ちょっと待って。この小さな点々は？|6|
|53.23|Oh. She's been here. And here. And here.|あら。ここにも、ここにも、ここにも来たね。|6|
|55.63|Rabbits can learn to use a litter box.|うさぎはトイレを覚えられます。|6|
|57.83|Put paper litter in the bottom.|底に紙の砂を入れて、|6|
|59.50|Add fresh hay on top.|その上に新しい干し草を。|6|
|60.97|Now she can snack while she goes.|これなら用を足しながら食べられます。|6|
|62.93|Same little dots. Same corner.|同じ点々が、同じすみに。|6|
|64.87|The litter box.|これがトイレ箱。|6|
|65.93|But a shadow sweeps across the grass.|でも、芝の上を影が横切ります。|8|
|68.20|She freezes. Where can she hide?|ぴたり。どこに隠れられる？|8|
|70.33|Rabbits are prey animals. They need somewhere to hide.|うさぎはねらわれる側。隠れ場所が必要です。|8|
|73.40|So give her a hideout with at least two exits.|そこで、出口がふたつ以上ある隠れ家を。|9|
|75.97|Here comes that shadow again.|また、あの影が来た。|8,9|
|77.50|In she goes.|入りました。|9|
|78.30|And out pops a nose at the other end.|反対側から、お鼻がぴょこん。|9|
|80.37|Two doors.|ふたつの出入口。|9|
|81.30|But on a hot summer afternoon,|でも、夏の暑い午後。|10|
|82.83|she stretches out flat in the sun.|日なたでぺたんと伸びています。|10|
|84.50|Rabbits can get heatstroke.|うさぎは熱中症になることがあります。|10|
|86.00|In this heat, she's safest in a cool room.|この暑さなら、涼しい部屋がいちばん安全。|10|
|88.40|Let's move the whole pen away from that sunny window.|日が差す窓から、囲いごと離しましょう。|10|
|91.20|Same afternoon. Now she's washing her face.|同じ午後。今度は顔を洗っています。|10|
|93.57|Indoors.|家の中です。|10|
|94.67|There. Perfect.|よし、完璧。|1,2,5,6,9,10|
|96.03|So why is she sitting so still in the corner?|じゃあ、どうしてすみでじっとしているの？|11|
|99.03|Look in her water bowl.|水の器をのぞいてみて。|11|
|100.00|That little face looking back? It's hers.|見返してる小さな顔。自分の顔です。|11|
|101.97|Rewind. Back through the garden.|巻き戻そう。庭を通って、|11|
|104.03|All the way back to that wooden hutch.|最初の木の小屋まで。|11|
|105.80|How many rabbits have you seen?|うさぎは何匹いた？|11|
|107.13|One. Every single time.|一匹。ずっと、そうでした。|11|
|108.90|Rabbits are social. She could use a rabbit friend.|うさぎは仲間と暮らします。うさぎの友だちがいるといいね。|11|
|111.53|But don't just put them together.|でも、いきなり一緒にはしません。|12|
|112.87|She's spayed. He's neutered.|彼女は不妊手術、彼は去勢手術をすませました。|11,12|
|114.57|Introduce them slowly. Here they are in separate pens.|少しずつ会わせます。今はそれぞれの囲いにいます。|12|
|117.53|Once they've bonded, they can share a home.|仲よくなったら、一緒に暮らせます。|11,12|
|119.80|Same corner. This time, when she looks up,|同じすみで、今度は顔を上げると、|11|
|122.13|he washes her forehead.|彼がおでこをきれいにしてくれます。|11|
|123.37|She gets his ear.|お返しに、彼のお耳を。|11|
|124.27|Down she goes. Down he goes.|彼女がごろん。彼もごろん。|11|
|126.27|A friend.|友だちです。|11|
|126.97|Even the perfect room was only half the picture.|完璧な部屋でも、絵はまだ半分でした。|11|
|129.63|Have a rabbit? Check these things today.|もう飼っているなら、今日確かめてみて。|1,2,5,9|
|131.50|A flat, solid floor with something soft on top?|床は平らな板で、上にやわらかいものがある？|1|
|134.00|Room to stand up and run?|立って走れる広さは？|2|
|135.50|Unlimited grass hay?|干し草は食べ放題？|5|
|136.80|A hideout with two exits?|出口がふたつある隠れ家は？|9|
|138.13|Adding a friend? Get both rabbits fixed first.|仲間を迎える？ まずは両方の手術を。|11,12|
|140.67|Take introductions slowly.|会わせるのは少しずつ。|12|
|142.30|And to think, it all started with...|そういえば、すべての始まりは…|2|

## 前回から引き継いだ作画

- 冒頭は3.13秒で小屋とうさぎがそろいます。小屋の中に入ったあと、屋根を手前で切り、耳の先まで見せています。金網の場面は足が上がる瞬間と、同じ足が敷物の上で伸びる瞬間を対にしました。戸が開くところでは、囲いのつなぎ目の手前側を省略しました。
- 走る場面で足元の花と白い字幕が近づいていました。走る、木枠をかじる、あごの動き、箱を置く場面で、手前まで来ていた花や草をよけました。かじる様子は途中で上から見せます。室内は敷物の縁や房、花の模様を映し、庭は手前の花の種類、草の数、位置が場面ごとに変わります。
- 水面の顔はピップと同じモデルを使った演出です。水の器を字幕から離しました。ふたりの寝姿を見せるカットでは、顔が隠れないよう器を画面から省きました。仕切りの位置に毛先やひげまで含めたモデルの一部がかかっていたので、ふたりを離して撮り直す構図にしました。
- 黒い面の検査は[第5話の処理](../catshelter/surface_check.py)を今回の作業フォルダに切り替えて使っています。板の法線方向の差で輪郭を判別し、[第4話のコード](../birdhouse/wood.cpp)で見える面を再投影します。部品の境界、手前の物、文字などを除き、RGB全成分が55以下で8方向に32画素以上つながる部分を調べます。検査はPNG保存前です。

- トイレ箱の縁と足の高さを合わせ、紙の砂の上に干し草が載るようにしました。庭の出だしと暑い午後に日差しを足し、室内では前景に敷物の端が来るようにしました。低い天井での「こつん」は耳を折り、短い線で見せました。
- 最初の書き出しでは最後の2匹が伏せているようにも見えました。背骨を軸に体を転がし、首の傾きを少し戻して、前足が寄り合うようにしました。ピップの後にペブルが横になります。今回はこの動きを124.27秒から129.63秒の直前までの3場面で使っています。

## 完成版で確かめたこと

動画から音を取り出し、FFmpeg の ebur128 で測りました。ffprobe で映像、音声、ファイル全体の長さが一致することを確認しました。

|動画|バイト数|映像と音声|全体の音量|真のピーク|
|---|---:|---:|---:|---:|
|[1080版](../../../_work/overseas/rabbit/RB-006_probe.json)|81,352,392|144.20秒|[−14.1 LUFS](../../../_work/overseas/rabbit/RB-006_levels.txt)|−1.9 dBTP|
|[720版](../../../_work/overseas/rabbit/RB-006_720p_probe.json)|36,173,427|144.20秒|[−14.1 LUFS](../../../_work/overseas/rabbit/RB-006_720p_levels.txt)|−1.9 dBTP|

- [1080版](../../../_work/overseas/rabbit/RB-006_pts.txt)と[720版](../../../_work/overseas/rabbit/RB-006_720p_pts.txt)の表示時刻はともに1/30秒間隔で、重複と欠けはありません。圧縮前と比べた1秒ごとの左右の相関係数は[1080版](../../../_work/overseas/rabbit/RB-006_audio.txt)、[720版](../../../_work/overseas/rabbit/RB-006_720p_audio.txt)とも最小0.99834です。最後の0.20秒は無音のため振幅を調べました。
- [字幕](../../../_work/overseas/rabbit/text.json)は全478語を時刻順に確認しました。白の1語字幕、白の見出し、黄色の名前は Figtree 900。名前7つはすべて85 pxです。全4,326コマ、延べ4,970個の文字枠で、画面外へのはみ出し、頭やほかの文字、検査対象の小物との重なりは0件です。
- [黒い面](../../../_work/overseas/rabbit/surfaces.csv)は4,326コマ中0コマ。板の検査領域は延べ6,195,287,990画素です。暗い画素は[179番のコマで1画素](../../../_work/overseas/rabbit/pixel_179_181_1024.png)だけありました。拡大して、金網と板の境目の輪郭だと確認しました。32画素以上つながった黒い面はありません。[全コマの集計](../../../_work/overseas/rabbit/verification.json)で、延べ4,256匹の頭の枠が画面内に収まっています。
- [立体の検査](../../../_work/overseas/rabbit/geometry.json)では全コマの姿勢を再現して、保存時の頭の位置と照合しました。床、敷物、小屋、囲い、トイレ箱、隠れ家のアーチ、2匹の間の仕切りを場面に応じて調べ、突き抜けは0件です。2,471コマを保存したところで描画が中断したため、残り1,855コマを `--resume` で描きました。冒頭・あご・窓・仕切り・寝姿・末尾から[8コマを再描画](../../../_work/overseas/rabbit/repeatability.txt)し、画素と検査記録が保存したものに一致しました。

### 1秒ごとの見直し

1080版を読み戻し、0秒から144秒まで145枚を目で確認しました。字幕と顔や小物の位置、画面の下の余白、うさぎの大きさ、体と床や壁の境目、声の時刻と動きの対応を見ました。最長の場面は92コマ、約3.07秒です。1秒の間に起きる動きも[足と跳躍](../../../_work/overseas/rabbit/flash_sync1.jpg)、[影と出入口](../../../_work/overseas/rabbit/flash_sync2.jpg)、[水面](../../../_work/overseas/rabbit/flash_sync3.jpg)、[巻き戻しと対面](../../../_work/overseas/rabbit/flash_sync4.jpg)、[寝返り](../../../_work/overseas/rabbit/flash_sync5.jpg)の画像で追加確認しました。差し替えが必要な箇所はありませんでした。

|秒と一覧|確認したところ|
|---|---|
|[0〜19秒](../../../_work/overseas/out/rb_final_sheet_01.jpg)|小屋の右に空きがあります。金網から敷物に替わると、上げていた後ろ足が伸びます。|
|[20〜39秒](../../../_work/overseas/out/rb_final_sheet_02.jpg)|戸を開けてから、さっきと同じ立ち上がりを見せます。跳んで体をひねった後に引き、走れる広さを見せます。|
|[40〜59秒](../../../_work/overseas/out/rb_final_sheet_03.jpg)|干し草の量を体と比べ、かむ口元に寄ります。点々を上から追った後で青い箱が出ます。|
|[60〜79秒](../../../_work/overseas/out/rb_final_sheet_04.jpg)|箱のすみに点々が集まります。同じ影が通ると、今度は左の口から入って右の口から顔を出します。|
|[80〜99秒](../../../_work/overseas/out/rb_final_sheet_05.jpg)|耳の赤み、窓からの移動、顔を洗う動作を確認しました。「完璧」の後で、水の器に視線が移ります。99.73秒の「bowl」でも字幕は器の下に収まっています。|
|[100〜119秒](../../../_work/overseas/out/rb_final_sheet_06.jpg)|水に映るのはピップ自身です。巻き戻した後の105.80秒で初めて隣を丸で囲みます。最初の対面では仕切りが2枚あります。|
|[120〜139秒](../../../_work/overseas/out/rb_final_sheet_07.jpg)|時間を置いて同じ部屋に戻り、互いに毛づくろいをします。2回の「Down」で1匹ずつ横になります。126.65秒の「A FRIEND」も寝顔から離れています。|
|[140〜144秒](../../../_work/overseas/out/rb_final_sheet_08.jpg)|ゆっくり会わせる話を別々の囲いで締め、「with...」で最初の庭の小屋に戻ります。|

[冒頭33枚](../../../_work/overseas/out/rb_opening_sheet.jpg)と[ループ25枚](../../../_work/overseas/out/rb_loop_sheet.jpg)は0.25秒ごとの最寄りのコマです。[伏線12枚](../../../_work/overseas/out/rb_alone_sheet.jpg)には小屋、運動場、トイレ箱、室内で隣が空いている絵を入れました。[横顔・寝姿・上からの顔24枚](../../../_work/overseas/out/rb_side_sheet.jpg)では、横向きでも手前の目と光が見えること、目を閉じた寝顔で輪郭が崩れないことを見ました。[抽出したコマの番号](../../../_work/overseas/rabbit/review.json)

## まだ気になるところ

- 1語の最短表示は3コマです。85語は0.10秒で切り替わるので、字幕だけで追うと速いです。声の確認には原稿なしの自動書き起こしを使いました。人の耳で発音や抑揚を評価していません。
- 囲いの広さと隣の空きを見せる引きでは、ピップが小さくなります。囲いの手前側は見やすいように省きました。水面の顔や日差しは簡略化しています。
- 立体の検査は各コマで指定した面とモデルの頂点を調べます。コマとコマの間、干し草の1本ずつや毛づくろいで触れるひげ同士までは判定していません。全編を検査した配役は主役B、友だちAです。

## 再開と別案での描き直し

リポジトリの先頭から実行します。収録済みの音声と時刻表を使うので、再描画にAPIキーは要りません。

```bash
cd shorts/overseas/rabbit
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_THREAD_LIMIT=1
export TMPDIR="$PWD/../../../_work/overseas/rabbit"
python progress.py
python transcript.py
python sound.py
python film.py --resume --jobs 4
python geometry.py
python verify.py
python delivery.py --resume
python review.py
```

- コマは `_work/overseas/frames_rb/` にPNGとJSONの組で保存します。処理が止まったときは、同じコマンドをもう一度実行します。保存が完了していない組は描き直します。圧縮済みの6秒区間も再利用します。描画と並行して圧縮する場合は別の端末から `python delivery.py --resume --wait --cache-only` を使えます。最後に通常の `python delivery.py --resume` で新しくなった区間を反映します。
- 一部分を変えるときは描画だけ `--resume` を外します。例は `python film.py --scenes jaw`、または `python film.py --from 44.666667 --to 47.533333` です。続いて検査、圧縮、一覧の再作成まで実行します。
- 配役は [bunny.py](bunny.py) の `RABBIT_STYLE` と `FRIEND_STYLE` に A、B、C の別々の値を入れます。今のコマ、`rabbit/delivery`、`rabbit/look`、完成動画と一覧は先に別名で保存します。現在のコマと音声や配役が違う場合、誤って混ぜないよう描画前に停止します。`python studies.py` で比較表を作り、`python film.py --preview` と `python inspect_rb.py 0 76 3` で構図を確認してから上の手順で出力します。Aの耳の幅とCのたてがみには特に注意してください。
- 声の再構成は `python record.py --master` です。第3話の作業フォルダ内の PocketSphinx を使います。新しいマスターは仮の時刻表とともに `voice/flash/` に保存します。書き起こしと照合できたら `python transcript.py --install` で時刻表を反映します。新規の収録と `--verify`、`--closed` による再書き起こしには GEMINI_API_KEY が必要です。再認識で表記が変わる場合があるので、採用時の書き起こしは別名で保存します。
