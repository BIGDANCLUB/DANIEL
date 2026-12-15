# CS-005　ただの収納箱を、地域猫の冬の家にする方法

[1080版](../../../_work/overseas/out/CS-005.mp4) ・ [720版](../../../_work/overseas/out/CS-005_720p.mp4) ・ [題名と概要欄](DESCRIPTION.md) ・ [事実の表](FACTS.md)

## 仕上がり

全70場面、2分19.2秒（139.200秒）。どちらも縦型、30 fps、4,176コマです。映像は H.264、BT.709、yuv420p、音声は AAC、48 kHz、ステレオです。

|完成ファイル|バイト数|ffprobe で確認した映像と音声の長さ|音量|真のピーク|
|---|---:|---|---:|---:|
|[1080 × 1920](../../../_work/overseas/out/CS-005.mp4)|78,834,618|[ともに139.200秒](../../../_work/overseas/catshelter/CS-005_probe.json)|[−14.1 LUFS](../../../_work/overseas/catshelter/CS-005_levels.txt)|−2.0 dBTP|
|[720 × 1280](../../../_work/overseas/out/CS-005_720p.mp4)|35,728,969|[ともに139.200秒](../../../_work/overseas/catshelter/CS-005_720p_probe.json)|[−14.1 LUFS](../../../_work/overseas/catshelter/CS-005_720p_levels.txt)|−2.0 dBTP|

完成したMP4から音を取り出して ebur128 で測定しました。両版とも映像の表示時刻は1/30秒刻みで重複・欠落なし。圧縮前の音と復号後の音の相関係数は、各秒・左右別で最小0.9979でした。

## 第2版で直したところ

[同じ時刻の全画面を16組並べた比較表](../../../_work/overseas/out/cs_fix_sheet.jpg)は、各組とも左が初版、右が第2版です。[初版1080](../../../_work/overseas/out/CS-005_v1.mp4)・[初版720](../../../_work/overseas/out/CS-005_v1_720p.mp4)は元の場所に残しました。旧コマは `_work/overseas/frames_cs_v1/`、旧検査結果と圧縮済みの区間は `_work/overseas/catshelter/v1/` に保存しました。

- **声は Lite のまま**です。通常版の Gemini 3.8 Flash TTS（Orus）で冒頭の段落を[1回だけ試し](../../../_work/overseas/catshelter/flash_attempt_v2.txt)、[日次上限の応答（HTTP 429）](../../../_work/overseas/catshelter/flash_once.log)を受けて終了しました。9段落とも前の録音をそのまま使っています。
- **構図**は場面ごとに3Dカメラの位置と画角を設定しました。寄りでは主役の中心を画面の高さ42〜50%付近に置き、ふたや箱の側面を一部画面外に出してでも、顔と作業部分を大きくしました。箱全体や二つの物の比較、移動経路を見せるカットでは、主役を見切れさせないことを優先しました。庭の広さを示す引きの画角は維持し、手前に雪の小山、浅い影、草の先を置きました。昼夜で雪の色を変え、干し草とわらを比べる作業台には細い木目を入れました。
- **夜の入口**は、外壁とふたを月明かりの当たる淡い色、奥の壁を落ち着いた青に分けました。大きな開口部に当て板を取り付け、四隅の留め具と厚いふちを見せます。14〜15秒は小さい穴が開いてから幅の線を表示します。20秒では猫が暗い奥から手前に顔を出します。14〜15秒と133秒の「6 in」は98 px、「about 15 cm」は72 pxで、縁取りを除く字面の高さの比は約69%です。
- **16〜19秒**は入口を横から切って見せ、通り抜ける猫と、肩で止まるアライグマをそれぞれカメラで追います。21〜26秒は震える顔から空いた空間まで引き、30〜34秒では逆に暖かい光の中へ寄って、最後に二重の箱を見せます。
- **94〜95秒**は手前から入口を見下ろし、垂れ幕とパレット、手前の足あとがない雪を一緒に見せます。足あとと紛らわしい小さな雪の模様は入口前から除きました。ポーチでは眠る猫の顔を中央寄りに移し、字幕との間隔を取りました。

## 絵と話の方針

[3案の比較](../../../_work/overseas/catshelter/look/candidates.png)で、Aの茶トラを選びました。青い雪の上で見つけやすく、わらと似た色の中でも白いほおと額のしまが目印になります。主役は外で暮らす地域猫で、英語の代名詞は she です。家の中にいる飼い猫は、最後に窓の向こうの別のシルエットで示します。

- [A](../../../_work/overseas/catshelter/look/A_sheet.png)、[B](../../../_work/overseas/catshelter/look/B_sheet.png)、[C](../../../_work/overseas/catshelter/look/C_sheet.png) は共通の骨組みで動きます。[前の3匹との比較](../../../_work/overseas/catshelter/look/with_pets.png)と[大きさの比較](../../../_work/overseas/catshelter/look/cast.png)も同じ3Dモデルです。耳の先は片方だけ少し平らにしました。耳の話は声に入れていません。
- 冒頭の雪の上には、見晴らしのいい場所、低くて大きい入口、地面に直置きという3つの手がかりがあります。最初の「完璧」の後、足あとのない雪と、冷たい板の上で眠る猫を見せます。そこで初めて庭のまん中の箱を赤く囲みます。動かした先は猫が選んだポーチの脇です。
- 第4話のアライグマは寝顔から目を開けます。小さな入口を試すのは同じ個体です。入口を狭くした効果は、この子の肩では通りにくいと表現しました。画面の寸法は「6 in」「about 15 cm」だけです。
- 干し草とわらに同じ水滴を落とし、しめった束と水が転がる束を見比べます。毛布は短い例に留めました。第1話と同じ方法で、猫の体温を橙色の光で表しました。光は温度分布の実測値ではありません。
- 入口の幅は当て板で狭め、下端は切り直した面に取り替わる様子を略図で見せます。固定先は庭の杭です。場所を変えるときにひもを外し、移動後に再び固定します。幕の向こうを見せるときは壁の手前側とその補強材を外し、壁とのすき間を示すときは壁の上部を省略しました。

### 事実の範囲

[FACTS.md](FACTS.md) は変更していません。置き場所は [Neighborhood Cats](https://www.neighborhoodcats.org/winter-shelter)、壁へ向ける入口と下端は [ASPCApro](https://www.aspcapro.org/resource/4-tips-sheltering-community-cats-winter)、わらと干し草は [Alley Cat Allies](https://www.alleycat.org/community-cat-care/straw-not-hay-for-outdoor-cat-shelters/)、水の置き場所と器は [Humane World for Animals](https://www.humaneworld.org/en/resources/how-care-outdoor-cats-winter) の掲載内容とも照らし合わせました。表にない数値は加えていません。表の番号は場面に関係する項目を指します。アライグマの居眠りや、翌朝の足あとがない場面は創作です。飼い猫を家に入れる一言の直接の根拠は、表の後の「概要欄に必ず入れる一文」です。台本では外の猫との区別のため、置き場所を扱う14番を併記しています。

## 声と効果音（初版の収録記録）

前作の Gemini 3.8 Flash TTS は最初の要求で日次上限に達しました。Gemini 3.8 Flash Lite TTS の **Orus** で全9段落を収録しました。前作と同じく英語の本文だけを渡し、無音を整理後、ピッチを維持して毎分約200語に合わせました。全体は463語、毎分約199.6語です。[時刻表](timing.json)には実際のモデル名、語の開始と終了、音声のSHA-256を入れました。

[原稿を与えない全編の書き起こし](../../../_work/overseas/catshelter/voice/master_asr.txt)は、大文字小文字と句読点を除くと**463語すべて順番どおり一致**しました。[数字を英単語で指定した再確認](../../../_work/overseas/catshelter/voice/literal_asr.txt)では「lift the bin onto」の onto が on to と分かれました。両者を同じ綴りにすると一致しました。段落ごとの書き起こしで「Look at」が「Ooh」になったテイクは不採用です。別の追加検査で複合語をつなげるよう指定すると「our」が「a」、「asleep」が「sleep」になりました。この2か所は採用した段落の音声、全編の通常の書き起こしと数字の再確認で、いずれも台本どおりの文字になっています。

「holds on to」は全編の通常の書き起こしに合わせて on と to に分けました。PocketSphinx は音声に文字を合わせて時刻を求めるために使いました。分かち書きを変える前後で元の音声のSHA-256は同じです。字幕は9コマを更新しました。

BGMはありません。カッター、雪の足音、風、わら、水、のどを鳴らす音を合成しました。[効果音の時刻](../../../_work/overseas/catshelter/cues.json)と[圧縮前の測定](../../../_work/overseas/catshelter/sound.log)を保存しています。

## 台本の全文と日本語の意味

秒は画面の切り替わりです。日本語の絵の指示は [script.py](script.py) にあります。

|秒|英語|日本語|FACTS|
|---:|---|---|---|
|0.00|Even a plain plastic storage bin,|ただのプラスチックの収納箱でも、|3,14|
|2.13|once you cut a door in it,|入口を切り抜けば、|1,9|
|3.50|is already a cat shelter.|もう猫の家です。|1,8|
|5.13|But that night, the wind blows snow right through that door.|でもその夜、風が入口から雪を吹き込みます。|1,10|
|8.50|And when our community cat comes back,|外で暮らすこの地域猫が戻ってみると、|1,14|
|10.57|somebody's already in bed.|誰かが先に寝ています。|1|
|11.67|A raccoon. Oh. Hi.|アライグマです。あ、どうも。|1|
|13.33|So make the opening about six inches wide.|入口の幅を約6インチにします。|1|
|15.40|She ducks. Right through.|彼女はかがんでするり。|1|
|16.63|Same raccoon. Same shoulders. Much harder to get in.|さっきのアライグマ。あの肩幅では、ぐっと入りにくくなりました。|1|
|19.73|That's the cat door.|これが猫用の入口です。|1|
|20.73|But look at her shiver.|でも、ほら、ふるえています。|2|
|22.13|Her body gives off heat.|体から熱は出ていても、|2|
|23.63|That's a lot of room for one little cat to warm.|小さな猫ひとりで暖めるには広すぎます。|2|
|26.27|So slip a smaller box inside.|そこで、中に小さな箱を入れて、|3|
|28.50|Pack the gaps with straw.|すき間にわらを詰めます。|3|
|29.97|Same cold night. Now her warmth fills that little room.|同じ寒い夜。今度は小さな部屋にぬくもりが広がります。|2,3|
|33.10|A box in a box.|箱の中に、もうひと箱。|3|
|34.90|That floor looks hard.|床がかたそうですね。|4|
|36.47|How about a blanket?|毛布はどうでしょう。|6|
|37.37|It soaks up moisture and pulls heat away from her.|水分を吸って、体の熱を奪ってしまいます。|6|
|40.17|Okay, then. Hay?|じゃあ、干し草は？|5|
|41.27|Put hay next to straw. Can you tell them apart?|干し草とわらを並べます。見分けがつきますか？|4,5|
|44.03|Let's give each a little splash.|両方に少し水をかけましょう。|4,5|
|45.90|The hay holds on to the water.|干し草には水が残ります。|5|
|47.90|Look at that soggy mess.|ほら、べちゃべちゃ。|5|
|49.23|But the water beads up and rolls off the straw.|でもわらでは、水が玉になって転がり落ちます。|4|
|51.90|Give her loose, dry straw.|乾いたわらをふんわり入れましょう。|4|
|53.63|In go the paws. There goes the nose.|前足がもぐって、お鼻もすっぽり。|4|
|55.87|Straw, not hay.|干し草ではなく、わらです。|4,5|
|57.17|Then the snow starts to melt.|やがて雪がとけ始めます。|8,9|
|58.60|See the water coming in under her nose?|鼻先の下に水が入ってきましたね。|8,9|
|60.70|So lift the bin onto a wooden pallet.|箱を木のパレットにのせましょう。|8|
|63.37|Cut the opening a few inches above the floor.|入口は床から数インチ上に切ります。|9|
|65.87|Same stream. This time it runs underneath.|同じ流れが、今度は下を通ります。|8,9|
|68.53|Off the ground.|地面から離します。|8|
|69.53|But here comes a gust.|ところが突風です。|11|
|70.77|The whole bin slides. It tips. In comes the snow.|箱ごとずれて傾き、雪が入ります。|10,11|
|74.07|Tie it down to sturdy stakes.|頑丈な杭にしばって、|11|
|75.97|Hang a flap over the door.|入口に垂れ幕を付けます。|10|
|77.37|Same gust. The flap flutters. The bin stays put.|同じ風でも、幕が揺れるだけで箱はそのまま。|10,11|
|80.30|Tied down.|固定できました。|11|
|81.07|Room for a little water bowl?|小さな水の器も入るかな？|12|
|82.37|One paw. Oops. Now the bedding's wet and cold.|前足がちょん。あっ。寝床がぬれて冷たくなりました。|12|
|84.60|So use a deep, thick plastic bowl outside.|厚手で深いプラスチックの器を外に置きます。|12,13|
|87.20|Fresh straw inside. Same paws. Dry bed.|中には新しいわら。同じ足でも寝床は乾いたまま。|4,7,12|
|89.93|Water stays out.|水は外です。|12|
|90.63|There. Perfect.|よし、完璧。|1,3,8,10,11,12|
|91.90|Next morning, look at the snow.|翌朝、雪を見てください。|14|
|93.87|Not a single paw print.|足あとがひとつもありません。|14|
|95.53|She's asleep on the cold boards under the porch.|ポーチの下の冷たい板の上で眠っています。|14|
|98.27|Why pick those boards over all that straw?|あんなにわらがあるのに、どうして板のほうがいいの？|4,14|
|100.97|Back up. A little farther.|少し引いて。もう少し。|14|
|102.50|We put her bedroom right in the middle of the yard.|私たち、庭のど真ん中に寝室を置いていました。|14|
|104.77|It's been there since the very first cut.|最初に切ったときから、ずっとここ。|14|
|106.63|Out in the open, she can't quite relax.|まわりが開けていると、なかなか落ち着けません。|14|
|109.73|So follow her. Move the shelter over by her porch.|彼女についていきましょう。箱をいつものポーチのそばへ。|11,14|
|112.97|A sunny spot, out of the wind.|風が当たらず、日当たりのいい場所です。|14|
|115.07|Face the door toward the wall.|入口を壁へ向けます。|15|
|116.67|Leave just enough room for her to slip through.|彼女がすり抜けられるだけのすき間を空けます。|15|
|118.90|One sniff. Another.|くん、くん。|14,15|
|120.53|In she goes. And there goes that nose again.|入りました。またお鼻が隠れます。|4,10,14|
|122.73|That's the right spot.|ここがぴったりの場所です。|14,15|
|124.13|Even the coziest bed can sit empty in the wrong place.|どんなに心地いい寝床でも、置き場所を間違えると空っぽのままです。|14|
|127.63|Already have a shelter? Check it today.|もう箱がありますか？ 今日、確かめてみましょう。|1,4,8,14|
|129.40|Dry straw? Replace any damp or dirty straw.|わらは乾いていますか。しめったり汚れたりしたら交換します。|4,7|
|132.30|Door about six inches wide?|入口の幅は約6インチ？|1|
|133.73|Up off the ground? Near a wall?|地面から離れていますか。壁のそばですか。|8,14|
|135.70|In cold weather, keep pet cats indoors.|寒い日は、飼い猫は家の中へ。|14|
|137.90|And it all starts with...|すべての始まりは…|3,14|

## 検査と見直し

### 初版での絵の修正

- 断面で手前の補強材が顔に重なったので、手前の壁と同時に外しました。横顔では手前の目をカメラに向け、入口で短くたたんだ奥のひげが鼻の下で黒い線に見えないようにしました。アライグマと対面するときは猫が少しこちらを向きます。
- 真上からすき間を見る場面で、最初の11コマに字幕と頭の重なりがありました。カメラを猫と一緒に動かし、顔が字幕の上に収まるようにしました。においをかぐときに壁で顔が隠れていたので、すき間の延長線上から撮り直しました。
- 入り終わる直前に幕がしっぽを通過していました。腰の横にしっぽを巻き寄せる動きを入れ、戻る時刻を遅らせました。水の器には鼻より先に前足が届くようにし、低い入口の雪どけ水は寝床までつながって見えるようにしました。
- 描画と圧縮が途中で止まりました。3,701コマ保存後の中断では、差し替え中だった入口の末尾18コマを描き直し、残り475コマを `--resume` で描画しました。描画コードの整理後、冒頭から水の器までの19コマを再生成し、保存済みPNGと全画素が一致しました。
- 最初の書き出しを見たところ、干し草とわらを並べてから水をかけ終わるまで約4.6秒、似た構図が続いていました。44.03秒から45.90秒の直前まで、斜め上から水滴の動きを追える構図に切り替えました。変更した56コマ（0始まりで1321〜1376）を描き直し、該当する6秒区間を両版で再圧縮しました。720版の結合時にも一度中断し、保存済みの区間から再開しました。

### 第2版の描き直しと再開

全4,176コマを初版と別のフォルダに描画しました。途中で処理が中断したため、1,810コマ、2,989コマ、3,705コマの保存後にそれぞれ `--resume` で残りを描きました。作業台を映す319コマは木目を加えて更新し、うち中断時に残っていた49コマは個別に補いました。わらに潜る場面から丸まる場面までの106コマは、手前の雪が箱の断面に重ならないようにしました。107.83秒からの57コマでは字幕にかかっていた猫の前足まで見えるようにしました。字幕の位置は元のままです。書き出し後の目視で45秒の作業台の左端に雪と草が突き出ているのを見つけ、44.03〜45.90秒の56コマだけ雪を台の手前に移し、両版を再出力しました。

### 検査の方法

[黒塗り検査](surface_check.py) は第4話の修正と同じく、隣の画素との距離を板の法線方向で測ります。箱の同じ面に奥行きの差だけで輪郭線を引かないようにしました。前作の wood.cpp を読み込み、各コマの3Dモデルから見えている外箱、内箱、ふた、切り口、パレット、幕などの面をもう一度投影します。穴や手前の動物・道具、部品の境界付近約3画素、文字の範囲を除外します。RGBがすべて55以下で8方向に32画素以上つながる部分を黒塗りとして、PNGへ可逆圧縮する直前の画像を調べます。小さな点を含む値と黒塗りだけの値を分けています。

[文字検査](delivery.py) と [追加検査](verify.py) では、各コマの全表示語、見出し、黄色い名前、寸法を台本と照合します。文字が弾むときの最大範囲と頭部の頂点の投影範囲を比較し、画面の端とほかの文字との距離も調べます。

### 第2版の全編検査

[初版との照合結果](../../../_work/overseas/catshelter/comparison.json)で、台本、時刻表、保存してある初版の動画2本のSHA-256が作業前と一致しました。初版と第2版の両解像度からAACを取り出した結果も4本とも同一です。全4,176コマで表示される文字列と、白い1語字幕の位置・大きさが初版と一致しました。

下の表では、耳やひげを含む頭部の3D頂点を画面に投影し、その範囲の横幅と中心の高さを測っています。25秒と34秒は箱の空間も見せるため、猫は箱の床に沿って画面の中心より少し下にいます。通過の寄りでは顔を優先したため、しっぽの一部が画面の外に出ます。

|秒|対象|初版の幅（画面比）|第2版の幅（画面比）|第2版の中心（上端から）|
|---:|---|---:|---:|---:|
|16|猫がくぐる|16.0%|31.3%|44.2%|
|17|アライグマが近づく|26.1%|44.9%|44.4%|
|18.4|肩で止まる|28.6%|50.4%|43.8%|
|20|猫がのぞく|43.4%|48.8%|47.1%|
|22|猫が震える|54.1%|77.8%|46.1%|
|25|大きな箱の中|24.0%|40.4%|53.6%|
|32|暖かい部屋|23.6%|47.9%|48.5%|
|34|二重の箱|21.9%|36.8%|52.8%|

14秒、14.5秒、15秒、133秒で寸法線の両端と開口部の投影位置が一致しました。14.5秒の幅は約478 px、133秒も約478 pxです。

- [黒塗りの集計](../../../_work/overseas/catshelter/surfaces.csv)では全4,176コマ中、黒くぬられた面は **0コマ**。検査した面は延べ2,306,593,051画素で、暗い点が1,945画素ありましたが、32画素以上つながった箇所はありませんでした。
- [文字の集計](../../../_work/overseas/catshelter/text.json)では全4,176コマで表示語が一致。画面のはみ出し、文字同士の重なり、顔との重なりは各0件です。Figtree 900 の白い字幕は463語すべて3コマ以上。黄色い名前は7種類とも85 pxです。頭部の投影範囲も延べ1,688件すべて画面内です。
- [入口と幕の検査](../../../_work/overseas/catshelter/verification.json)では、入口の厚みの範囲に猫の頂点があった157コマすべてで上下左右に収まりました。中心からの最大の横幅は入口の半幅に対し、最初の通過で90.7%、最後で89.7%です。アライグマが入口を試す93コマでは胴体が外に残り、幕と猫の距離を測った193コマでは最小値も正でした。

### 完成版を見て確かめたこと

差し替え後の1080版からもう一度[一覧を作り](../../../_work/overseas/catshelter/review.json)、1秒ごとの全140枚を見て、台本と照合しました。最長の場面は3.50秒です。

|確認した秒|見たところ|
|---|---|
|[0〜19](../../../_work/overseas/out/cs_final_sheet_01.jpg)|庭の中央から入口に寄り、雪が吹き込む断面へ。猫は小さい入口を通り、アライグマは肩で止まります。|
|[20〜39](../../../_work/overseas/out/cs_final_sheet_02.jpg)|広い箱と小さい箱で光が届く範囲を比較。内箱のわきにわらが入り、しめった毛布が青くなります。|
|[40〜59](../../../_work/overseas/out/cs_final_sheet_03.jpg)|修正した45秒で両方の束と水滴が見え、干し草を押す手、わらに潜る猫、雪どけの順に続きます。|
|[60〜79](../../../_work/overseas/out/cs_final_sheet_04.jpg)|水が鼻先からパレットの下へ移ります。突風で箱が傾き、固定後は幕が動きます。|
|[80〜99](../../../_work/overseas/out/cs_final_sheet_05.jpg)|前足と器を見せた後、同じ前足で寝床が乾いていることを示します。94〜95秒では垂れ幕のある入口と、足あとがない雪が同時に見えます。|
|[100〜119](../../../_work/overseas/out/cs_final_sheet_06.jpg)|空の寝床から引き、102.50秒で初めて赤丸を出します。移動後は壁とのすき間を上から、鼻先を横から見せます。|
|[120〜139](../../../_work/overseas/out/cs_final_sheet_07.jpg)|幕の内側へ入り、わらに潜って眠ります。点検、室内の飼い猫、冒頭と同じ箱へと戻ります。|

[冒頭33枚](../../../_work/overseas/out/cs_opening_sheet.jpg)と[つなぎ目25枚](../../../_work/overseas/out/cs_loop_sheet.jpg)は約0.25秒刻みです。最後と最初でふたの位置が合っています。[庭の引き12枚](../../../_work/overseas/out/cs_spot_sheet.jpg)では、雪の夜、雪どけ、突風のどの回でも箱とポーチの間に広い雪面が見えます。[顔の拡大24枚](../../../_work/overseas/out/cs_side_sheet.jpg)では横顔の目の光、丸まったときの耳と鼻、上から見たすき間を確認しました。確認した画像に顔の崩れ、文字の切れ、壁や幕の突き抜けは見当たりませんでした。

### まだ気になるところ

- 最短の3コマ（0.10秒）で切り替わる語が103語あり、字幕だけを追うと速い箇所があります。声は書き起こしと波形、音量で確認しました。人の耳による発音や効果音の聞き取りやすさの評価はしていません。
- 入口と幕の判定は各コマのモデルの頂点を使っています。コマ間の動きや、わら一本ずつと毛先の接触までは判定していません。本編の全コマ検査はAのみです。

## 再開と描き直し

リポジトリの先頭から実行します。既存の第1話と第4話の描画コードを読み込み、今回専用のライブラリーを作業フォルダに作ります。保存した音声と時刻表があれば、ネット接続は不要です。

```bash
cd shorts/overseas/catshelter
export OPENBLAS_NUM_THREADS=1 OMP_THREAD_LIMIT=1 PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/../../../_work/overseas/catshelter"
python sound.py
python film.py --resume --jobs 4
python delivery.py --resume
python verify.py
python review.py
python compare_v1.py
```

- `review.py` は完成版と保存済みの初版1080から比較表を作ります。`compare_v1.py` は今回の2版の動画、字幕と音声を照合します。録音や台本を変更した場合は、初版との同一性検査は対象外になります。
- `python progress.py` で保存済みのコマ数、空き容量、文字と黒い面の検査状況が分かります。各コマは `_work/overseas/frames_cs/` にPNGとJSONの組で保存します。両方がそろったコマは再開時に飛ばします。圧縮も6秒ずつ再開可能です。別の端末で `python delivery.py --resume --wait --cache-only` を使うと描画が終わった区間から先に圧縮できます。
- 一部を直す例は `python film.py --scenes pass stuck` または `python film.py --from 46.633333 --to 46.933333` です。描き直すときは描画側の `--resume` を外し、その後は上記の delivery、verify、review を実行します。圧縮側は新しいコマがある区間だけをやり直します。
- 別案に変えるには、いまの `frames_cs`、`catshelter/delivery`、`catshelter/look`、動画と一覧を未使用の名前で保存します。[cat.py](cat.py) の `CAT_STYLE` だけを B または C に変え、`python studies.py`、`python film.py --preview`、上記の本番手順を実行します。フォルダ内のスタイルまたは音声が以前と違うときは、描画前に停止します。特にCのほおと尾は幅があるため、入口の通過と文字位置を再確認します。
- 声は `python record.py --master` で保存テイクから再構成できます。PocketSphinx は既存の `_work/overseas/fort/lib` を使えます。新規収録や `python record.py --verify` での新しい書き起こしには GEMINI_API_KEY が必要です。再度書き起こすと認識結果が変わる場合があるため、採用時の記録を別名で保存してから実行します。
