# HM-002 第3版　夜に走る場所をつくる

[モデルの比較](../../../_work/overseas/hamster/look2/candidates.png) ・ [回し車の場面](../../../_work/overseas/out/hm_wheel_sheet.jpg) ・ [題名と概要欄](DESCRIPTION.md)

## 完成した動画

A「まんまる」で全編を描き直し、冒頭のケージから回し車を外しました。運動のために車を入れ、針金のすきま、背中の曲がりの順に直します。

|動画|長さ|大きさ|音量|真のピーク|
|---|---|---|---|---|
|[1080×1920](../../../_work/overseas/out/HM-002.mp4)|[176.800秒](../../../_work/overseas/hamster_v3/probe_1080.json)|71,353,416バイト|[−14.0 LUFS](../../../_work/overseas/hamster_v3/levels_1080.txt)|−2.0 dBTP|
|[720×1280](../../../_work/overseas/out/HM-002_720p.mp4)|[176.800秒](../../../_work/overseas/hamster_v3/probe_720.json)|24,300,278バイト|[−14.0 LUFS](../../../_work/overseas/hamster_v3/levels_720.txt)|−2.0 dBTP|

どちらも H.264、30 fps、AAC 48 kHz ステレオです。ffprobe で5,304コマの表示時刻に抜けや重複がないことと音声と映像の長さを確認し、完成した2本を ebur128 で測定しました。[最終検査の記録](../../../_work/overseas/hamster_v3/profile/delivery.log)も保存しました。

## 主役と動き

[A のまんまる](../../../_work/overseas/hamster/look2/A_sheet.png)を採用しました。走る横顔でも細めた目が読め、紙に丸くなったときは頭と背中が二つの丸として見えます。[B](../../../_work/overseas/hamster/look2/B_sheet.png)は目が最も大きく鼻先が短い子、[C](../../../_work/overseas/hamster/look2/C_sheet.png)は頭とほおの毛の房が広がる子です。

- A はほおの幅を約13％広げ、目の半径を約21％大きくしました。目を下げて少し離し、鼻と小さな口を近づけ、目には大小三つの光を付けました。食べると左右のほおが横へふくらみます。
- 歩く胴体を短くし、指を丸めました。ほおの毛は頭の表面から形を作り、胸とおしりには細くなる毛束を生やしました。まばたき、鼻と左右の耳、首の傾き、走るときの伸び縮み、困ったまゆと驚いた口を加えました。
- 3案とも同じ骨組みです。[17種類の動き](../../../_work/overseas/hamster_v3/rig_tests.json)を各3時点で計算して、全頂点の座標に異常値がないことを確認しました。全編の映像にしたのは A です。

## 台本の変更すべて

|場面|前|後|FACTS.md|
|---|---|---|---|
|巣穴から出る|新規|Night falls. Out he comes!|12、14|
|往復する|新規|Wild hamsters can run for miles every night.|14|
|柵に手をかける|新規|With nowhere to run, he can't get enough exercise.|14|
|回し車を下ろす|新規|Let's put in a wheel.|14、3、4|
|同じ夜に走る|新規|Look at him go!|14|
|黄色の名前|新規|That's an exercise wheel.|14|
|針金に注目|He pops out for a run. Wait. Look between those wires.|But look between those wires.|3|

新しいくだりは38.5396〜48.8150秒の10.2754秒です。距離の数字は出さず、野生で長く走れることを can で表しました。冒頭のケージ、綿、浅い床、深い床、巣穴からは回し車を外しました。ケージの端で手を止めた後、針金の小さい車を入れます。笑顔を見せてから足へ寄り、EXERCISE WHEEL → SOLID WHEEL → BIGGER WHEEL と変わります。冒頭の一文と But watch his foot.、終わりの And to think...、ほお袋の豆知識を含め、それ以外の文はそのままです。

## 声と効果音

前回と同じ Gemini TTS の Orus に、追加段落とその次の段落だけを読ませました。前回の音声の先頭924,950サンプルと旧1,250,664サンプル目以降は変更せず、後半は8.4秒後ろへ送りました。サンプル番号は0始まり、24 kHzです。

- 原稿を渡さない書き起こしで、[追加段落の35語](../../../_work/overseas/hamster/voice/12-17_d7b9dbc_0.txt)が一致しました。続く段落は初回に paws が pause と認識されたので録り直し、[40語](../../../_work/overseas/hamster/voice/18-22_84c21e4_1.txt)が一致しました。無音を詰め、音程を保って約1.074倍と1.093倍に調整し、PocketSphinx で語の時刻を取り直しました。
- 全編の[初回の認識](../../../_work/overseas/hamster_v3/asr1.txt)では旧音声の箇所で Huh の追加と changes の聞き違いがありました。同じマスターを再度原稿なしで[書き起こし](../../../_work/overseas/hamster/voice/master_asr.txt)、大文字、句読点を除いて601語すべてが一致しました。前回572語から29語増え、全体は毎分204語です。
- [前後4段落の測定](../../../_work/overseas/hamster_v3/voice_check.txt)では、床材、追加、面、大きさの順に毎分206、204、205、207語、実効値は −17.10、−17.12、−17.16、−17.10 dBFS、有声部の推定音高の中央値は173、162、149、161 Hzでした。3か所のつなぎは約0.16、0.16、0.26秒の無音です。声の確認は書き起こしと音響測定で行いました。
- [効果音403回](../../../_work/overseas/hamster_v3/cues.json)を新しい時刻に合わせて合成しました。針金は軽い金属音、面をつないだ車は短い足音、大きい車は少し低く長い音です。BGMは入れていません。

## 本番の検査と修正

全5,304コマを新しいモデルで描き直しました。途中で描画が2度中断しましたが、[進捗記録](../../../_work/overseas/hamster_v3/render.log)のとおり、1,574コマと2,961コマが完成した時点からそれぞれ再開しました。3Dの絵は幅1,440で描いて1080×1920に縮小し、字幕を重ねています。前回の動画は[1080p](../../../_work/overseas/out/HM-002_v2.mp4)と[720p](../../../_work/overseas/out/HM-002_v2_720p.mp4)の両方で改名前後のSHA-256が一致しています。[旧一覧](../../../_work/overseas/out/hm_v2_sheets/)も退避し、v1は変更していません。

- [文字](../../../_work/overseas/hamster_v3/text.json)は全601語が台本順で、最短3コマの語が121語でした。Figtree 900の白い1語字幕、白い見出し、黄色の名前、寸法の最大表示枠を全コマで検査しました。文字の切れ、文字同士や顔との重なりは0件です。黄色の名前は85ピクセルを基準に統一し、EXERCISE WHEEL と ONE HAMSTER, ONE HOME は2行です。
- [形状と文字の再計算](../../../_work/overseas/hamster_v3/contacts1.json)が全コマの描画記録と一致しました。[接触検査](../../../_work/overseas/hamster_v3/minimum.json)では床、柵、車の針金と走る面、家の壁、砂、器、手と指に突き抜けはありませんでした。新たに車を下ろす46.17秒の1コマで、動物の表面と針金の隙間がごくわずかに負になったため、立ち位置を左に寄せて34コマを描き直しました。留め具は左端に移し、友だちを迎えない場面の159コマで字幕との間隔は最小約373ピクセルでした。
- [寝顔の4案](../../../_work/overseas/hamster_v3/sleeptest.jpg)を比べて、屋根の真上からでも閉じた目が見えるよう頭を起こしました。初回の動画の目視で綿の場面のひげが切れ、かじり木が目元に近かったため、綿と紙の巣、木をかじる場面の計492コマを再描画しました。綿を前足の動きに合わせ、紙を集めるときの顔を上げ、前歯が見える位置で木を両手に持たせました。[画面端までの余白](../../../_work/overseas/hamster_v3/margins.json)は綿の場面で最小約54ピクセルです。
- 実際の動物を簡略化した表現です。紙片一枚ごと、巣穴の内壁、車の外枠、かじり木との接触は自動判定の対象外です。巣穴から顔を出す間は床材で体が隠れます。針金から足を落とす寄りでは足先が見えるよう手前の輪を一部省略しています。手に乗って画面に出入りする間は意図的に画面をまたぎます。

## 完成した動画の目視

[冒頭0〜8秒を0.25秒ごと](../../../_work/overseas/out/hm_opening_sheet.jpg)、[車を入れる場面を0.5秒ごと](../../../_work/overseas/out/hm_wheel_sheet.jpg)に切り出しました。[最後と冒頭](../../../_work/overseas/out/hm_loop_sheet.jpg)は空のケージの向きと手前の定規がつながっています。以下は1080pから1秒ごとに抜き出した全177コマです。

|秒|確認した内容|
|---|---|
|[0〜19](../../../_work/overseas/out/hm_final_sheet_01.jpg)|車のないケージ、手から下りる顔、綿が巻きつく前足、紙に丸くなるところを確認しました。5.40秒の一かじりは冒頭の詳細一覧にも入れました。|
|[20〜39](../../../_work/overseas/out/hm_final_sheet_02.jpg)|底をかく手から深さの寸法、トンネルの断面、奥の小部屋へと続きます。地上に回し車はありません。|
|[40〜59](../../../_work/overseas/out/hm_final_sheet_03.jpg)|往復、柵にかけた手、車の設置、笑顔、足とすきまの赤丸、つながった面の順です。|
|[60〜79](../../../_work/overseas/out/hm_final_sheet_04.jpg)|曲がった背中と直線の比較、直径の寸法、昼の人影を確認しました。|
|[80〜99](../../../_work/overseas/out/hm_final_sheet_05.jpg)|固まる顔、屋根の下の寝顔、ふくらんだほおと運ぶ横顔を確認しました。|
|[100〜119](../../../_work/overseas/out/hm_final_sheet_06.jpg)|水を遠ざけてから砂を入れ、転がって毛づくろいをし、前歯に寄ります。|
|[120〜139](../../../_work/overseas/out/hm_final_sheet_07.jpg)|かじり木を持つ手と歯、再び柵をかじる赤丸、二匹目を引き返す手、ボールを確認しました。|
|[140〜159](../../../_work/overseas/out/hm_final_sheet_08.jpg)|ボールが去り、柵に戻り、真上から床を比べます。床の寸法と字幕が上下に分かれます。|
|[160〜176](../../../_work/overseas/out/hm_final_sheet_09.jpg)|広い家で走る、掘る、運ぶ動きを確認しました。164〜165秒の手前は左の定規と右のかじり木のままです。三つの提案のあと、空のケージに戻ります。|

## 再開と別案への切り替え

同じモデルで中断した場合は次の手順で、PNGと描画記録がそろったコマを飛ばせます。旧版の連番を流用する reuse_hm.py は使いません。

```bash
cd shorts/overseas/hamster
export OPENBLAS_NUM_THREADS=1 OMP_THREAD_LIMIT=1 PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/../../../_work/overseas/hamster_v3"
python finish_hm.py --resume --jobs 4
python master_hm.py
python review.py --match --jobs 4
python deliver.py
```

別案を使う場合は `pet.py` 冒頭の `PET_STYLE` を "B" または "C" に変えます。現在の動画と一覧を別名で保管し、_work/overseas/frames_hm_v3 を未使用の名前へ移してから上の手順を実行してください。以前のモデルのコマが混ざるのを防げます。声と字幕の時刻は共通です。検査で問題の出た場面は構図を直し、例えば `python finish_hm.py --scenes dash exercise --jobs 4` でその区間を再描画してから review.py と deliver.py を再実行します。完成品の再検査だけなら python deliver.py --check-only です。

## 追記　横顔の修正

[修正前後の16組](../../../_work/overseas/hamster/look2/profile_fix.png)は左が修正前、右が修正後です。同じ時刻、同じ範囲で並べ、目と鼻の間隔、目の光、前足の位置を見てから本番のコマを差し替えました。[A の表情一覧](../../../_work/overseas/hamster/look2/A_sheet.png)は Profile の絵だけを更新しました。

- 22〜25秒と終盤の掘る動きでは、頭を約29〜32度こちらへ向け、少し持ち上げました。両目に間隔ができ、鼻先と赤丸の中の前足も見えます。トンネルを掘る間も頭の向きを調整しました。
- 41〜43秒の往復は左右とも最大約38度です。[折り返しの連続コマ](../../../_work/overseas/hamster_v3/profile/walk.jpg)で、体が正面を通るときに両目が見えることを確認しました。広い家へ移る場面もカメラが下がるにつれて顔を向けます。
- 回し車では頭を約30〜40度向け、奥の目とまゆがほおに隠れるようにしました。走る笑顔とまばたきはそのままです。小さい車では奥のひげを短くしました。足を滑らせる場面の試作で針金との交差があったので、頭を少し後ろへ引き、[全82コマを再検査](../../../_work/overseas/hamster_v3/profile/correct.log)しました。
- SIDE VIEW と上下比較では体、足、カメラを固定し、頭だけを向けました。arch、strain、straight、bigger の計333コマで、背中を示す赤い線の画素位置を修正前と照合し、[差は0ピクセル](../../../_work/overseas/hamster_v3/profile/compare.log)でした。

### 差し替えと再検査

[描き直した1,156コマ](../../../_work/overseas/hamster_v3/profile/render.log)は1080×1920です。残り4,148コマの絵と描画記録は変更していません。比較画像の修正後16コマは本番の連番と画素単位で一致しました。完成した1080pから1秒ごとの一覧9枚と[回し車の一覧](../../../_work/overseas/out/hm_wheel_sheet.jpg)を作り直し、全177コマと設置前後の21コマを目視しました。掘る手元、左右の往復、針金から落ちる足、背中の曲線と直線、終盤の走る顔と掘る顔を確認しました。

- [音声の照合](../../../_work/overseas/hamster_v3/profile/audio.log)では完成した2本と保存版2本のAACデータがマスターと一致しました。Orus.wav、timing.json、音声マスター、HM-002_v3a.mp4、HM-002_v3a_720p.mp4 のファイル全体の SHA-256 も作業前のままです。
- [完成動画の測定](../../../_work/overseas/hamster_v3/profile/delivery.log)では2本とも176.800秒、30 fps、5,304コマで、表示時刻の抜けと重複はありません。音量は −14.0 LUFS、真のピークは −2.0 dBTP です。
- 全5,304コマで形状と字幕を再計算し、描画記録との一致を確認しました。[字幕601語](../../../_work/overseas/hamster_v3/text.json)は最短3コマで、表示時刻と文言の変更、文字の切れや重なりは0件です。[接触検査](../../../_work/overseas/hamster_v3/minimum.json)の対象で許容差を超える突き抜けは0件でした。紙片、巣穴の内壁、車の外枠、かじり木は前述のとおり自動判定の対象外です。
