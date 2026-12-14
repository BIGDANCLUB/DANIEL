# BH-004　ただの木箱から、コガラの巣箱へ

[1080版](../../../_work/overseas/out/BH-004.mp4) ・ [720版](../../../_work/overseas/out/BH-004_720p.mp4) ・ [題名と概要欄](DESCRIPTION.md) ・ [事実の表](FACTS.md)

## 仕上がり

|版|画面|ファイル容量|映像・音声|音量|真のピーク|
|---|---|---:|---:|---:|---:|
|[本番](../../../_work/overseas/out/BH-004.mp4)|1080 × 1920|62,412,825 バイト|125.200 秒|−14.0 LUFS|−2.3 dBTP|
|[720版](../../../_work/overseas/out/BH-004_720p.mp4)|720 × 1280|27,402,597 バイト|125.200 秒|−14.0 LUFS|−2.3 dBTP|

両方とも H.264、BT.709、yuv420p、30 fps、AAC 48 kHz ステレオです。ffprobe で各版の全3,756コマの表示時刻に抜け・重複がないこと、音声と映像と全体の長さが一致することを確認しました。音量は最終ファイルを ebur128 で測りました。圧縮前後の音の1秒単位の相関は左右とも最小0.9986以上です。無音の末尾0.2秒は相関を計算せず、復号後も無音であることを別に確認しました。

- [1080版の仕様](../../../_work/overseas/birdhouse/BH-004_probe.json) と [音量](../../../_work/overseas/birdhouse/BH-004_levels.txt) ／ [720版の仕様](../../../_work/overseas/birdhouse/BH-004_720p_probe.json) と [音量](../../../_work/overseas/birdhouse/BH-004_720p_levels.txt)
- [全コマの文字検査](../../../_work/overseas/birdhouse/text.json) では、表示語の順序違い、文字のはみ出し、文字同士と顔の重なりは0件でした。文字が最も大きくなる範囲と、頭の3D頂点を画面に投影した範囲を比較しています。最短3コマの語は71語です。
- [一覧と書き起こしの検査結果](../../../_work/overseas/birdhouse/review.json) を保存しました。最終の差し替え後に両版を再検査し、完成動画から一覧を作り直して修正区間を見直しました。初版の検査では、全編から選んだ30コマを当時のコードで再生成し、保存したPNGと全画素が一致しました。

## 絵と話の方針

[A・B・C の比較](../../../_work/overseas/birdhouse/look/candidates.png)から、A「まんまる」を採用しました。[コーギーとハムスターの隣](../../../_work/overseas/birdhouse/look/with_pets.png)でも、目の光が3つ、赤いほお、濃い輪郭、二段階の陰影がそろいます。[仲間と巣箱](../../../_work/overseas/birdhouse/look/cast.png)も同じ3Dモデルです。

- 追加指示に合わせ、3案とオスのイエスズメの黒いのどを作り直しました。丸い部品を外し、顔と胸を作る面の色を切り替え、くちばしの付け根から下に広がって羽先が少しぎざぎざになる形にしました。全6枚を見直し、黒い玉に見えるふくらみがないことを確認してから、空の `stage1b.flag` を置きました。
- 直した穴の直径は最初の約54％です。これは絵で大小を見分けるための比です。実際に伝える寸法は、コガラ用の直径 1 1/8 in と敵よけの幅約 3 ft に限定しました。コガラの羽は通過時にたたみ、イエスズメは頭が入ったところで肩が止まります。
- 参考とそろえたのは、木に掛けた箱から始め、困る、手を入れる、同じ条件でもう一度試す、部品の名前を言う、という流れです。一度「完璧」と思わせたあと、夜の訪問者、ポールと敵よけ、最初からあった棒の意味へ進みます。
- 英語は書き下ろしました。冒頭の動作を短くして、木に掛ける様子は絵で伝えます。こけを家具、棒を特等席と呼びます。山場には冒頭のイエスズメが戻り、赤丸を出すのはこの場面が最初です。午後の日差しを避けることと掃除用の横板を追加しました。屋根は青緑、道具も青緑で、太陽に顔はありません。
- 作業と巣の使用中を分けました。掃除は巣立ち後、ポールへの移動と棒を外す作業は冬です。最後の注意の直後に「Funny how...」と言いかけ、入口を開ける前の箱に戻ります。傷つく鳥や卵、捕まえる場面は描いていません。

## 参考字幕との照合

[台本](script.py)の `compare()` は、提供された [英語の自動字幕](../../../_work/overseas/ref5/v.en.vtt) のタイムタグ付きの行から発話を一度ずつ拾います。数値と単位を英単語に展開し、小文字にして句読点を外し、両方をそれぞれ一続きにして5語ずつずらしながら照合します。行またぎも対象です。共通したのは寸法の **one and one eighth inches** だけでした。依頼書で除外されている寸法を除くと、5語以上一致する箇所はありません。参考映像本編は入手していません。

## 声と音

第1話と同じ Gemini TTS の Orus で、8段落を収録しました。第1段落の初回は書き起こしが eighths になったため、単数の eighth と一致した2回目を使いました。温度の読みは a hundred と one hundred の揺れがあったので、米語の one hundred seven にそろえて録り直しました。温度には「約」を付けています。温度は通常の単語字幕だけで伝え、数字の見出しにはしていません。

[全編の書き起こし](../../../_work/overseas/birdhouse/voice/master_asr.txt) と、[数もすべて英単語にした再確認](../../../_work/overseas/birdhouse/voice/literal_asr.txt) は、どちらも原稿を渡さずに作成しました。後者は大文字と句読点をそろえ、ハイフンを単語の区切りにすると全415語が順番どおり一致しました。PocketSphinx はこの確認とは別に、[各語の時刻](timing.json)を求めるために使いました。全体は125.2秒、毎分約199語です。

BGM はありません。[効果音の時刻](../../../_work/overseas/birdhouse/cues.json)に合わせて、ドリル、のこぎり、木をたたく音、羽ばたき、雨、夜の虫、短い鳥の声を合成しました。鳥の録音は使っていません。

## 台本の全文と日本語の意味

時刻は画面の切り替わりです。番号は FACTS.md の行に対応します。

|秒|英語|日本語|番号|
|---:|---|---|---|
|0.00|Even a plain wooden box, once you drill an entrance,|ただの木箱でも、入口を開ければ|1,13,19|
|3.00|is already a birdhouse.|もう立派な巣箱です。|10,13|
|4.47|But our two black-capped chickadees barely get settled|ところが、アメリカコガラのふたりが落ち着くひまもなく、|15,17|
|7.03|before a house sparrow drops by.|イエスズメがやってきます。|3,14|
|8.67|In he goes.|中へずいっ。|2,3|
|9.47|Out goes their furniture!|ふたりの家具は外へぽいっ。|3,17|
|10.60|So shrink that opening to one and one-eighth inches across.|そこで入口の直径を1と8分の1インチに。|1|
|14.07|She tucks her wings and slips in.|彼女は羽をたためばすんなり通れます。|2|
|15.80|His head fits. His shoulders? Nope.|彼は頭だけ。肩は？ 無理でした。|2|
|18.33|That's the right door.|これがちょうどいい入口。|1,2|
|19.23|But a gust sends rain through the entrance.|ところが風が雨を入口に吹き込みます。|4,5|
|21.70|Look at that puddle. Where can it go?|あの水たまり、どこに流れるの？|4|
|23.33|So give the floor a few little openings.|床に小さな穴をいくつか開けます。|4|
|25.73|Same storm. Now the puddle disappears.|同じ嵐でも水たまりは消えました。|4|
|27.90|Those are drain holes.|これが水抜き穴。|4|
|29.27|Still getting splashed? Tilt the roof and slide it forward.|まだ吹き込む？ 屋根を傾けて前に出します。|5|
|32.27|See the drops miss the opening?|しずくが入口をそれていますね。|5|
|33.80|That's the roof overhang.|これがひさしです。|5|
|35.30|Now for moss and soft fur.|さて、こけと柔らかい毛を用意して。|17|
|37.30|Usually six to eight eggs. She keeps them warm.|卵はふつう6〜8個。彼女が温めます。|16|
|40.00|But in the afternoon sun, the box gets hotter than the air outside.|でも午後の日差しで箱の中は外気より暑くなります。|7|
|43.87|Above roughly one hundred seven degrees Fahrenheit, chicks can die.|およそ華氏107度を超えると、ひなの命にかかわります。|7|
|47.57|So open gaps near the tops of the side walls.|そこで側面の上のほうにすき間を作ります。|6|
|50.23|Face the entrance away from that afternoon glare.|入口を午後の日差しからそらします。|8|
|52.60|Same sun. More shade. Warm air can escape up here.|同じ太陽でも日陰が増え、熱い空気がここから抜けます。|6,8|
|56.10|Those are air vents.|これが通気口。|6|
|57.03|The youngsters fly away. The old nest stays.|子どもたちは飛び立ち、古い巣が残ります。|9|
|59.63|Try squeezing your hand through there.|あの穴に手を入れられますか。|9,18|
|61.20|So hinge one side.|横板にちょうつがいを付けます。|9|
|62.37|Now your whole hand fits. Goodbye, old nest.|今度は手がすっぽり。古巣にさよなら。|9|
|64.70|That's the clean-out door.|これが掃除用の扉です。|9|
|65.87|There. Perfect.|さあ、完璧。|9,12|
|67.20|Fresh eggs next spring.|次の春、また卵が。|16|
|68.67|But after dark, look who's climbing that tree.|でも夜になると、木を登ってくるのは誰でしょう。|12|
|70.77|A raccoon, right on top of our birdhouse.|巣箱の真上にアライグマ。|12|
|72.90|One paw reaches inside.|前足が中へ。|12|
|74.37|She darts out.|彼女は飛び出します。|12|
|75.13|At dawn, there's nothing left in the nest.|夜明けには巣の中は空っぽ。|12|
|77.30|So take the box down.|そこで箱を下ろします。|10,18|
|79.00|Mount it on a metal pole, well clear of branches.|枝から十分離した金属のポールに取り付けます。|10|
|81.53|Add a cone about three feet across.|直径約3フィートの円すいを付けます。|11|
|83.60|Up he comes. Try getting a grip under that!|また登ってきました。あの下じゃつかみにくい！|11,12|
|85.87|Much harder now.|登るのがずっと難しくなりました。|11|
|86.93|That's the baffle.|これが敵よけです。|11|
|88.27|Another clutch. She settles in.|次の卵を彼女が温めます。|16|
|90.10|After about twelve days, breakfast gets noisy.|約12日後、にぎやかな朝ごはんが始まります。|16|
|92.83|But guess who's back for breakfast.|でも、朝ごはんの時間にまた来たのは？|14|
|94.20|Our sparrow. Still too big. Still a problem.|あのスズメ。まだ大きすぎるのに、まだ困りものです。|2,14|
|96.70|He can block the exit and peck at her from outside.|外から出口をふさいで彼女をつつけます。|14|
|99.23|What's holding him up? That tiny perch!|彼の足を支えているのは？ あの小さな止まり木！|13,14|
|101.53|Rewind. Watch her feet this time.|巻き戻して、今度は彼女の足を見て。|13,15|
|103.53|Straight to the rim. She skipped the perch every time.|ふちにまっすぐ。毎回、棒には目もくれません。|15|
|106.33|Just like she grips a natural tree cavity.|自然の木の穴につかまるのと同じです。|15|
|108.57|So once the box is vacant, off it comes.|そこで箱が空になったら、切り落とします。|13,18|
|111.23|He tries again. No foothold here. Off he flies.|また挑戦。ここには足場がない。飛び去りました。|13,14|
|114.27|That's the trick. No perch.|コツは止まり木なし。|13,15|
|116.00|We'd built the bully a front row seat.|わざわざいじめっ子に特等席を作っていたんです。|14|
|118.23|Check yours today. Spot a perch?|今日、自分の巣箱も見てみて。棒がありますか？|13,18|
|120.03|Before nesting season, remove it and plug the little hole.|巣作りの季節の前に外し、小さな穴をふさぎます。|13,18|
|122.87|Never disturb an active nest.|使っている巣は決して邪魔しないで。|18|
|124.30|Funny how...|不思議ですよね、だって…|19|

## 描き直すとき

リポジトリの先頭から実行します。保存済みの音声と時刻表を使う場合、Gemini への接続は不要です。Python、NumPy、Pillow、g++、OpenMP、FFmpeg、ffprobe を使います。

```bash
cd shorts/overseas/birdhouse
export OPENBLAS_NUM_THREADS=1 OMP_THREAD_LIMIT=1 PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/../../../_work/overseas/birdhouse"
python sound_bh.py
python film_bh.py --jobs 4 --resume
python clearance.py
python delivery.py --resume
python review_bh.py
```

- コマと各コマの文字の記録は `_work/overseas/frames_bh/` にあります。途中からは同じコマンドで再開できます。圧縮は6秒単位です。描画と並行する場合は `python delivery.py --resume --wait --cache-only` でそろった区間から圧縮し、最後に上の delivery と review を実行します。
- 一部だけ直す例は `python film_bh.py --from 14 --to 18.4` です。シーン名で指定する場合は `python film_bh.py --scenes pass stuck` です。描き直すときは描画コマンドの `--resume` を外します。続けて検査、圧縮、一覧作成を再実行します。
- 別案に切り替えるときは、今の `frames_bh` と `birdhouse/delivery`、完成動画と一覧を未使用の別名で保管します。[birds.py](birds.py) の `BIRD_STYLE` だけを B または C に変え、上の手順を実行します。比較用の絵は `python studies.py` で更新できます。別案では頭や羽の房の大きさが違うので、ふちや文字との距離をもう一度見てください。スタイルまたは音声が保存時と異なると、旧コマの流用を止めます。
- 声の作り直しは `python record_bh.py --master` で保存テイクから組み、`python record_bh.py --verify` と `python -c 'import record_bh; record_bh.precise_asr()'` で再確認します。PocketSphinx は既存の `_work/overseas/fort/lib` を参照できます。新しい収録と書き起こしには GEMINI_API_KEY が必要です。

## 画面と動きの検査

- [入口の検査](../../../_work/overseas/birdhouse/clearance.json) は、実際に羽をたたんだ3Dモデルの頂点を使っています。14秒台のコガラは最も太い所が入口直径の約98％で、尾も通ります。イエスズメは大きな入口では通る太さで、小さな入口ではくちばしと頭が入っても、穴の半径を超える部分は板の外に残ります。山場の2羽は、頭の奥行きの範囲が重ならないことを全76コマで調べました。
- 検査中に、最初の大きな穴から顔だけが浮いて見える所を直しました。体と足も描き、次の鳥が飛び込むのを見せます。通気の矢印の先を穴に合わせました。次の抱卵の始まりで、SPRING と頭の範囲が重なる9コマがあったため、降り始めを低くして羽ばたきを加えました。止まり木を外した後、スズメが棒に立つ絵をもう一度見せる所には REPLAY と入れました。
- 描画が一度中断しました。保存の終わった732コマを残し、残り3,024コマから再開しました。その後の修正は場面ごとに差し替えました。途中の検査では冒頭からポールまで13コマを再生成し、保存PNGと全画素が一致しました。
- Figtree 900 の白い字幕は1語ずつです。語の開始時刻が近い所は、前後に少しずらして最低3コマを確保しました。白い見出しと黄色の部品名は基準85 pxで、部品名の横幅は同じ倍率です。1場面は最長3.87秒で、途中で角度が変わる場面もあります。

### 確認範囲と気になる点

- 断面は雨や空気がどこを通るかを見るための略図です。寸法を記した2か所以外は工作図の縮尺ではありません。鳥の羽、こけ、雨粒などの全組み合わせに対して連続衝突判定をしたわけではありません。飛び込みや飛び去りでは意図的に鳥が画面端を通ります。
- ひなは口がよく見える手前の3羽で表しています。表示する卵は7個です。全卵の経過や、巣の中で何が起きたかを個別に描く演出は避けました。
- 3コマの語は0.1秒です。音声なしでは短く感じる箇所があります。声は原稿なしの書き起こしと音量測定で確認しました。人の耳による発音や声質の評価はしていません。全編を出力したのはA案です。

## 完成映像の見直し

1080版を復号し、0〜125秒の126枚を1秒ごとに見ました。英語の内容と絵の進み方、文字、顔、羽や足の位置を見比べました。

|確認画像|見た所|
|---|---|
|[0〜19秒](../../../_work/overseas/out/bh_final_sheet_01.jpg)|穴が開く前から棒があります。つがい、棒に乗るスズメ、こけの散る場面を経て、同じ断面で2羽の通り方を見比べられます。|
|[20〜39秒](../../../_work/overseas/out/bh_final_sheet_02.jpg)|入口からの雨、断面の水位、床の裏、流れ出す水、ひさしの手前に落ちるしずくを見ました。巣に卵が7個見えてからメスが伏せます。|
|[40〜59秒](../../../_work/overseas/out/bh_final_sheet_03.jpg)|暑さを橙の矢印で、空気の逃げ道を青で示しました。入口が日差しからそれます。若鳥が飛び去ってから古い巣を映します。|
|[60〜79秒](../../../_work/overseas/out/bh_final_sheet_04.jpg)|手袋と入口を比べ、開いた横から古巣を取り出します。次の春の卵、夜の幹、屋根と前足、朝の空の巣の順です。|
|[80〜99秒](../../../_work/overseas/out/bh_final_sheet_05.jpg)|ポールから枝を離し、円すいの幅を表示します。再び抱卵してひなが口を開けます。戻ったスズメの肩が止まり、外からつつこうとすると親鳥が先に下がります。|
|[100〜119秒](../../../_work/overseas/out/bh_final_sheet_06.jpg)|棒の赤丸、最初の箱、スズメの足、ふちに立つコガラ、自然の穴、冬ののこぎり、翌春の空振りを見ました。回想と現在を分けました。|
|[120〜125秒](../../../_work/overseas/out/bh_final_sheet_07.jpg)|小穴に栓をして、使っている巣には触れない注意に移り、冒頭の木箱へ戻ります。|

[冒頭33枚](../../../_work/overseas/out/bh_opening_sheet.jpg) と [ループ25枚](../../../_work/overseas/out/bh_loop_sheet.jpg) は0.25秒ごとに最も近いコマを使いました。[止まり木18枚](../../../_work/overseas/out/bh_perch_sheet.jpg) は初めの木箱から赤丸までの抜粋です。一覧の時刻と場面名は確認用の余白に置いています。

最初の書き出し後、コガラの旋回、入口下の棒と字幕の間隔、巣立ちの高さ、屋根でのアライグマの足の位置、断面から見える前足、親鳥が飛び出す方向を調整しました。この6場面313コマを差し替えています。回想の最後で REPLAY の検査範囲が頭にかかった6コマは、見出しを上に移して解消しました。

## BH-004 修正版　ひなと巣箱の面

[前後を並べた拡大図](../../../_work/overseas/out/bh_fix_sheet.jpg) は [初版1080](../../../_work/overseas/out/BH-004_v1.mp4) と修正版1080の同じコマを同じ範囲で切り出したものです。[初版720](../../../_work/overseas/out/BH-004_v1_720p.mp4) も保存しています。

### 差し替えた絵

- ひなの出番は HATCH の2703〜2784と SAFE の3686〜3728の計125コマです。[birds.py](birds.py) で灰茶の産毛、淡い墨色の帽子、白いほお、小さな灰色ののど模様を付けました。大きな丸い目には親Aと同じ光の点が入ります。短く先が細い濃灰のくちばしを上下に分け、口角に淡黄のふちを付けました。口を開けると桃色の内側が見えます。
- 木の面を覆っていたのは輪郭線の色 `#211a29` です。浅い角度から見ると、同じ板の隣接画素でも奥行きの差が輪郭判定のしきい値を超え、面全体に線が引かれました。[wood_bh.py](wood_bh.py) では、同じ木材で面の向きが一致する場合に、隣の点が板の面からどれだけ離れているかを調べます。同じ面の中では線を引かず、実際の段差と外周には線を残しました。光源と影色はそのままです。共通の描画コードは変更せず、この動画用にビルドしています。

### 巣箱の黒塗り検査

[wood_audit.py](wood_audit.py) と [wood.cpp](wood.cpp) で修正前後の各3,756枚の1080版PNGを検査しました。各時刻の3Dモデルを同じカメラで投影し、手前に見える板、切り口、塗装した屋根の面を特定しました。入口や通気口の中、屋根下の暗い隙間、鳥や道具などの手前の物体、板の境界約3画素、字幕の範囲を除きました。ひながいるコマでは、修正後の形で見える範囲を計算し直しました。

RGBの各値がすべて55以下の画素を数え、対象面の画素数で割っています。木目や留め具に沿った輪郭の小さな点を区別するため、斜めを含む8方向で32画素以上つながる部分を黒塗りとしました。これで箱が回るときの細長い側面も検出できます。[修正前の全コマ](../../../_work/overseas/birdhouse/fix/before.csv) と [修正後の全コマ](../../../_work/overseas/birdhouse/fix/after.csv) に、点を含む比率 `raw_ratio` と、黒塗りだけの比率 `fill_ratio` を併記しました。

修正前の該当番号は次のとおりです。PNGと同じ0始まりで、範囲は両端を含みます。最大割合は場面内の1コマで最も大きい黒塗りの比率です。

|場面|修正前の該当コマ番号|コマ数|最大割合|
|---|---|---:|---:|
|SHRINK|318–421|104|4.18%|
|RAIN|577–650|74|4.79%|
|EXTEND|878–967|90|10.60%|
|NEST|1059–1074|16|11.59%|
|EGGS|1147–1160、1165–1176|26|9.54%|
|SUN|1285–1315|31|3.25%|
|HOT|1397–1426|30|3.38%|
|TURN|1561–1577|17|0.64%|
|VENTING|1655–1682|28|3.13%|
|SPRING|2016–2027|12|13.80%|
|NIGHT|2106–2122|17|5.95%|
|DAWN|2254–2270|17|13.35%|
|AGAIN|2667–2676、2679–2687|19|9.64%|
|HATCH|2732–2745、2749–2762|28|7.95%|
|SAFE|3701–3708、3710–3716|15|9.10%|

**黒塗りは修正前524コマ、修正後0コマです。** 検査した板の面で、黒塗りの画素は修正前14,935,507画素（全体の0.519％）、修正後は2,878,699,318画素中0画素でした。輪郭の小さな点を含めると、修正後にも121,006画素（0.0042％）の暗い画素があります。修正前と同じ判定で全コマの黒塗りの割合が0になったことを確認しました。

ひなと黒塗りの両方がある43コマを一度ずつ数え、差し替えは計606コマです。残り3,150枚は元のPNGのSHA-256と更新時刻が一致しました。全3,756コマで字幕、見出し、寸法表示の内容と位置のデータが初版と一致しました。

### 修正版の映像と音声

- 1080 × 1920 と720 × 1280 の両方を ffprobe で再検査しました。映像・音声・全体は各125.200秒、30 fps、3,756コマです。全表示時刻が0から1/30秒刻みで、欠落や重複はありません。
- 台本、時刻表、ミックス済み音源のSHA-256は初版と一致しました。初版と修正版の両サイズ、計4本から取り出したAAC音声のSHA-256もすべて `d60a9a2fa02f5ac60e6896167a17120cf0ac18caa8aac429603846200a8a6a5a` で一致しました。[照合記録](../../../_work/overseas/birdhouse/fix/prove.log)
- 両サイズとも ebur128 の測定結果は初版と同じ −14.0 LUFS、真のピーク −2.3 dBTP、ラウドネスレンジ2.8 LUです。字幕は全415語で、最短3コマ、順序違い・重なり・はみ出しは全3,756コマを通して0件です。[字幕検査の集計](../../../_work/overseas/birdhouse/text.json) は初版と同一でした。
- 修正版1080から一覧01〜07を作り直し、0秒から125秒までの126枚を目視しました。13秒の上面と右端、20〜21秒の雨の中の上面、30秒と43・47・56秒の切り口が木の色で見えます。91・92・123・124秒ではひなの目、ほお、くちばしが見え、親や字幕で顔が隠れていません。58秒付近の巣立つ若鳥はすでに親と同じ羽色の飛翔モデルなので、元のPNGを使っています。

再検査はこのフォルダで `OMP_THREAD_LIMIT=1 python wood_audit.py before`、次に `OMP_THREAD_LIMIT=1 python wood_audit.py after` を実行します。初版PNGと投影範囲は `_work/overseas/birdhouse/fix/` の `v1` と `masks` に保存しました。比較画像は `python fix_sheet.py` で両方の動画から再作成できます。
