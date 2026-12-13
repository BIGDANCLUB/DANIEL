# HM-002 第3版　夜に走る場所をつくる

[モデルの比較](../../../_work/overseas/hamster/look2/candidates.png) ・ [回し車の場面](../../../_work/overseas/out/hm_wheel_sheet.jpg) ・ [題名と概要欄](DESCRIPTION.md)

## 進み具合

モデル、台本、声、試し描き、効果音が完成しました。176.80秒、5,304コマを全編描き直しています。現在の進み具合は[描画ログ](../../../_work/overseas/hamster_v3/render.log)に残しています。MP4の差し替え、全コマ検査と毎秒の目視はこれからです。再開方法は末尾にあります。

## 主役と動き

[A のまんまる](../../../_work/overseas/hamster/look2/A_sheet.png)を採用しました。走る横顔でも細めた目が読め、紙に丸くなったときは頭と背中が二つの丸として見えます。[B](../../../_work/overseas/hamster/look2/B_sheet.png)は目が最も大きく鼻先が短い子、[C](../../../_work/overseas/hamster/look2/C_sheet.png)は頭とほおの毛の房が広がる子です。

- A は頭の中心から左右のほおまでの幅を約13％広げ、目の半径を約21％大きくしました。目を下げて少し離し、鼻と小さな口を近づけ、目には大小三つの光を付けました。食べると左右のほおが横へふくらみます。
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

別案を使う場合は pet.py 冒頭の PET_STYLE を "B" または "C" に変えます。現在の動画と一覧を別名で保管し、_work/overseas/frames_hm_v3 を未使用の名前へ移してから上の手順を実行してください。以前のモデルのコマが混ざるのを防げます。声と字幕の時刻は共通です。検査で問題の出た場面は構図を直し、例えば python finish_hm.py --scenes dash exercise --jobs 4 でその区間を再描画してから review.py と deliver.py を再実行します。完成品の再検査だけなら python deliver.py --check-only です。
