# HM-002　小さな金網のケージから始まる家づくり

[本番 1080p](../../../_work/overseas/out/HM-002.mp4) ・ [軽量版 720p](../../../_work/overseas/out/HM-002_720p.mp4) ・ [冒頭とループの一覧](../../../_work/overseas/out/hm_opening_sheet.jpg) ・ [題名と概要欄](DESCRIPTION.md)

## 出だしと結び

**Even a tiny wire cage, once you set a Syrian hamster inside, is already a hamster home.** But watch his foot.

第1文は5.34秒です。小ささと金網が耳に残るように、店で買ったことは白い見出し「PET STORE」に任せました。「Syrian」を最初の文に入れ、どの種類のための数字かを先に伝えています。

|段落|前|後|
|---|---|---|
|1|We lower our Syrian hamster into this tiny cage from the pet store. There you go. A hamster home!|Even a tiny wire cage, once you set a Syrian hamster inside, is already a hamster home.|
|10|Funny how it all begins the moment...|And to think...|

変更は上の2か所だけです。「the moment」の後に新しい文を続けると、何がその瞬間に起きるかが宙に浮きます。「And to think... even a tiny wire cage, once you set a Syrian hamster inside, is already a hamster home.」と続けて読める形にしました。「But watch his foot.」以降は最後の言いかけまで原文どおりです。[英語の題名3案と概要欄](DESCRIPTION.md)には FACTS.md の注意書きを原文のまま入れました。

## 声と尺

- 旧版の169.60秒、5,088コマ、578語から、今回は **168.40秒、5,052コマ、572語** になりました。短くなったのは1.20秒、36コマです。毎分約204語です。
- 第1・10段落だけ同じ録音処理で Gemini TTS の Orus に読み直してもらいました。原稿を付けずに書き起こし、第1段落は[70語](../../../_work/overseas/hamster/voice/00-06_fa781f2_0.txt)すべて一致しました。第10段落は初回に him が them と認識されたので録り直し、[39語](../../../_work/overseas/hamster/voice/50-55_db1dc15_1.txt)すべて一致しました。
- 編集済みの声全体の書き起こしでは、初回に旧版と同じ第2段落の「A turn」の A が落ちました。音声を変えずに再度、原稿なしで[全編を書き起こし](../../../_work/overseas/hamster/voice/master_asr.txt)、大文字と句読点を除き、前回と同じく「Play time」を「Playtime」にそろえると、字幕と同じ572語が順番まで一致しました。
- 前後の無音部分でつなぎました。第2〜9段落の音声は24 kHzで、0始まりのサンプル番号505,750から3,773,689まで旧版と同一です。第1・10段落は音程を保って約1.058倍、1.018倍に調整し、PocketSphinx で語の開始と終了を取り直しました。声の実効値は第1・2・9・10段落が順に −17.10、−17.10、−17.10、−17.15 dBFS、有声部分の基本周波数の中央値の推定値は163、173、169、149 Hzです。語尾と冒頭をつなぐ小さな音の区間は合計約0.29秒です。

## 画面と音の変更

- 空のケージを先に見せます。1.66秒の once から手を下ろし、inside で着地。試し描きでは上枠が顔を横切ったので、手前の中央の枠をふたと一緒に下ろす形に変えました。already でふたが閉じ、小さな光が三つ順にきらめきます。黄色の名前は付けていません。
- 正面では前歯が隠れたため、斜めから寄りました。5.40秒の But で一度だけかじり、2コマ後の watch で綿のからんだ足へ移ります。柵には赤丸を付けていません。最後の And to think... から空のケージへ戻し、カメラが同じ軌道で冒頭へ続くようにしました。
- 友だちを連れてくる場面では、赤い留め具を左に寄せました。手前の小物は、机では目盛りだけの定規とかじり木、綿の場面では左手前のえさ皿と右の種、交換後は折った紙を使いました。終盤は定規の向きや位置も変えています。
- 全368回の[効果音](../../../_work/overseas/hamster_final/cues.json)を新しい声の時刻に合わせて合成し直しました。音楽は入れていません。第2〜9段落の315回は種類と開始コマが旧版と一致しています。
- 第2〜9段落の463語の時刻と音声を動かさず、字幕の切り替わりが同じことを確認して **3,825コマを再利用** しました。連番は0始まりで、633〜3,670と3,866〜4,652です。冒頭の段落、友だちから一匹に戻るまで、終盤の free/home から最後までの計1,227コマは描き直しました。再利用する画像は旧版と共有し、通しの語番号だけ新しい台本に合わせて記録し直しました。描き直すときは一時ファイルを作って置き換えるので、旧版の絵は変わりません。
- [両解像度の境目4か所](../../../_work/overseas/hamster_opening/continuity/boundaries.jpg)を目視し、156.1秒で小物が入れ替わっていた free/home の30コマ（4,653〜4,682）だけを描き直して、roam と同じ左の定規・右のかじり木にそろえました。音声と時刻は変更せず、長さ・音量・全コマの文字を再検査しました。

## 完成した動画の検査

|動画と ffprobe の結果|ファイルの大きさ|長さ|音量|真のピーク|
|---|---:|---:|---:|---:|
|[1080×1920](../../../_work/overseas/hamster_final/probe_1080.json)|61,172,765 バイト|168.400秒|[−14.0 LUFS](../../../_work/overseas/hamster_final/levels_1080.txt)|−1.9 dBTP|
|[720×1280](../../../_work/overseas/hamster_final/probe_720.json)|22,586,875 バイト|168.400秒|[−14.0 LUFS](../../../_work/overseas/hamster_final/levels_720.txt)|−1.9 dBTP|

どちらも映像と音声の長さは同じです。映像は H.264、yuv420p、30 fps、音は AAC、48 kHz、ステレオです。両方の MP4 で再生用の情報が先頭にあること、全5,052コマの表示時刻に抜けや重複がないことを確認し、ebur128 で音を測りました。

- [文字の検査](../../../_work/overseas/hamster_final/text.json)では全572語が台本順で、最短の3コマで表示する語が113語でした。全コマで見出し、名前、寸法と字幕が最も大きくなったときの範囲を調べ、左右の余白不足、顔や文字同士の重なりは0件でした。画面に出した数値は FACTS.md の3組だけです。
- [留め具の検査](../../../_work/overseas/hamster_opening/latch.json)では、159コマで赤い留め具の投影範囲と字幕を比較しました。最小の間隔は67ピクセルで、about は約103ピクセル、stop は約136ピクセル離れています。
- [全コマの記録](../../../_work/overseas/hamster_final/contacts1.json)と[最小の間隔](../../../_work/overseas/hamster_final/minimum.json)を保存しました。顔と文字の位置を再計算し、再利用したコマを含む全コマの描画記録と一致しました。動物の表面の点と床、柵、回し車の針金と走る面、家の壁、砂、器の内側、手のひらと指を調べ、突き抜けは0件でした。紙片一枚ずつ、巣穴の内壁、回し車の外枠はこの検査の対象外です。

## 一覧を見て確かめたこと

本番の1080pから0〜168秒を1秒ごとに取り出し、全169コマを目視しました。各コマは270×480ピクセルです。

|一覧|確認したところ|
|---|---|
|[0〜19秒](../../../_work/overseas/out/hm_final_sheet_01.jpg)|最初の1秒はハムスターがいません。手から下りて、6秒では足に綿が巻きつきます。12秒の out では綿がまだ見え、次に紙が入ります。|
|[20〜39秒](../../../_work/overseas/out/hm_final_sheet_02.jpg)|紙の名前、浅い底をかく爪、深くなるトレー、巣穴の奥に出る顔の順に確認しました。|
|[40〜59秒](../../../_work/overseas/out/hm_final_sheet_03.jpg)|足が落ちるすきまと赤丸、回し車を替えた後の足元、曲がった背中の線が見えます。|
|[60〜79秒](../../../_work/overseas/out/hm_final_sheet_04.jpg)|直径と背中の比較、人影と木の家を確認しました。上下比較の文字は BIGGER WHEEL だけです。|
|[80〜99秒](../../../_work/overseas/out/hm_final_sheet_05.jpg)|屋根を上げて眠る姿を見せ、ほおに食べ物を詰め、水を退けて砂の器が入ります。|
|[100〜119秒](../../../_work/overseas/out/hm_final_sheet_06.jpg)|砂の上で転がる姿、柵に戻る口、前歯と木を確認しました。字幕はかじり木の下にあります。|
|[120〜139秒](../../../_work/overseas/out/hm_final_sheet_07.jpg)|123〜124秒の字幕の下に赤い帯はありません。二匹目が去り、一匹に戻ってからボールが出ます。|
|[140〜159秒](../../../_work/overseas/out/hm_final_sheet_08.jpg)|真上の図では黄色の枠と斜線が見え、寸法は上下に分かれます。移動後は柵が消え、走る、掘る、運ぶ姿が続きます。|
|[160〜168秒](../../../_work/overseas/out/hm_final_sheet_09.jpg)|三つの提案、広い家、空のケージの順に戻ります。think まで字幕が残ります。|

[冒頭の一覧](../../../_work/overseas/out/hm_opening_sheet.jpg)は0〜8秒を0.25秒ごとに最も近いコマで示しました。ちょうど中間なら後ろのコマです。末尾にかじる瞬間と足への切り替えも加えました。下段の[ループの一覧](../../../_work/overseas/out/hm_loop_sheet.jpg)は最後の2秒と最初の1秒です。最終コマと先頭コマで同じケージが同じ向きに動くことを確認しました。

加えて、[手を下ろす60コマ](../../../_work/overseas/hamster_opening/grip_01.jpg)と[ふたが閉じて足に切り替わる60コマ](../../../_work/overseas/hamster_opening/close_01.jpg)、[友だちを迎えない場面](../../../_work/overseas/hamster_opening/latch_01.jpg)も見直しました。手は丸い形を組み合わせた簡略な表現です。声のつながりは書き起こしと音量、音程、無音区間の測定で確認しました。

## 保存と再開

[旧1080p](../../../_work/overseas/out/HM-002_v1.mp4)と[旧720p](../../../_work/overseas/out/HM-002_v1_720p.mp4)は新版を配置する前に名前を変えました。どちらも変更前の SHA-256 と一致しました。[旧一覧9枚](../../../_work/overseas/out/hm_v1_sheets/)も保存しました。旧版の声、連番と検査記録は `_work/overseas/hamster_opening/v1/` にあります。

今回は描画プロセスが途中で終了しましたが、残り257コマを再開して完了しました。保存した録音と連番を使って再出力するときは、リポジトリの先頭から次を実行します。

```bash
cd shorts/overseas/hamster
export OPENBLAS_NUM_THREADS=1 OMP_THREAD_LIMIT=1 PYTHONDONTWRITEBYTECODE=1
python finish_hm.py --resume --jobs 4
python master_hm.py
python review.py --match --jobs 4
python deliver.py
```

検査だけなら `python deliver.py --check-only` です。新しい連番フォルダを作り直す場合に限り、描画の前に `python reuse_hm.py` を実行すると、旧版の連番から変更のないコマを復元できます。声の再編集には `_work/overseas/hamster_opening/lib/` に保存した PocketSphinx を使いました。
