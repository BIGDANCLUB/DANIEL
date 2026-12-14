# BF-003　ただの毛布を、秘密基地にする方法

## 完成動画と検査結果

|動画|容量|長さ|平均ラウドネス|真のピーク|検査記録|
|---|---:|---:|---:|---:|---|
|[1080 × 1920](../../../_work/overseas/out/BF-003.mp4)|28.61 MB|59.000秒|−14.1 LUFS|−2.0 dBTP|[ffprobe](../../../_work/overseas/fort/BF-003_probe.json)・[ebur128](../../../_work/overseas/fort/BF-003_levels.txt)|
|[720 × 1280](../../../_work/overseas/out/BF-003_720p.mp4)|10.50 MB|59.000秒|−14.1 LUFS|−2.0 dBTP|[ffprobe](../../../_work/overseas/fort/BF-003_720p_probe.json)・[ebur128](../../../_work/overseas/fort/BF-003_720p_levels.txt)|

両方とも30 fps、1,770コマです。映像は H.264、BT.709、yuv420p、音声は AAC ステレオ、48 kHz です。再生に必要な情報をファイルの先頭に置きました。全コマの表示時刻に抜けや重複はなく、映像と音声はともに59秒との差が1ミリ秒未満です。完成動画の音を元のミックスと左右別に1秒ずつ照合し、相関係数の最低値は0.99838でした。[最終検査の記録](../../../_work/overseas/fort/final_delivery.log)

[3案](../../../_work/overseas/fort/look/candidates.png) ・ [夜の照明](../../../_work/overseas/fort/look/dark_test.png) ・ [動物と並べた絵](../../../_work/overseas/fort/look/with_pets.png) ・ [公開用の文](DESCRIPTION.md) ・ [睡眠の資料](FACTS.md)

## 採用した案

[A](../../../_work/overseas/fort/look/A_sheet.png) は茶色のくせ毛とそばかす、緑の星柄です。ゲームの光が当たってもまゆと口元がはっきりし、犬を抱いたときの緑のそでが毛色からよく分かれます。[B](../../../_work/overseas/fort/look/B_sheet.png) は黒い巻き毛と黄色、[C](../../../_work/overseas/fort/look/C_sheet.png) ははねた赤毛と紫、笑うと見える前歯のすき間です。同じ骨組みで3案を描きました。コーギーは DH-001 の A です。

## 参考作との関係

- 寝る時間のゲーム、光、音、ドア、寝たふり中の失敗、動かない身代わりの順です。親には初めから分かっていて、気づけば朝。ゲームは最初の面のまま。言いかけて夜の毛布へ戻ります。
- 参考動画の映像は未入手です。指示書の筋をもとに英語を書き下ろしました。冒頭の一文は伏せた犬と月で夜だと分かるので、もぐる動作だけに短くしました。名前や性別は出しません。
- くつ下を手にはめ、コードのないヘッドホンを使います。輪をくぐるはずの芽が落ちるゲームと、オレンジの丸いゲーム機を作りました。星柄の上着をもらったくまには縫い目とボタンの目があります。身代わりに本物の寝息を足すのは、最初から足もとにいた犬です。犬が自分で入るところを見せました。
- 毛布は赤系と濃い青の2枚で、曲面に折り目とへりを付けました。出入口を広く残し、頭のある側からのカットで顔と開き口を見せています。親は廊下の影、スリッパ、毛布をかけ直す手で表現しました。参考作に特有の食べ物、袖の仕掛け、風船、猫、攻略本などは使っていません。
- 映像では5つの工夫が4.27、12.27、19.33、26.67、34.67秒に始まり、42.67秒で種明かしに移ります。各区間は8.00、7.07、7.33、8.00、8.00秒です。最初の書き出しでは3区間が8秒を少し超えたため、[場面の切り替え](timeline.py)を発話の前後に最大0.3秒動かし、声と白い1語字幕はそのままにしました。

## 英語全文と意味

|開始秒（発話）|英語|日本語の意味|
|---:|---|---|
|0.06|Even a plain blanket,|ただの毛布だって、|
|1.15|once you crawl under it,|もぐり込めば、|
|2.36|is already a secret base.|もう秘密基地の完成。|
|4.25|But switch on a game,|でもゲームの電源を入れると、|
|5.41|and the whole bed glows like a giant nightlight.|ベッドが丸ごと、巨大な常夜灯みたいに光っちゃう。|
|8.46|So add a dark blanket on top.|そこで上に濃い色の毛布をもう1枚。|
|10.31|Lights out! That's the blackout layer.|消えた！ これが遮光用の一枚。|
|12.52|But those buttons!|でも、あのボタンの音！|
|13.60|You can hear every click down the hall.|カチッと鳴るたび、廊下の向こうまで聞こえる。|
|15.40|So, headphones for the game,|そこでゲームにはヘッドホン、|
|16.66|socks for the hands.|手にはくつ下。|
|17.74|Hear anything? Silent mode.|何か聞こえる？ 消音モードだ。|
|19.34|But here come footsteps.|でも足音が近づいてくる。|
|20.65|Mom opens the door.|ママがドアを開けた。|
|21.68|So, head on the pillow.|そこで頭を枕に。|
|22.95|Eyes shut. Nice slow breaths.|目を閉じて。ゆっくり息をして。|
|25.01|That's playing possum.|これぞ寝たふり。|
|26.37|But who hits jump?|でもジャンプのボタンは誰が押すの？|
|28.03|Nobody. There goes another life.|誰も押さない。ああ、また残りのハートが一つ減った。|
|30.02|So put the pajama top on a teddy bear.|そこで、くまのぬいぐるみにパジャマの上着を着せる。|
|32.45|Back to the game! Meet the decoy.|ゲーム再開！ こちらが身代わりです。|
|34.46|But Mom's watching. That bear hasn't moved an inch.|でもママが見てる。くまがぴくりとも動かない。|
|37.23|So leave a gap at the foot of the bed.|そこで、ベッドの足もとをちょっと開けておく。|
|38.76|In comes the corgi.|コーギーが入ってきた。|
|39.97|Real breaths. Real snores.|本物の寝息。本物のいびき。|
|41.53|A live decoy!|生きた身代わりだ！|
|42.89|Mom tucks in the bear.|ママがくまに毛布をかけ直す。|
|44.23|Good night, you two.|「おやすみ、ふたりとも」|
|45.16|Wait. Mom knew the whole time!|待って。ママ、初めから知ってたの？|
|46.69|Now it's dark. It's quiet.|すっかり暗くて、静か。|
|48.56|Slow breaths. One warm, fluffy dog.|ゆっくりした寝息。あったかくて、ふわふわの犬が一匹。|
|51.72|Turns out the perfect secret base makes a pretty great bed.|完璧な秘密基地は、なんとも居心地のいい寝床だった。|
|54.79|Morning already?|もう朝？|
|56.00|Still on level one.|まだレベル1。|
|57.08|So tonight, for real this time...|じゃあ今夜こそ、今度こそ……|

## 声と効果音

[台本](script.py) を4段落に分け、第1話と同じ方法で、英語の本文だけを渡して Gemini TTS の Orus を録音しました。モデルは gemini-3.8-flash-tts です。2段落目の初回認識では足音の前の But が抜けました。3段落目の初回は pyjama という表記でした。両方とも録り直した音を使いました。4段落目は Goodnight を Good night と同じ読みとして、最初のテイクを使いました。[収録履歴](../../../_work/overseas/fort/record.log)

長い無音を詰めて音程を保ったまま段落単位で速さを調整し、PocketSphinx で[語の時刻](timing.json)を取り直しました。完成した[声](../../../_work/overseas/fort/voice/Orus.wav)は59.00秒、毎分約193語です。[原稿なしの全編の書き起こし](../../../_work/overseas/fort/voice/master_asr.txt)は、大文字、句読点、night light と nightlight の表記をそろえると全190語が台本に一致しました。[計測記録](../../../_work/overseas/fort/master.log)

BGM はありません。毛布のこすれ、ボタンの押し戻し、ゲームの短い電子音、スリッパ、ドア、犬の足音・寝息・いびきを合成しました。声が出ると効果音を最大3 dB下げます。[音の種類と時刻](../../../_work/overseas/fort/cues.json)

## 描画と確認

- 初期テストで手足が毛布を突き抜けるのを見つけ、寝たふりの場面は布の下の体を布のふくらみで表しました。くまも枕の上では頭だけを描きます。口が隠れないように頭の高さとへりを調整しました。
- 最初の描画が581コマで止まったときに、白い字幕を前作の安全域に戻すため、基準線を1593 pxから1455 pxに上げました。コーギーが近いカットはベッドごと上に移し、冒頭から再描画しました。続きは保存済みのコマを利用しました。[描画の記録](../../../_work/overseas/fort/final_render.log)
- 着替えの途中にくまの腕が袖から出て見えたので、左右の腕に沿って袖口を動かすよう直し、[901〜972番の72コマ](../../../_work/overseas/fort/dress.log)を描き直しました。番号は0始まりです。
- 3Dの絵は1260 × 2240で描いて1080 × 1920に縮小し、Figtree 900の字幕を合成しました。見出しは白、5種類の名前はすべて黄色で基準85 px。白の1語字幕は95 pxです。
- [全1,770コマの文字検査](../../../_work/overseas/fort/text.json)では、各コマの文言と位置を再計算し、描画時の記録と一致することを確認しました。白い字幕は全190語を1語ずつ、最短3コマで表示します。文字が最も大きくなる瞬間の範囲は横99.57〜924.43 px、縦168.33〜1485.24 pxの内側です。文字同士、顔、ゲーム画面の LEVEL 1 との重なりや、安全域からのはみ出しは検出されませんでした。
- [3案とも35場面の最初・中間・最後を検査](../../../_work/overseas/fort/casts.json)しました。計315例で、3Dモデルの座標や面の指定、文字位置に異常はありませんでした。さらに[本編から26コマを再描画](../../../_work/overseas/fort/repeated.json)し、保存した連番の全画素と字幕などの記録が一致しました。[再描画の結果](../../../_work/overseas/fort/final_repro.log)

## 完成動画から切り出した絵

1080版の全編を0.5秒ごとに確認しました。0秒から58.5秒までの118コマです。

|一覧|確認した内容|
|---|---|
|[0〜9.5秒](../../../_work/overseas/out/bf_final_sheet_01.jpg)|足もとの犬、もぐる顔、きらめき、光がもれる毛布、上からかぶさる青い布。|
|[10〜19.5秒](../../../_work/overseas/out/bf_final_sheet_02.jpg)|青い毛布で光が消え、音の波がドアまで届きます。ヘッドホンとピンクのくつ下の後も犬は眠ったままです。|
|[20〜29.5秒](../../../_work/overseas/out/bf_final_sheet_03.jpg)|足音と開くドア、閉じた目、片目を開ける瞬間、落ちた芽と減ったハート。|
|[30〜39.5秒](../../../_work/overseas/out/bf_final_sheet_04.jpg)|星柄の袖、子どもの黄色の肌着、枕のくま、廊下の人影、開けたすそへ入る犬。|
|[40〜49.5秒](../../../_work/overseas/out/bf_final_sheet_05.jpg)|いびき、くまの毛布を直す手、驚く顔、ゲームを置いたあとの手元。|
|[50〜58.5秒](../../../_work/overseas/out/bf_final_sheet_06.jpg)|犬を抱いて眠る顔、朝の色、LEVEL 1 の文字と夜への切り替え。|

[冒頭](../../../_work/overseas/out/bf_opening_sheet.jpg)は0〜6秒の25コマ、[ループ](../../../_work/overseas/out/bf_loop_sheet.jpg)は末尾4秒と冒頭2秒の26コマです。0.25秒ごとに最も近いコマを取り、ちょうど中間は後のコマを使いました。ループには最終コマも追加しました。

## まだ気になる所

- 冒頭は布の内と外を切り替えて、もぐる動きを短く見せています。終盤は枕にもたれ、だっこしたまま眠る姿です。ゲーム機を置いたあとは画面の端で本体の一部が切れる構図です。
- 44語は3コマ（0.1秒）だけ表示されるため、音を消して字幕だけで読む場合に速い箇所があります。声の照合は書き起こしと数値で行い、声質の聴き比べはしていません。
- 毛布は体の位置と寝息に合わせて曲面を変えています。布と体の接触や足の滑りは目視で確認した範囲です。全頂点の衝突や布の物理計算までは行っていません。

## 再開と作り直し

保存済みの声と時刻で作る場合は、リポジトリの先頭から次の順に実行します。Python、NumPy、Pillow、OpenCV、FFmpeg と ffprobe、既存の描画用 g++ と OpenMP を使います。

```bash
cd shorts/overseas/fort
export W="$PWD/../../../_work/overseas/fort"
export TMPDIR="$W" OPENBLAS_NUM_THREADS=1 OMP_THREAD_LIMIT=1 PYTHONDONTWRITEBYTECODE=1
python sound.py
python film.py --resume --jobs 4
python deliver.py --resume
python review.py --casts --repeat
```

- 連番は `_work/overseas/frames_bf/`、検査用の座標などは `_work/overseas/fort/log/` に保存します。中断した場合、PNG と記録の両方があるコマを飛ばします。範囲を分けるなら `python film.py --resume --first 430 --end 930` で430番以上930番未満を描きます。
- ある場面だけ描き直す場合は、例えば `python film.py --scenes still tuck`、次に `python deliver.py --resume` を実行します。新しい連番を含む6秒単位の区間だけを再圧縮します。検査と一覧だけなら `python deliver.py --check-only` です。
- 別の案にする場合、現在の `frames_bf/` と `fort/log/`、`fort/encoded/`、出力先の BF-003 の動画と bf_ で始まる一覧を未使用の別名で保管してから、`kid.py` の `KID_STYLE` を "B" または "C" に変更します。上の手順で全編を描き直し、髪やヘッドホンと布の境目も見直してください。モデルや時刻の異なるコマは混ぜられません。
- 比較用の絵を更新する場合は `python studies.py`。段階1の絵は初期の照明テストです。本編用の枕、袖、毛布や字幕の位置などはその後調整しました。
- 声を組み直す場合だけ `python narrate.py --master --verify` を最初に実行します。PocketSphinx は作業フォルダの lib に保存しました。未収録部分と原稿なしの書き起こしには GEMINI_API_KEY が必要です。時刻を変更したら、別案への切り替えと同じく以前の出力を保管して全編を作り直します。
