# DH-001 第4版　木箱から犬小屋へ

[コーギーの比較](../../../_work/overseas/doghouse_look2/candidates.png) ・ [ハムスターと並べた絵](../../../_work/overseas/doghouse_look2/with_hamster.png) ・ [題名と概要欄](DESCRIPTION.md) ・ [第3版の記録](../../../_work/overseas/doghouse_v4/v3/REPORT.md)

## 完成動画

|動画|大きさ|容量|映像と音声の長さ|音量|真のピーク|
|---|---|---|---|---|---|
|[本番](../../../_work/overseas/out/DH-001.mp4)|1080 × 1920|85,141,113 バイト|168.800 秒|−14.1 LUFS|−1.9 dBTP|
|[720版](../../../_work/overseas/out/DH-001_720p.mp4)|720 × 1280|43,250,406 バイト|168.800 秒|−14.1 LUFS|−1.9 dBTP|

毎秒30コマ、計5,064コマです。第3版の[本番](../../../_work/overseas/out/DH-001_v3.mp4)と[720版](../../../_work/overseas/out/DH-001_v3_720p.mp4)は先に改名し、元のファイルとSHA-256が一致することを確認しました。第1版も残しています。

## コーギー

[A まんまる](../../../_work/overseas/doghouse_look2/A_sheet.png)を選びました。横からも手前の目の光が見え、あごをのせるとほおが前足にかぶります。ハムスター A と並べても、丸いほおと小さな口のバランスが近い案です。[B 子犬顔](../../../_work/overseas/doghouse_look2/B_sheet.png)は一番大きな目と短い鼻先、[C ふわふわ](../../../_work/overseas/doghouse_look2/C_sheet.png)は明るい毛色と多めの毛の房が特徴です。

- A は頭の横半径を 121 mm から 150 mm に、目の横半径を 22 mm から 36 mm にしました。黒目の光は大小3点です。白い鼻筋を丸く、胴を太く、足先を丸くし、ほお・胸・おしりに毛の房を付けました。首輪と札も体に合わせました。
- まばたき、鼻と耳の小さな動き、首の傾き、しっぽの振り、頭の伸び縮みを重ねました。笑うと目を細めて舌を出し、驚くと耳を立て、寒いとまゆを下げます。寝床のアップと真上からの絵は別々に頭を起こし、寝顔が胴や首輪の陰に入らないようにしました。
- 入口・毛布のすみ・仕切りのそばと水入れで、頭を大きくした分だけ位置や高さを調整しました。風の山場は第3版と同じ 110.27〜148.85 秒です。静まった瞬間にカメラを下げ、風向きが変わると真上に戻し、風が壁に当たった後は寝顔に寄ります。

## 文の変更すべて

|場所|第3版|第4版|
|---|---|---|
|冒頭|Our corgi trots through a door cut smack in the middle of a huge wooden box. There. A doghouse!|Even a big wooden box, once you cut a door in the middle, is already a doghouse.|
|最初の問題|Then the first frost hits.|But then the first frost hits.|
|最後|And to think it all started when...|And to think...|
|概要欄の最初|Our corgi has a wooden box big enough to stretch out in and a door right in the middle.|Even a big wooden box, once you cut a door in the middle, is already a doghouse. But then the first frost hits, and our corgi is shivering.|

最初の木箱を正面から見せ、2.13〜2.84 秒に中央を切り、犬が入ったところで 4.36 秒にきらめきを入れます。4.98 秒の But で初霜の夜です。167.57 秒の And to think... で入口のない箱に戻ります。台本内の日本語の絵の指示も、冒頭2行を「大きな箱のまん中からコーギーが入る。」「上から見ると広々。」から「大きな木箱のまん中に入口を切る。」「コーギーが入って、きらり。」に変更しました。話の順番と残りの文はそのままです。題名、注意書き、ハッシュタグは保ちました。画面に出す寸法は床上げの「2 in+」「5 cm+」だけです。[事実と注意書きの基準](FACTS.md)

## 声と効果音

[冒頭の63語](../../../_work/overseas/voice/00-06_f6e7916_0.txt)と[最後の3語](../../../_work/overseas/voice/69-69_57873d2_1.txt)だけを以前と同じ Gemini TTS の Orus で収録しました。最後は前の文の高さに近い2回目を選びました。音程を保って速さを調整し、PocketSphinx で[語の時刻](timing.json)を取り直しました。第3版の音声の 18.64〜167.51 秒はサンプル単位で同じです。24 kHz で、先頭を0とした 447,360 以上 4,020,240 未満の範囲です。

[全編を原稿なしで書き起こした結果](../../../_work/overseas/voice/master_asr.txt)は、大文字・句読点と複合語の表記をそろえると、全555語が台本と一致しました。[声の測定記録](../../../_work/overseas/doghouse_v4/voice.log)では、冒頭と続く段落が毎分202語と197語、実効値 −17.09 と −17.11 dBFS、音高の中央値が134 と129 Hzです。屋内へ呼ぶ文と言いかけは毎分188語と146語、−17.10 と −16.87 dBFS、153 と147 Hzでした。言いかけにはループ前の間を含めています。

BGM はありません。[効果音の時刻](../../../_work/overseas/doghouse_v4/cues.json)は新しい声と動きから作り直しました。冒頭では木をひく音を5回、切り終わりに木の音、犬が振り返るところに短いきらめきの音を入れました。全編の着地音は132回です。

## 数値で確かめたこと

- [1080版の仕様](../../../_work/overseas/doghouse_v4/DH-001_probe.json)・[音量](../../../_work/overseas/doghouse_v4/DH-001_levels.txt) ／ [720版の仕様](../../../_work/overseas/doghouse_v4/DH-001_720p_probe.json)・[音量](../../../_work/overseas/doghouse_v4/DH-001_720p_levels.txt)　どちらも H.264、yuv420p、BT.709、faststart、AAC 48 kHz ステレオです。ffprobe で映像、音声、動画全体の長さが一致し、表示時刻に抜けも重複もないことを確認しました。音量と真のピークは完成した各動画から ebur128 で測定しました。圧縮前の音とAACを1秒ごとに比べた相関は、左右とも最低0.9981でした。
- [字幕の検査](../../../_work/overseas/doghouse_v4/text.json)・[重なりの検査](../../../_work/overseas/doghouse_v4/review.log)　全5,064コマで台本の順と表示語が一致しました。Figtree 900 で、白い字幕は1語ずつ、白い見出しと黄色の名前は基本85 pxです。犬小屋の字幕だけ、語の始まりを前後に調整して最低3コマを確保しました。555語のうち113語が3コマです。文字がいちばん大きくはずむときの範囲で、画面外へのはみ出し、文字どうしの重なり、耳を含めた頭との重なりは0件でした。
- [突き抜けと足のずれ](../../../_work/overseas/doghouse_v4/verified.log)・[全コマの数値](../../../_work/overseas/doghouse_v4/contact30.json)　犬の表面と壁、敷居、床、屋根、仕切り、幕、毛布、器、氷の位置と、屋根の支え棒と周囲のすきまを調べました。0.1 mmを超える突き抜けは0件です。器のふちとの最小のすきまは4.24 mm、氷は4.74 mmです。舌先が液体の水に入る動きは残しました。カットの切り替えを除き、着地した足の水平のずれは1コマあたり最大0.027 mm未満でした。
- [モデルの検査](../../../_work/overseas/doghouse_v4/rig_tests.json)　NOW、A、B、Cで歩行、伏せ、幕を押す動きなど15種類を各3時点で組み立て、頂点の数値と面の番号を検査しました。全編の描画と接触検査を行ったのはAです。冒頭、水、廊下、最後などから[24コマ](../../../_work/overseas/doghouse_v4/repro.log)を再描画し、保存した字幕合成前の画像と全画素が一致することも確認しました。

## 書き出した映像の確認

1080版を復号し、0〜168秒を1秒ごとに抜き出した169コマで、字幕、顔、物の前後、ナレーションの内容と動きを見比べました。

|秒|確認したこと|
|---|---|
|[0〜19](../../../_work/overseas/out/dh_final_sheet_01.jpg)|中央に入口ができ、入った犬が振り返ってから夜に切り替わります。壁を寄せた後も中で立つ、回る、伏せる、伸びる動きが見えます。|
|[20〜39](../../../_work/overseas/out/dh_final_sheet_02.jpg)|ぬれた床とブロック、水が抜ける向き、屋根の水滴が頭に当たる瞬間、傾けた後の流れを確認しました。寸法の2段は足に重なりません。|
|[40〜59](../../../_work/overseas/out/dh_final_sheet_03.jpg)|赤い毛布がぬれて青く凍り、わらに替わります。掘るときは目が見え、丸まると目を閉じます。外へ出ると散ったわらが残ります。|
|[60〜79](../../../_work/overseas/out/dh_final_sheet_04.jpg)|敷居を越えてからあごをのせます。氷に近づいて離れる舌、保護管、液体の水を飲む動きを順に確認しました。|
|[80〜99](../../../_work/overseas/out/dh_final_sheet_05.jpg)|熱の逃げる壁を赤丸で示し、断熱材に内張りを重ねます。水滴が顔に当たり、通気口が開きます。字幕が左へ動く所も読めます。|
|[100〜119](../../../_work/overseas/out/dh_final_sheet_06.jpg)|手の届かない奥、開く屋根、支え棒が見えます。雪が中央を抜ける絵から小屋の向きを変える絵につながります。|
|[120〜139](../../../_work/overseas/out/dh_final_sheet_07.jpg)|風向きの変化、鼻で押す幕、図面、端に移る入口を確認しました。廊下を歩く犬の両目が真上から見えます。|
|[140〜159](../../../_work/overseas/out/dh_final_sheet_08.jpg)|足あとと風が分かれ、壁で風が曲がり、眠る顔に寄ります。夏の木陰と、幕を外した入口での昼寝から冬の振り返りへ切り替わります。|
|[160〜168](../../../_work/overseas/out/dh_final_sheet_09.jpg)|すぐにできる工夫の後で、氷点下では屋内へ入れるよう呼びかけ、犬も家へ向かいます。最後の木箱に入口はありません。|

[冒頭33コマ](../../../_work/overseas/out/dh_opening_sheet.jpg)と[前後をつないだ25コマ](../../../_work/overseas/out/dh_loop_sheet.jpg)は0.25秒刻みで最も近いコマを使いました。[横顔など24コマ](../../../_work/overseas/out/dh_side_sheet.jpg)は頭の位置から大きく切り出し、目と鼻の離れ方、耳と入口、真上からの目の光、丸まった寝顔を見ました。

### 確認中に直した所

- 全編を描き直したうえで、[339コマ](../../../_work/overseas/doghouse_v4/revised.json)を差し替えました。冒頭に一度こちらを見るしぐさを加え、飲むときはカメラを器側に回しました。127秒台の DOOR FLAP の文字と耳の範囲が3コマ重なったので、絵を少し下げました。器を囲む赤丸も早めに消しました。
- 初回の書き出しでは、廊下を真上から見ると目が細い線に見えました。掘る所と廊下で頭を起こす動きに変え、最後の振り返りを含めて[289コマ](../../../_work/overseas/doghouse_v4/polish.json)を描き直しました。わらの赤丸は犬が通った後に出し、断熱の赤丸は壁に寄せて細くしました。

### まだ気になる所

- 胸を張るときは入口の上枠に耳の先が少し隠れます。幕を押すときと家へ戻るときは背中を見せます。水の接写は氷と舌先を大きく見せるため、胴の後ろが画面の左へ出ます。
- 短い語は最短0.1秒です。無音で字幕だけを追うと速い所があります。声は原稿なしの書き起こしと音高・速さ・音量で確認しました。聞き比べによる声質の評価はしていません。
- 接触検査は主要な面と部品を対象にしています。わら1本ずつや雪の粒までは判定していません。図面と風の矢印は仕組みを示す略図です。気候や犬に応じて寸法が変わること、氷点下では屋内に入れることを概要欄にも残しました。

## チャンネル画像とハムスター

- [アイコン3案](../channel/preview_icons.png)とバナーの[A 設計図](../channel/preview_banner_A.png)、[B 夏の庭](../channel/preview_banner_B.png)、[C 間取り](../channel/preview_banner_C.png)を同じコーギーで描き直しました。旧画像10枚は先に [v1](../channel/v1/) に移し、移動の前後でハッシュが一致しました。アイコンBでは入口を広くし、Cでは鉛筆の先まで見えるよう角度を調整しました。バナーCの寝顔は風よけの場面に合わせました。
- [チャンネル画像の検査](../../../_work/overseas/doghouse_v4/art.log)では、800 × 800の丸い枠に両耳が入り、2560 × 1440の中央1235 × 338に顔と文字が入りました。48 pxの丸い表示と、テレビ、パソコン、スマホでの切り抜きも確認しました。小さくても舌と首の傾きが分かるアイコンCと、設計図から完成までを見せるバナーAがおすすめです。
- ハムスター側のファイルは変更していません。HM-002の42.00秒（0始まりで1260番）を `finish_hm.py` の `draw` と `captions` で再描画し、[保存してある本番画像と比較](../../../_work/overseas/doghouse_v4/hamster.log)しました。字幕を含めて1080 × 1920の全画素が一致しました。

## 作り直しと中断からの再開

保存済みの声を使う場合はリポジトリの先頭から実行します。Python、NumPy、Pillow、g++、OpenMP、FFmpeg、ffprobe を使用します。

```bash
cd shorts/overseas/doghouse
export OPENBLAS_NUM_THREADS=1 OMP_THREAD_LIMIT=1 PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/../../../_work/overseas/doghouse_v4"
python mix.py
python film.py --width 1080 --fps 30 --jobs 4 --resume
python proof.py 30 --jobs 2 --resume
python final.py --resume
python review.py
```

コマは `_work/overseas/frames_dh_v4/` に、検査記録と6秒ずつの圧縮結果は `_work/overseas/doghouse_v4/` に残ります。描画中は別の端末で同じ環境を使い、`python final.py --resume --wait --cache-only` を実行すると、そろった区間から圧縮できます。特定の区間を直すには例えば `python film.py --width 1080 --fps 30 --jobs 4 --from 70 --to 72` で70秒以上72秒未満を上書きし、接触検査、圧縮、確認をもう一度実行します。

別案にするには `pup.py` の `DOG_STYLE` を `"B"`、`"C"` または `"NOW"` に変更します。現在の動画と一覧、コマのフォルダを未使用の別名で保管し、上の手順を最初から実行してください。別のモデルのコマが混じらないように、モデルの設定と保存済みの設定が違うと描画を止めます。切り替え後も、耳や鼻先と周囲のすきまを必ず再確認してください。

声を組み直す場合は、第3版の保存音声・時刻表と録音済みテイクを使い `python voice_v4.py --verify` を先に実行します。PocketSphinx と praat-parselmouth が必要です。新規収録と書き起こしには GEMINI_API_KEY を使います。比較画像は `python look2.py` で作れます。チャンネル画像の再作成は[こちらの手順](../channel/README.md)です。
