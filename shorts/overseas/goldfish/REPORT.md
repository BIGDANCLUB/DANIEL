画面いっぱいの構図に直した（v2）

# GF-008　ただのガラスの鉢を、金魚の家にする方法

[1080×1920版](../../../_work/overseas/out/GF-008.mp4)・[720×1280版](../../../_work/overseas/out/GF-008_720p.mp4)・[同時刻の新旧比較8組](../../../_work/overseas/out/gf_compare_v1.jpg)・[最初に確認した8場面](../../../_work/overseas/goldfish_v2/layout_check.png)

## 今回の変更

- 茶色の字幕帯、いちばん下の小物の段、上の見出し用の帯を外しました。窓辺でも棚でも、鉢の後ろから画面の下端までが奥行きのある一枚の天板です。えさを与える場面にはえさ入れ、水を扱う場面には計量カップなどを選び、奥行きと左右の位置を変えました。
- 寄りでは水中にカメラを置き、砂利と水草を字幕から離しました。ひれをたたむ場面は、金魚の真下の影と両脇の砂利で底にいることを示しました。71〜72秒は魚を横に向け、上を向いたとき手前の目だけが丸く見える角度にしました。
- ピンクの貝がらを残し、THEN と NOW は同じ大きさの鉢の左右で時間を分けました。鉢を画面幅いっぱいに保ったまま、体の長さを直接比べられます。菌の丸い拡大図も残しました。
- 見出しの高さは第6話と第7話で異なるため、直前の第7話に合わせました。通常の白い見出しは中心の高さ178px、基準85px、黄色の名前は193px、基準73pxです。1語字幕は基準95pxでベースラインは1450px。すべてFigtree 900で、跳ね方、縁の色と太さ、描画の手順は第7話と共通です。長い文字列は左右の安全域に収めています。
- 容量表示だけは3行を上にまとめました。若い金魚用という条件は70px、主の行は94px、リットル表記は72pxです。

## 変更しなかったもの

金魚はA「マーマレード」です。台本、時刻表、概要欄、採用した声、効果音を含むミックスをそのまま使用しました。今回のTTS呼び出しは0回です。v1の動画は[1080版](../../../_work/overseas/out/GF-008_v1.mp4)と[720版](../../../_work/overseas/out/GF-008_v1_720p.mp4)をコピーし、元とバイト単位で照合しました。従来の確認画像12枚は gf_v1_ で始まる名前で残しています。[元ファイルのSHA-256](../../../_work/overseas/goldfish_v2/inputs.sha256)

## 目視と注意点

本番前に代表8場面を並べ、構図を確認しました。書き出した1080版をデコードし、0〜148秒の1秒ごとの149枚をすべて目視しました。48秒付近の緑の粒が水面の上に出ていたので水中に収め、64秒付近で水草が途中で切れないよう重ねる順を変えました。菌の拡大図の下には計量カップを添えました。[この3場面](../../../_work/overseas/goldfish_v2/retouch.jpg)の計157コマを描き直し、全コマを再検査しました。[差し替え後の動画から取り出した絵](../../../_work/overseas/goldfish_v2/recheck.jpg)でも、修正した3か所を確認しました。

[71.00〜72.90秒の58コマ](../../../_work/overseas/goldfish_v2/sign_all.jpg)を拡大し、口を開閉する間も手前の目だけが丸く見えるのを確認しました。[巻き戻しと新旧の比較](../../../_work/overseas/goldfish_v2/details2.jpg)と[スポンジのすすぎ](../../../_work/overseas/goldfish_v2/rinse_v2.jpg)も途中のコマを確認しました。描画は1,473コマと3,300コマを保存した時点で中断し、両方とも続きから再開しました。[16コマの再描画](../../../_work/overseas/goldfish_v2/repeat.json)では保存済みの絵と画素単位で一致しました。

**まだ気になる所**　成長の伏線を保つため、初めの金魚は鉢の幅の約6分の1です。引きでは金魚の表情が小さくなるので、ひれや口の動きは次の寄りで見せます。手前の小物は奥行きを出すため、画面端で一部が切れる構図もあります。字幕の最短表示時間は元の3コマ（0.10秒）のままです。

[冒頭](../../../_work/overseas/out/gf_opening_sheet.jpg)・[ループ](../../../_work/overseas/out/gf_loop_sheet.jpg)・[成長の伏線](../../../_work/overseas/out/gf_clue_sheet.jpg)・[顔と向き](../../../_work/overseas/out/gf_face_sheet.jpg)

1秒ごとの確認画像　[0〜19秒](../../../_work/overseas/out/gf_final_sheet_01.jpg)・[20〜39秒](../../../_work/overseas/out/gf_final_sheet_02.jpg)・[40〜59秒](../../../_work/overseas/out/gf_final_sheet_03.jpg)・[60〜79秒](../../../_work/overseas/out/gf_final_sheet_04.jpg)・[80〜99秒](../../../_work/overseas/out/gf_final_sheet_05.jpg)・[100〜119秒](../../../_work/overseas/out/gf_final_sheet_06.jpg)・[120〜139秒](../../../_work/overseas/out/gf_final_sheet_07.jpg)・[140〜148秒](../../../_work/overseas/out/gf_final_sheet_08.jpg)

## 完成版の計測

映像はH.264、BT.709、yuv420p、30fps。音声はAAC、48kHz、ステレオです。ffprobeで映像、音声、コンテナの尺とコマの表示時刻を照合し、完成版をデコードしてebur128で測りました。

|動画|バイト数|長さ|音量|真のピーク|
|---|---:|---:|---:|---:|
|[1080×1920](../../../_work/overseas/out/GF-008.mp4)|[34,443,232](../../../_work/overseas/goldfish_v2/GF-008_probe.json)|[148.80秒](../../../_work/overseas/goldfish_v2/GF-008_pts.txt)|[-14.0 LUFS](../../../_work/overseas/goldfish_v2/GF-008_levels.txt)|-2.1 dBTP|
|[720×1280](../../../_work/overseas/out/GF-008_720p.mp4)|[16,410,051](../../../_work/overseas/goldfish_v2/GF-008_720p_probe.json)|[148.80秒](../../../_work/overseas/goldfish_v2/GF-008_720p_pts.txt)|[-14.0 LUFS](../../../_work/overseas/goldfish_v2/GF-008_720p_levels.txt)|-2.1 dBTP|

- [新旧の照合](../../../_work/overseas/goldfish_v2/comparison.json)で、v1とv2は各解像度で圧縮後の音声データのSHA-256が一致しました。各コマの記録を照合し、4,464コマで場面、字幕の語と位置、見出しと名前の文言が一致しました。
- 鉢と水槽が映る2,405コマで、容器の投影幅は画面幅の85.6%〜98.4%、中心は画面上端から39.4%〜45.6%です。上から見た鉢では内側の水面を基準にしました。容量表示の1行目は文字が跳ねる間も縁を含む文字枠の高さが主の行の63.6%以上です。
- 全4,464コマで、1語字幕が最大に弾んだときの外接枠に上下左右8px以上の余裕を取り、文字を描く前の背景画素がすべて同色であることを確認しました。字幕と金魚、砂利、水草、道具の重なりは0件です。
- [全コマの集計](../../../_work/overseas/goldfish_v2/verification.json)で、4,464コマ、延べ5,498個の文字枠を検査。金魚と文字、文字同士の重なり、画面外へのはみ出しは0件です。白の字幕は画面高の約74%で、天板または水に直接重ねました。見出しは白、黄色の名前7種類はすべて基準73px、いずれもFigtree 900です。[字幕の記録](../../../_work/overseas/goldfish_v2/text.json)では最短3コマ、3コマの語は92語です。
- 寄りの1,432コマで、金魚の投影幅は最小44.1%、中心の高さは40.1%〜49.9%。最長の場面は2.97秒です。横から見た鉢と水槽では、投影した金魚の頂点と、ガラス内側の目安、水面、砂利の上端を照合しました。
- [黒い面](../../../_work/overseas/goldfish_v2/surfaces.csv)の検出は全4,464コマで0件です。第5話と同じ木の面の再投影と8方向の連結検査を使用。固定カメラの室内2種類について板のマスクを再利用し、毎コマの合成後の色で延べ8,001,795,513画素を検査しました。さらに、元の背景の輪郭、金魚の不透明部分と文字枠を除き、半透明の水やガラスを含む延べ8,468,473,045画素も調べました。RGB全成分が55以下の画素は4,390個で、32画素以上つながったものはありません。
- [画像一覧の抽出記録](../../../_work/overseas/goldfish_v2/review.json)には本編の毎秒のコマと、冒頭33枚、ループ25枚、伏線12枚、顔24枚のコマ番号を収録しました。今回の作業領域と新旧の動画・確認画像、コードを合わせた使用量は約1.41GBです。

## v2の再開と変更

リポジトリの先頭から `bash shorts/overseas/goldfish/run.sh`。この回の音声があればAPIキーは不要です。コマは `_work/overseas/goldfish_v2/frames_gf/` に可逆WebPと検査JSONで保存し、両方がある組だけを再利用します。圧縮は6秒ごとで、新しくなったコマのある区間だけを作り直します。

```bash
cd shorts/overseas/goldfish
export PYTHONDONTWRITEBYTECODE=1 OMP_THREAD_LIMIT=1 OPENBLAS_NUM_THREADS=1
export TMPDIR="$PWD/../../../_work/overseas/goldfish_v2"
python progress.py
python transcript.py
python film.py --resume --jobs 4
python verify.py
python repeat.py
sha256sum --quiet -c "$TMPDIR/inputs.sha256"
python delivery.py --resume
python review.py
python budget.py
python audit_v2.py
```

- 一部の修正なら描画の行を `python film.py --scenes compare volume` または `python film.py --from 3 --to 4.8` に置き換えます。この行には `--resume` を付けません。その後は同じ順で検査、圧縮、一覧作成を行います。
- B、Cで作るには [fish.py](fish.py) の `FISH_STYLE` を1か所変更します。今のコマ一式（identity.txtも含む）、圧縮キャッシュ、完成動画、一覧と見本は別の保存先に退避し、作業領域に空きを確保します。既存の別配役と混ぜると描画前に停止します。録音や時刻表は共通です。
- `python studies.py` で見本を更新し、`python film.py --preview` で各場面を確認します。`python preflight.py 1` は全コマの予備検査です。長い尾や出た目の位置を確認し、上の手順で描きます。最後に一覧画像を目で確認してください。

---

# 初回制作の記録（v1）と共通の台本

## 主役と演出

[3案の比較](../../../_work/overseas/goldfish/look/candidates.png)のうち、A「マーマレード」を選びました。オレンジの体が青い水、白いにごり、緑の水のどれにも映え、冒頭の小さな姿でも扇形の尾が開くのが見えます。紅白で二枚の尾を持つBはリボン、濃い紺で出目のCはインキーです。[3色の水と水槽](../../../_work/overseas/goldfish/look/water.png)・[鉢と道具](../../../_work/overseas/goldfish/look/cast.png)・[歴代の動物と一緒に](../../../_work/overseas/goldfish/look/with_pets.png)

金魚は3Dで、尾の根元から先に向かって遅れて波が伝わります。目の光を動かし、体の向きと胸びれの角度も変えます。室内はこれまでの回と同じ立体描画を使いました。水、鉢、道具、手、掃除係の拡大図は色面と線で描いて重ねています。水面と泡、ガラスの白い光で水中だと分かるようにしました。

小さな貝がらを鉢の右下に置き、鉢の幅に対する金魚の長さを約6分の1から約3分の1まで増やしました。「完璧」の翌朝に試験紙が赤くなります。過去の場面をさかのぼって初めて鉢を囲み、最初と今を並べました。大きな丸鉢でも同じ色が出たあと、横長の水槽、ろ過器の順に進みます。最後は言いかけで窓辺の空の鉢へ戻ります。

## 初回制作時の声と音

**Gemini 3.8 Flash TTS（gemini-3.8-flash-tts）、Orusだけを使用。TTS送信は失敗分を含め4回**。[送信記録](../../../_work/overseas/goldfish/voice/flash/calls.jsonl)

- 1回目はHTTP 503。2回目に[共通の一括収録](../voice_batch.py)で10段落すべてを読ませ、語の時刻で切り分けました。段落ごとの書き起こしで9段落が一致しました。全体の初回認識では cleanup が clean up と分かれています。
- 第9段落の the crew が be cool と認識されたため、この段落だけ取り直しました。3回目は最初の But が So と認識され、4回目で合いました。いずれも自動認識での差です。日次上限には当たっていません。[採用した録音](../../../_work/overseas/goldfish/voice/flash/selected.json)
- 長い間を詰め、音の高さを保って速度を整えました。[編集後の声](../../../_work/overseas/goldfish/voice/flash/Orus.wav)と書き起こしの一般的な指示だけをGemini 3.8 Flashに渡しました。[原稿なしの全編書き起こし](../../../_work/overseas/goldfish/voice/flash/master_asr.txt)で、大文字小文字や句読点を除いた全475語の内容と順番が一致。毎分約192語です。PocketSphinxで編集後の発声に合わせ、[時刻表](timing.json)に音声のSHA-256も記録しました。
- [効果音の一覧](../../../_work/overseas/goldfish/cues.json)に合わせて、水を注ぐ音、泡、えさの着水、ガラスのこすれ、ろ過器の水音、バケツ、ぽちゃんという音、巻き戻しを波形とノイズで合成しました。声の間は効果音を下げます。BGMと録音素材は使っていません。

## 事実と省略したこと

[事実の表](FACTS.md)は変更していません。必須の英文は[概要欄](DESCRIPTION.md)と音声の両方に入れました。

- [PetMDの飼育案内](https://www.petmd.com/fish/goldfish-care-sheet)では20ガロン以上は若い個体1匹を迎える目安です。画面に「FOR A YOUNG GOLDFISH」を添え、容量の数字は1場面だけにしました。成長後に必要な広さは種類や数で変わります。
- 鉢の小ささ、食べ残し、部分換水、ろ材のすすぎは[RSPCA Australia](https://kb.rspca.org.au/categories/companion-animals/fish/how-should-i-care-for-my-goldfish)も確認しました。金魚がすぐ動き出すところや、ひれを閉じるタイミングは物語の演出です。[MSD獣医マニュアル](https://www.msdvetmanual.com/multimedia/table/common-environmental-hazards-for-fish)も参照し、水面でのぱくぱくは “can be a sign” とし、水を調べること、具合が悪そうなら水生動物の獣医師に相談することを伝えます。
- [英国RSPCAの立ち上げ手順](https://science.rspca.org.uk/en/web/rspca/adviceandwelfare/pets/fish/environment)も確認しました。魚を入れずに菌を育てる方法は、準備期間と検査の大切さに絞りました。菌の導入や水質の数値、引っ越し時の水合わせの具体的な手順は省略しています。試験紙の赤と緑は説明用です。実際には検査用品ごとの色見本と手順に従います。

## v1の見直しと注意点

- 水位を下げるところ、食べ残しが沈むところ、ひれをたたんでから開くところは[最初の動き](../../../_work/overseas/goldfish/checks1.jpg)と[掃除の動き](../../../_work/overseas/goldfish/checks2.jpg)で、口の動きと上からの回転は[水面と顔](../../../_work/overseas/goldfish/checks3.jpg)で間のコマも見ました。これらは調整中の画像です。
- 運び込む台の位置と、スポンジで隠れていた蛇口の下の×印を修正しました。水槽の大きさに若い金魚用という見出しを足し、成長の比較は左右同じ高さの台の上に置いて THEN と NOW を付けました。貝がらが二つに見えないよう本の上の飾りを鉛筆に変更しました。
- 黒い面の検査で暗い点が多かった[尾びれ](../../../_work/overseas/goldfish/dark1433.png)、[ほお](../../../_work/overseas/goldfish/dark1869.png)、[おなか](../../../_work/overseas/goldfish/dark781.png)を拡大し、金魚と背景の境目の線だと確認しました。
- 声の確認は自動認識です。人の耳による発音・抑揚の評価はしていません。字幕が0.10秒で替わる部分があり、消音で読むと速く感じます。冒頭など成長を比べる引きの絵では、金魚が寄りより小さくなります。
- 水草や石の多くは泳ぐ面の奥に配置しています。立体の魚と平面で描いた小物の接触、上からの回転、左右の比較、コマとコマの間は目視を併用しました。全ての物体間で三次元の衝突判定をしたわけではありません。全編を検査した配役はAです。
- 描画は2,249コマと3,834コマを保存した時点で2回中断し、いずれも続きから再開しました。途中の圧縮も再開しています。今回の作業で既存の回の動画やコマを消していません。

### 完成動画の見直し

1080版から1秒ごとに取り出した149枚をすべて目視し、台本と発声時刻に照らして構図、金魚の位置、文字、水の色を確認しました。スポンジの下端がバケツの手前に突き出して見えたので、手前の縁で隠しました。前半の菌の説明では、その時点で鉢の中にある砂利を拡大するようにしました。該当する5場面（bacteria、dirty、scrub、swish、used）の計231コマを描き直し、圧縮し直した区間を再確認しました。[すすぎの動き](../../../_work/overseas/goldfish/rinse.jpg)・[再描画した16コマの画素一致の記録](../../../_work/overseas/goldfish/repeat.json)

|1秒ごとの画像|確認したところ|
|---|---|
|[0〜19秒](../../../_work/overseas/out/gf_v1_final_sheet_01.jpg)|3秒で貝がらのそばの鉢に小さな金魚が登場。たたんだひれが処理済みの水で開く。|
|[20〜39秒](../../../_work/overseas/out/gf_v1_final_sheet_02.jpg)|白くにごっても食べ残しと金魚が見える。37秒で砂利から菌の拡大図へ。|
|[40〜59秒](../../../_work/overseas/out/gf_v1_final_sheet_03.jpg)|部分換水と水温合わせ。日なたでは緑がかり、台を移して上からの絵へ。|
|[60〜79秒](../../../_work/overseas/out/gf_v1_final_sheet_04.jpg)|「完璧」の翌朝の口の動きと赤い試験紙。巻き戻したあとに初めて鉢を囲む。|
|[80〜99秒](../../../_work/overseas/out/gf_v1_final_sheet_05.jpg)|同じ鉢で成長を比較。大きな鉢でも試験紙は赤。水槽の容量と若い金魚用という条件を一緒に表示。|
|[100〜119秒](../../../_work/overseas/out/gf_v1_final_sheet_06.jpg)|魚のいない水槽と、待つ間の鉢の水かえを区別。検査後は水槽の中ほどを泳ぐ。|
|[120〜139秒](../../../_work/overseas/out/gf_v1_final_sheet_07.jpg)|蛇口の下の×印、バケツでのすすぎ、今日できることの振り返り。|
|[140〜148秒](../../../_work/overseas/out/gf_v1_final_sheet_08.jpg)|注意書きに合わせて水質検査と金魚の顔を見せ、窓辺の鉢に戻る。|

[冒頭](../../../_work/overseas/out/gf_v1_opening_sheet.jpg)と[ループ](../../../_work/overseas/out/gf_v1_loop_sheet.jpg)は0.25秒に最も近いコマで確認しました。[成長の伏線](../../../_work/overseas/out/gf_v1_clue_sheet.jpg)と[顔の向き](../../../_work/overseas/out/gf_v1_face_sheet.jpg)も別に並べました。

## 台本と日本語の意味

開始は映像の切り替え時刻です。右端は [FACTS.md](FACTS.md) の項目です。場面名は部分再描画の指定にも使えます。日本語の作画指示、見出し、黄色の名前は [script.py](script.py) にあります。

|開始秒|場面|英語|日本語の意味|FACTS|
|---:|---|---|---|---|
|0.00|plain|Even a plain glass bowl,|ただのガラスの鉢でも、|6|
|1.67|pour|once you fill it with water,|水を入れれば、|1|
|3.00|home|is already a goldfish home.|もう金魚の家です。|6,13|
|4.77|fins|But watch his fins.|でも、ひれを見て。|1|
|6.13|low|Folded tight. He's sitting at the bottom.|たたんで、底でじっとしています。|1|
|8.27|tap|Straight from the tap?|蛇口からそのまま？|1|
|9.20|chlorine|Chlorine and chloramine can hurt him.|塩素やクロラミンはこの子に有害です。|1|
|10.97|condition|So add water conditioner before the water goes in.|入れる前にカルキぬきを使います。|1|
|13.50|spread|Same tap. That tail opens wide!|同じ蛇口。ほら、尾びれが開いた！|1|
|15.47|treat|Treat the tap water.|水道水は先に処理します。|1|
|16.53|rain|But now it's raining breakfast.|でも今度は朝ごはんの雨。|2|
|18.70|sink|One bite. The gravel gets the rest.|ひと口食べて、残りは砂利のごはん。|2|
|20.80|cloud|The water turns cloudy.|水が白くにごってきた。|2|
|22.13|net|Scoop out the leftovers.|残りをすくいます。|2|
|23.67|pinch|Next time, just a tiny pinch.|次はほんのひとつまみ。|2|
|25.70|bite|Only what he can finish in a minute or two.|一、二分で食べきれる分だけ。|2|
|27.57|none|Anything for the gravel?|砂利の分は？|2|
|28.63|tiny|Nothing. A tiny pinch.|なし。ひとつまみです。|2|
|30.43|empty|But what about that cloudy water?|でも、あのにごった水は？|3|
|32.30|drain|Dump it all out? Scrub everything shiny?|全部流して、ぴかぴかに磨く？|3|
|34.30|back|Back he goes. Fins folded again.|もどすと、またひれが閉じました。|3|
|36.37|bacteria|That can wash away helpful bacteria.|それでは役立つ菌を失うこともあります。|3|
|38.13|quarter|So make regular partial changes.|だから定期的に水の一部だけをかえます。|3|
|40.43|part|About a quarter.|目安は四分の一ほど。|3|
|41.17|temp|Treat the fresh water and match the temperature.|新しい水は処理して温度を合わせます。|1,3|
|43.30|refill|Same cleanup. He keeps swimming.|同じ掃除でも、今度は泳いだまま。|3|
|44.77|partial|A partial change.|一部だけ水かえ。|3|
|45.87|sun|But here comes the sun.|でも午後の日差しが来ました。|4|
|47.47|hot|Direct sunlight warms the water.|直射日光で水が温まります。|4|
|49.17|gulp|Watch his mouth.|口を見て。|4,8|
|49.93|stand|So find a sturdy stand,|そこで、しっかりした台を探します。|4|
|51.73|away|away from direct sunlight and heaters.|直射日光と暖房から離れた場所です。|4|
|53.57|afternoon|Same afternoon. A nice slow lap.|同じ午後。のんびりひと回り。|4|
|55.73|shade|Out of the sun.|日なたを避けます。|4|
|56.63|round|But where to?|でもどこへ行こう？|5,13|
|58.03|orbit|Around and around and around.|ぐるぐる、ぐるぐる。|5|
|60.23|garden|So add some plants and smooth stones.|水草となめらかな石を加えます。|5|
|62.27|under|Same lap? Under a leaf,|同じ道かな？ 葉の下をくぐって、|5|
|63.53|peck|a peck at a pebble,|小石をつついて、|5|
|64.53|rest|then a shady parking spot.|葉陰でひと休み。|5|
|65.67|explore|Somewhere to explore.|探検できる場所です。|5|
|66.70|perfect|There. Perfect.|よし、これで完璧。|1,2,3,4,5|
|67.83|morning|So why is he gasping at the surface|じゃあ、なぜ水面でぱくぱくしているの？|8|
|70.23|dawn|the next morning?|翌朝に？|8|
|71.10|sign|That can be a sign of low oxygen,|酸素が足りないしるしかも。|8|
|72.93|ill|poor water quality, or even illness.|水の汚れや病気のこともあります。|8|
|75.43|test|Test the water first.|まず水を調べます。|8|
|76.53|red|See that color?|この色、見える？|8|
|77.40|rewind|Rewind. What never changed?|巻き戻そう。ずっと変わらなかったものは？|6,13|
|79.10|ring|The bowl.|鉢です。|6|
|79.87|compare|Look how much he grew!|こんなに大きくなったよ！|13|
|80.90|small|A fishbowl is too small.|金魚鉢では小さすぎます。|6,13|
|82.93|big|A bigger bowl?|大きい鉢なら？|6,7|
|83.93|neck|That narrow surface still limits oxygen exchange.|酸素が入る水面はまだ狭い。|7|
|86.33|waste|Goldfish make a lot of waste.|金魚が出す汚れはたくさん。|7|
|87.77|ammonia|Ammonia builds up. Same color.|アンモニアがたまって、また同じ色。|7,8|
|89.50|wide|Try a long rectangular tank.|そこで、横に長い四角い水槽を用意。|6,9|
|91.23|surface|Much more surface area.|水面がこんなに広い。|7,9|
|92.50|volume|For one goldfish, at least twenty gallons.|一匹なら少なくとも二十ガロンから。|9|
|94.60|bigger|Bigger is better.|大きいほどいいです。|9|
|95.73|install|But who handles the waste? Add a filter.|でも汚れは誰が片づける？ ろ過器をつけます。|7,10|
|97.70|crew|Inside the sponge? A tiny cleaning crew.|スポンジの中には小さな掃除係。|10|
|99.90|breakdown|Helpful bacteria break down ammonia and nitrite.|役立つ菌がアンモニアと亜硝酸を分解します。|10|
|102.43|cycle|That takes time.|それには時間がかかります。|12|
|103.27|weeks|Cycle the tank without fish, running the filter for weeks.|魚を入れずに数週間ろ過器を回し、水槽を立ち上げます。|12|
|106.23|often|Test often for ammonia and nitrite.|アンモニアと亜硝酸をこまめに調べて。|12|
|108.43|wait|Meanwhile, keep him here,|その間、この子は今の場所で、|12|
|109.80|changes|with frequent partial water changes.|こまめに一部ずつ水かえします。|3,12|
|111.93|ready|Move him only when tests show it's safe.|いつ安全に引っ越せるか、検査で決めます。|12|
|113.93|move|In he goes.|お引っ越しです。|12|
|114.83|glide|Same morning light. He glides|同じ朝の光。すいすい、|8,10|
|116.33|middle|right through the middle.|真ん中を通っていきます。|8,10|
|117.30|filter|That's the filter.|これがろ過器です。|10|
|118.43|dirty|But when the sponge gets dirty,|でもスポンジが汚れたら、|11|
|120.00|scrub|Scrub it under the tap?|蛇口でごしごし？|11|
|121.43|stop|Wait! The crew!|待って、掃除係のことを思い出して。|10,11|
|122.97|swish|Gently swish it in tank water|水槽の水でそっとゆすぎます。|11|
|124.70|used|from your water change.|水かえで取り出した水です。|11|
|125.90|save|Don't scrub the sponge.|スポンジはこすりません。|11|
|127.43|today|Starting today?|今日できることは？|1,2,3,4,8|
|128.33|checktap|Always treat tap water.|水道水は必ず処理。|1|
|129.90|checkfeed|Feed a tiny pinch.|えさはひとつまみ。|2|
|130.90|checkpart|Make partial changes.|水かえは一部だけ。|3|
|132.30|checksun|Avoid direct sunlight.|直射日光は避けます。|4|
|133.50|checktest|Test the water.|水を調べて。|8,12|
|134.60|checkbowl|Still using a bowl?|まだ鉢で飼っているなら、|6|
|135.60|plan|Start preparing a roomy tank with a filter.|広い水槽とろ過器の準備を始めましょう。|6,9,10,12|
|137.97|simple|This is a simplified animation.|これは簡略化したアニメです。|6,9|
|139.57|depends|Tank size depends on the type and number of goldfish,|水槽の大きさは金魚の種類と数で変わります。|9,13|
|142.17|better|and bigger is better.|大きいほどいいです。|9|
|143.80|vet|Test your water, and ask an aquatic vet|水を調べ、水生動物の獣医さんに相談を。|8,12|
|145.77|unwell|if your fish seems unwell.|金魚の具合が悪そうなときは。|8|
|147.53|loop|And it all started with...|そういえば、すべての始まりは…|6|
