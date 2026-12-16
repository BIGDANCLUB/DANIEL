いつもの Flash TTS で録り直した

# CS-005　ただの収納箱を、地域猫の冬の家にする方法

[1080版](../../../_work/overseas/out/CS-005.mp4) ・ [720版](../../../_work/overseas/out/CS-005_720p.mp4) ・ [題名と概要欄](DESCRIPTION.md) ・ [事実の表](FACTS.md)

## 仕上がり

全70場面、2分19.2秒（139.200秒）。どちらも縦型、30 fps、4,176コマです。映像は H.264、BT.709、yuv420p、音声は AAC、48 kHz、ステレオです。

|完成ファイル|バイト数|ffprobe で確認した映像と音声の長さ|音量|真のピーク|
|---|---:|---|---:|---:|
|[1080 × 1920](../../../_work/overseas/out/CS-005.mp4)|78,178,992|[ともに139.200秒](../../../_work/overseas/catshelter/CS-005_probe.json)|[−14.2 LUFS](../../../_work/overseas/catshelter/CS-005_levels.txt)|−2.1 dBTP|
|[720 × 1280](../../../_work/overseas/out/CS-005_720p.mp4)|35,537,359|[ともに139.200秒](../../../_work/overseas/catshelter/CS-005_720p_probe.json)|[−14.2 LUFS](../../../_work/overseas/catshelter/CS-005_720p_levels.txt)|−2.1 dBTP|

完成したMP4を復号し、ebur128 で音量と真のピークを測りました。両版とも表示時刻は1/30秒刻みで重複・欠落はありません。圧縮前の音と復号後の音の相関係数は、各秒・左右別で最小0.9987でした。

## 録り直しと Lite 版との差

第1〜4話と同じ **gemini-3.8-flash-tts、Orus** で9段落すべてを新録しました。[TTSの送信記録](../../../_work/overseas/catshelter/voice/flash/tts.jsonl)は **2回**（上限8回）です。日次上限の応答はありませんでした。台本の言いかえは0か所です。[台本](script.py)、[概要欄](DESCRIPTION.md)、配役、字幕の書体・大きさ・位置は前版と同じです。

1. [record.py](record.py) で Lite の指定と自動切り替えを外し、この話の時刻合わせを `vo.align` に設定してから `voice_batch.prefill(vo, BREAKS)` を実行しました。共通の `voice_batch.py` は変更していません。
2. 1回目に全9段落をまとめて読み、単語の境界で切り分けました。[第2〜9段落の8段落](../../../_work/overseas/catshelter/voice/flash/batch_passed.json)がそのまま合格しました。第1段落は somebody’s が somebody is と書き起こされたため、2回目にこの段落だけを元の文で録り直し、[全段落の照合](../../../_work/overseas/catshelter/flash_record.log)に合格しました。
3. 採用した録音を前版と同じ方法で整音し、[新しいマスター](../../../_work/overseas/catshelter/voice/Orus.wav)と[時刻表](timing.json)を作りました。声の速さは毎分約199.6語です。PocketSphinx は語と音の時刻合わせに使い、読みの検査は別に原稿を渡さずに行いました。
4. [全編の書き起こし](../../../_work/overseas/catshelter/voice/master_asr.txt)では holds on to の on to が onto になり、分かち書きをそろえると一致しました。[別の確認](../../../_work/overseas/catshelter/voice/flash/literal_asr_first.txt)で bedding’s が bedding is と展開されたため、[第6段落だけ](../../../_work/overseas/catshelter/voice/flash/segment_06.txt)でも確認しました。縮約形と語の区切りを保つよう指示した[原稿なしの全編再確認](../../../_work/overseas/catshelter/voice/literal_asr.txt)では、大小文字と句読点を除くと **463語すべてが順番どおり一致**しました。採用した9段落の個別の書き起こしも、全語が原文と一致しました。

[Lite 版との照合](../../../_work/overseas/catshelter/compare_lite.json)では、総尺はどちらも139.200秒です。463語中462語で開始時刻が動き、ずれの絶対値は中央値0.1882秒、最大0.9423秒でした。新しい発話時刻に合わせて70場面中62場面の開始コマが変わりました。3コマ表示の語は103語から89語に減りました。字幕の開始と推定発話開始の差は最大0.0791秒です。音声を取り出して比べると、今回の2解像度は同一のAACで、Lite 版とは異なります。

[効果音の時刻](../../../_work/overseas/catshelter/cues.json)も作り直しました。カッター、雪の足音、風、わら、水、のどを鳴らす音を合成し、BGMは入れていません。[圧縮前の測定](../../../_work/overseas/catshelter/sound.log)は−14.1 LUFS、−2.6 dBTPです。

### 残したファイル

- 収録前に [Lite 1080](../../../_work/overseas/out/CS-005_lite.mp4)、[Lite 720](../../../_work/overseas/out/CS-005_lite_720p.mp4)、[旧時刻表](../../../_work/overseas/catshelter/timing_lite.json)を保存しました。[旧マスター](../../../_work/overseas/catshelter/voice/Orus_lite.wav)と段落ごとの旧WAVは保存時のハッシュと一致しました。空き容量が足りたので、旧コマも `_work/overseas/frames_cs_lite/` に残しました。[前版の報告](../../../_work/overseas/catshelter/lite/REPORT.md)も保存しています。
- [初版1080](../../../_work/overseas/out/CS-005_v1.mp4)・[初版720](../../../_work/overseas/out/CS-005_v1_720p.mp4)はそのままです。[初版と今回](../../../_work/overseas/out/cs_fix_sheet.jpg)、[Lite 版と今回](../../../_work/overseas/out/cs_voice_sheet.jpg)は、それぞれ同じ時刻の全画面を16組並べました。左が旧版、右が今回の Flash 版です。発話の時刻が変わったので、同じ秒でも字幕や場面が違うところがあります。

### 描き直した範囲

全編を新しい時刻表で描き直しました。旧版の茶トラ、アライグマ、夜の淡い箱、当て板のある入口、寸法表示、庭の引きと雪の起伏を引き継いでいます。[小物の位置を調べた結果](../../../_work/overseas/catshelter/props_before.json)、カッターの先、わらを転がる水滴、器の底と白い字幕が重なる候補が150コマありました。字幕の体裁を変えずに小物の先まで見せるため、次の6場面だけカメラの上下位置を調整しました。モデルや動作は変えていません。

|秒|場面|確認したところ|
|---|---|---|
|2.03〜3.50|cut|カッターが入口の下端を切るところ|
|48.73〜51.73|beads|最後にわらから落ちる水滴|
|84.53〜87.23|out|外に置いた器の底|
|112.77〜114.73|sun|日なたの箱と手前の器|
|127.53〜129.33|today|点検を促す見出しと器|
|133.67〜135.37|checkbase|パレットから壁へ視点が動くときの器|

## 絵と話の方針

[3案の比較](../../../_work/overseas/catshelter/look/candidates.png)で、Aの茶トラを選びました。青い雪の上で見つけやすく、わらと似た色の中でも白いほおと額のしまが目印になります。主役は外で暮らす地域猫で、英語の代名詞は she です。家の中にいる飼い猫は、最後に窓の向こうの別のシルエットで示します。

- [A](../../../_work/overseas/catshelter/look/A_sheet.png)、[B](../../../_work/overseas/catshelter/look/B_sheet.png)、[C](../../../_work/overseas/catshelter/look/C_sheet.png) は共通の骨組みで動きます。[前の3匹との比較](../../../_work/overseas/catshelter/look/with_pets.png)と[大きさの比較](../../../_work/overseas/catshelter/look/cast.png)も同じ3Dモデルです。耳の先は片方だけ少し平らにしました。耳の話は声に入れていません。
- 冒頭の雪の上には、見晴らしのいい場所、低くて大きい入口、地面に直置きという3つの手がかりがあります。最初の「完璧」の後、足あとのない雪と、冷たい板の上で眠る猫を見せます。そこで初めて庭のまん中の箱を赤く囲みます。動かした先は猫が選んだポーチの脇です。
- 第4話のアライグマは寝顔から目を開けます。小さな入口を試すのは同じ個体です。入口を狭くした効果は、この子の肩では通りにくいと表現しました。画面の寸法は「6 in」「about 15 cm」だけです。
- 干し草とわらに同じ水滴を落とし、しめった束と水が転がる束を見比べます。毛布は短い例に留めました。第1話と同じ方法で、猫の体温を橙色の光で表しました。光は温度分布の実測値ではありません。
- 入口の幅は当て板で狭め、下端は切り直した面に取り替わる様子を略図で見せます。固定先は庭の杭です。場所を変えるときにひもを外し、移動後に再び固定します。幕の向こうを見せるときは壁の手前側とその補強材を外し、壁とのすき間を示すときは壁の上部を省略しました。

### 事実の範囲

[FACTS.md](FACTS.md) は変更していません。置き場所は [Neighborhood Cats](https://www.neighborhoodcats.org/winter-shelter)、壁へ向ける入口と下端は [ASPCApro](https://www.aspcapro.org/resource/4-tips-sheltering-community-cats-winter)、わらと干し草は [Alley Cat Allies](https://www.alleycat.org/community-cat-care/straw-not-hay-for-outdoor-cat-shelters/)、水の置き場所と器は [Humane World for Animals](https://www.humaneworld.org/en/resources/how-care-outdoor-cats-winter) の掲載内容とも照らし合わせました。表にない数値は加えていません。表の番号は場面に関係する項目を指します。アライグマの居眠りや、翌朝の足あとがない場面は創作です。飼い猫を家に入れる一言の直接の根拠は、表の後の「概要欄に必ず入れる一文」です。台本では外の猫との区別のため、置き場所を扱う14番を併記しています。

## 台本の全文と日本語の意味

秒は画面の切り替わりです。日本語の絵の指示は [script.py](script.py) にあります。

|秒|英語|日本語|FACTS|
|---:|---|---|---|
|0.00|Even a plain plastic storage bin,|ただのプラスチックの収納箱でも、|3,14|
|2.03|once you cut a door in it,|入口を切り抜けば、|1,9|
|3.50|is already a cat shelter.|もう猫の家です。|1,8|
|5.00|But that night, the wind blows snow right through that door.|でもその夜、風が入口から雪を吹き込みます。|1,10|
|8.27|And when our community cat comes back,|外で暮らすこの地域猫が戻ってみると、|1,14|
|10.03|somebody's already in bed.|誰かが先に寝ています。|1|
|11.30|A raccoon. Oh. Hi.|アライグマです。あ、どうも。|1|
|12.83|So make the opening about six inches wide.|入口の幅を約6インチにします。|1|
|15.10|She ducks. Right through.|彼女はかがんでするり。|1|
|16.17|Same raccoon. Same shoulders. Much harder to get in.|さっきのアライグマ。あの肩幅では、ぐっと入りにくくなりました。|1|
|19.60|That's the cat door.|これが猫用の入口です。|1|
|20.73|But look at her shiver.|でも、ほら、ふるえています。|2|
|22.40|Her body gives off heat.|体から熱は出ていても、|2|
|23.70|That's a lot of room for one little cat to warm.|小さな猫ひとりで暖めるには広すぎます。|2|
|26.40|So slip a smaller box inside.|そこで、中に小さな箱を入れて、|3|
|28.70|Pack the gaps with straw.|すき間にわらを詰めます。|3|
|30.17|Same cold night. Now her warmth fills that little room.|同じ寒い夜。今度は小さな部屋にぬくもりが広がります。|2,3|
|33.60|A box in a box.|箱の中に、もうひと箱。|3|
|35.03|That floor looks hard.|床がかたそうですね。|4|
|36.47|How about a blanket?|毛布はどうでしょう。|6|
|37.27|It soaks up moisture and pulls heat away from her.|水分を吸って、体の熱を奪ってしまいます。|6|
|40.20|Okay, then. Hay?|じゃあ、干し草は？|5|
|41.13|Put hay next to straw. Can you tell them apart?|干し草とわらを並べます。見分けがつきますか？|4,5|
|43.73|Let's give each a little splash.|両方に少し水をかけましょう。|4,5|
|45.80|The hay holds on to the water.|干し草には水が残ります。|5|
|47.40|Look at that soggy mess.|ほら、べちゃべちゃ。|5|
|48.73|But the water beads up and rolls off the straw.|でもわらでは、水が玉になって転がり落ちます。|4|
|51.73|Give her loose, dry straw.|乾いたわらをふんわり入れましょう。|4|
|53.60|In go the paws. There goes the nose.|前足がもぐって、お鼻もすっぽり。|4|
|55.87|Straw, not hay.|干し草ではなく、わらです。|4,5|
|57.30|Then the snow starts to melt.|やがて雪がとけ始めます。|8,9|
|59.13|See the water coming in under her nose?|鼻先の下に水が入ってきましたね。|8,9|
|61.30|So lift the bin onto a wooden pallet.|箱を木のパレットにのせましょう。|8|
|63.67|Cut the opening a few inches above the floor.|入口は床から数インチ上に切ります。|9|
|66.17|Same stream. This time it runs underneath.|同じ流れが、今度は下を通ります。|8,9|
|68.53|Off the ground.|地面から離します。|8|
|69.53|But here comes a gust.|ところが突風です。|11|
|70.93|The whole bin slides. It tips. In comes the snow.|箱ごとずれて傾き、雪が入ります。|10,11|
|73.97|Tie it down to sturdy stakes.|頑丈な杭にしばって、|11|
|75.70|Hang a flap over the door.|入口に垂れ幕を付けます。|10|
|76.97|Same gust. The flap flutters. The bin stays put.|同じ風でも、幕が揺れるだけで箱はそのまま。|10,11|
|80.23|Tied down.|固定できました。|11|
|81.13|Room for a little water bowl?|小さな水の器も入るかな？|12|
|82.23|One paw. Oops. Now the bedding's wet and cold.|前足がちょん。あっ。寝床がぬれて冷たくなりました。|12|
|84.53|So use a deep, thick plastic bowl outside.|厚手で深いプラスチックの器を外に置きます。|12,13|
|87.23|Fresh straw inside. Same paws. Dry bed.|中には新しいわら。同じ足でも寝床は乾いたまま。|4,7,12|
|89.90|Water stays out.|水は外です。|12|
|90.63|There. Perfect.|よし、完璧。|1,3,8,10,11,12|
|91.73|Next morning, look at the snow.|翌朝、雪を見てください。|14|
|93.43|Not a single paw print.|足あとがひとつもありません。|14|
|95.23|She's asleep on the cold boards under the porch.|ポーチの下の冷たい板の上で眠っています。|14|
|98.10|Why pick those boards over all that straw?|あんなにわらがあるのに、どうして板のほうがいいの？|4,14|
|100.27|Back up. A little farther.|少し引いて。もう少し。|14|
|101.70|We put her bedroom right in the middle of the yard.|私たち、庭のど真ん中に寝室を置いていました。|14|
|104.60|It's been there since the very first cut.|最初に切ったときから、ずっとここ。|14|
|106.83|Out in the open, she can't quite relax.|まわりが開けていると、なかなか落ち着けません。|14|
|109.70|So follow her. Move the shelter over by her porch.|彼女についていきましょう。箱をいつものポーチのそばへ。|11,14|
|112.77|A sunny spot, out of the wind.|風が当たらず、日当たりのいい場所です。|14|
|114.73|Face the door toward the wall.|入口を壁へ向けます。|15|
|116.30|Leave just enough room for her to slip through.|彼女がすり抜けられるだけのすき間を空けます。|15|
|118.57|One sniff. Another.|くん、くん。|14,15|
|120.00|In she goes. And there goes that nose again.|入りました。またお鼻が隠れます。|4,10,14|
|122.40|That's the right spot.|ここがぴったりの場所です。|14,15|
|123.80|Even the coziest bed can sit empty in the wrong place.|どんなに心地いい寝床でも、置き場所を間違えると空っぽのままです。|14|
|127.53|Already have a shelter? Check it today.|もう箱がありますか？ 今日、確かめてみましょう。|1,4,8,14|
|129.33|Dry straw? Replace any damp or dirty straw.|わらは乾いていますか。しめったり汚れたりしたら交換します。|4,7|
|132.03|Door about six inches wide?|入口の幅は約6インチ？|1|
|133.67|Up off the ground? Near a wall?|地面から離れていますか。壁のそばですか。|8,14|
|135.37|In cold weather, keep pet cats indoors.|寒い日は、飼い猫は家の中へ。|14|
|137.80|And it all starts with...|すべての始まりは…|3,14|

## 検査と見直し

### 検査の方法

[黒塗り検査](surface_check.py) は第4話の修正と同じく、隣の画素との距離を板の法線方向で測ります。箱の同じ面に奥行きの差だけで輪郭線を引かないようにしました。前作の wood.cpp を読み込み、各コマの3Dモデルから見えている外箱、内箱、ふた、切り口、パレット、幕などの面をもう一度投影します。穴や手前の動物・道具、部品の境界付近約3画素、文字の範囲を除外します。RGBがすべて55以下で8方向に32画素以上つながる部分を黒塗りとして、PNGへ可逆圧縮する直前の画像を調べます。小さな点を含む値と黒塗りだけの値を分けています。

[文字検査](delivery.py) と [追加検査](verify.py) では、各コマの全表示語、見出し、黄色い名前、寸法を台本と照合します。文字が弾むときの最大範囲と頭部の頂点の投影範囲を比較し、画面の端とほかの文字との距離も調べます。

### Flash 版の検査結果

- [黒い面](../../../_work/overseas/catshelter/surfaces.csv)は **0件**。全4,176コマで延べ2,305,879,815画素を調べました。暗い点は1,851画素ありましたが、32画素以上つながる箇所はありませんでした。
- [字幕と見出し](../../../_work/overseas/catshelter/text.json)は全4,176コマで台本どおりです。顔にかかる文字、文字同士の重なり、文字切れは各 **0件**。延べ1,669件の頭部もすべて画面内です。Figtree 900 の白い字幕は全463語が3コマ以上、黄色い名前は7種類とも85 pxです。
- [小物の追加検査](prop_check.py)では手袋、カッター、水滴、器の部品ごとの投影範囲を1語字幕の文字と比較しました。取り外す大きな板は対象外です。[28場面の1,621コマ](../../../_work/overseas/catshelter/props.json)で修正後の重なり候補は **0件**です。
- [突き抜け](../../../_work/overseas/catshelter/verification.json)は **0件**。猫の頂点が入口の厚みの範囲にある157コマで、左右と上下が開口内に収まりました。幕との距離を測った197コマと、移動先の壁・柱を調べた270コマで、どちらも最小のすき間は正でした。アライグマの103コマでは胴体が入口の外に残っています。

### 完成動画を見て確かめたこと

[完成した1080版から抽出した一覧](../../../_work/overseas/catshelter/review.json)の0秒から139秒まで、1秒ごとの全140枚を目で確認しました。文字の位置、顔と小物の見え方、入口・幕・壁との位置関係、台詞と動きの対応を調べました。最長の場面は3.73秒です。

|秒|画面と声の対応|
|---|---|
|[0〜19](../../../_work/overseas/out/cs_final_sheet_01.jpg)|3秒で刃先が字幕の上に見えます。14秒台の six で幅の線が出ており、猫は通り抜け、17秒台の shoulders でアライグマの肩が止まります。|
|[20〜39](../../../_work/overseas/out/cs_final_sheet_02.jpg)|20秒は入口から顔を出す猫、22秒は震える猫。広い箱では光が届かない部分があり、32〜34秒では内箱に光が広がります。毛布は水を含むと青くなります。|
|[40〜59](../../../_work/overseas/out/cs_final_sheet_03.jpg)|左右の束が見分けられます。48秒で手が干し草を押し、51秒にわらから転がった水滴と字幕が離れています。猫が鼻をうずめ、雪どけの引きに移ります。|
|[60〜79](../../../_work/overseas/out/cs_final_sheet_04.jpg)|旧版との時刻差が最大の nose は60.79秒。61秒の絵で水が鼻先まで来ています。63秒でパレットが入り、67秒では水が下を通ります。突風の後、ひもと幕が付きます。|
|[80〜99](../../../_work/overseas/out/cs_final_sheet_05.jpg)|83秒に前足で器が倒れ、87秒の outside で器の底まで見えます。91秒の perfect の後、94〜95秒で入口と手つかずの雪を見せ、猫はポーチで寝ています。|
|[100〜119](../../../_work/overseas/out/cs_final_sheet_06.jpg)|空の寝床から引き、101.70秒で初めて赤丸が出ます。移動後に器と字幕の間隔があり、壁際を通る猫の顔と、においをかぐ横顔が見えます。|
|[120〜139](../../../_work/overseas/out/cs_final_sheet_07.jpg)|幕をくぐり、122秒では再び鼻をわらに入れます。点検の見出し、133秒の寸法、135秒の器がそれぞれ見え、室内の飼い猫から庭の箱へ戻ります。|

[冒頭33枚](../../../_work/overseas/out/cs_opening_sheet.jpg)と[つなぎ目25枚](../../../_work/overseas/out/cs_loop_sheet.jpg)で、末尾と冒頭の箱の位置が合うことを確認しました。[庭の引き12枚](../../../_work/overseas/out/cs_spot_sheet.jpg)では夜、雪どけ、突風とも周囲に空間が残っています。[顔の拡大24枚](../../../_work/overseas/out/cs_side_sheet.jpg)では横顔の目の光、上から見た耳とひげ、丸まったときの鼻先を確認しました。見た範囲に顔の崩れ、文字切れ、動きと台詞の取り違えはありませんでした。

### 確認の範囲

- 3コマ（0.10秒）で切り替わる語が89語あります。字幕だけを追うには速い箇所があります。声は原稿なしの機械書き起こしと音量、効果音とのミックスは時刻と波形で確かめました。人の耳による声質の評価はしていません。
- 突き抜けの検査は各コマの3D頂点を使っています。コマ間や、わら一本ずつと毛先の接触までは判定していません。本編の全コマ検査は採用したAだけです。

## 再開と描き直し

リポジトリの先頭から実行します。既存の第1話と第4話の描画コードを読み込み、今回専用のライブラリーを作業フォルダに作ります。保存した音声と時刻表があれば、ネット接続は不要です。

```bash
cd shorts/overseas/catshelter
export OPENBLAS_NUM_THREADS=1 OMP_THREAD_LIMIT=1 PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/../../../_work/overseas/catshelter"
python sound.py
python film.py --resume --jobs 4
python verify.py
python prop_check.py
python delivery.py --resume
python compare_lite.py
python review.py
```

- `compare_lite.py` は今回の録音と保存した Lite 版の音声、台本、概要欄、時刻を照合します。`review.py` は完成した1080版から一覧を作り、保存済みの初版、Lite 版とも見比べます。
- `python progress.py` で保存済みのコマ数、空き容量、文字と黒い面の検査状況が分かります。各コマは `_work/overseas/frames_cs/` にPNGとJSONの組で保存します。両方がそろったコマは再開時に飛ばします。圧縮も6秒ずつ再開可能です。別の端末で `python delivery.py --resume --wait --cache-only` を使うと描画が終わった区間から先に圧縮できます。
- 一部を直す例は `python film.py --scenes pass stuck` または `python film.py --from 46.633333 --to 46.933333` です。描き直すときは描画側の `--resume` を外し、その後は上記の verify から review までを実行します。圧縮側は新しいコマがある区間だけをやり直します。
- 別案に変えるには、いまの `frames_cs`、`catshelter/delivery`、`catshelter/look`、動画と一覧を未使用の名前で保存します。[cat.py](cat.py) の `CAT_STYLE` だけを B または C に変え、`python studies.py`、`python film.py --preview`、上記の本番手順を実行します。フォルダ内のスタイルまたは音声が以前と違うときは、描画前に停止します。特にCのほおと尾は幅があるため、入口の通過と文字位置を再確認します。
- 採用テイクと記録を保存してあります。声だけを組み直す場合は `python record.py --master` で `voice/flash/` に作れます。`--verify` は外部の音声認識を使い、`--install` は照合後のマスターと時刻表を反映します。通常の描き直しに再録音は不要です。
