# HM-002　どうしてまた柵をかじるの？

**全編を書き出し中です。** 本番サイズで全56場面を試し描きし、下書きと並べて確認しました。音と[英語のタイトル案・概要欄](DESCRIPTION.md)はできています。保存先は [_work/overseas/out](../../../_work/overseas/out/) です。

## 下書きから直したこと

1. **画面の下半分**　机の引き出しや床材の断面が大きく見えていたので、カメラを寄せ、足元まで見える高さにしました。手前では紙を大きく折り曲げ、器、木、ケージのふちを少し入れました。床材がまだないときは浅いトレーの筋と器、引きでは机の上の布や紙が見えます。トンネルは全体を見せてから、右の部屋で顔を上げるところに寄ります。
2. **床の広さ**　「See all the space outside it?」で黄色の線が伸び、足りない面だけに水色の斜線が残ります。線の中心で横幅は画面の約86％、上下は高さの約31〜56％です。実際の縦横比を保つためこの大きさにしました。上に 100 x 50 cm、下に 40 x 20 in を出し、矢印は枠の外に置きました。
3. **黄色い名前**　Figtree 900、基準85ピクセル、同じ弾み方にそろえました。消える直前に縮めていたので、最後まで大きく保ちます。「ONE HAMSTER, ONE HOME」は2行です。
4. **見出し**　黄色い名前を出す場面では白い見出しを消しました。回し車の上下比較では「BIGGER WHEEL」だけが出ます。冒頭は手が上に戻る前に「PET STORE」を消しました。
5. **友だちと運動ボール**　灰色の子を手の上で大きく見せ、閉じた屋根の上で赤い×を出します。手ごと右へ引いてから、家にいる一匹に戻ります。空のボールは直径850ピクセルに広げ、×も大きくしました。
6. **字幕**　短い語の前後から少しずつ時間を借りて、どの語も3コマ以上にしました。台本、録音、声の時刻は変えていません。
7. **細かい動き**　砂浴びは横へ進みながら仰向けになり、ひと呼吸置いて戻ります。針金の間から足が出る動きは「slipped」に合わせて遅らせ、丸印を足に合わせました。手のひらの向きと高さを直し、冒頭は指を曲げてから手を上に抜きます。

[構図の比較 1](../../../_work/overseas/hamster/recompose_01.jpg) ・ [2](../../../_work/overseas/hamster/recompose_02.jpg) ・ [3](../../../_work/overseas/hamster/recompose_03.jpg) ・ [4](../../../_work/overseas/hamster/recompose_04.jpg) ・ [5](../../../_work/overseas/hamster/recompose_05.jpg) ・ [6](../../../_work/overseas/hamster/recompose_06.jpg) ・ [7](../../../_work/overseas/hamster/recompose_07.jpg)

各組の左が下書き、右が本番です。試し描きでは机が冒頭のケージの下端を隠し、浅いトレーの下に引き出しが見えました。カメラと机の位置を直し、前歯の場面でも字幕から足先を離しました。

## 音

Orus.wav と timing.json の照合に通りました。声に音楽は足していません。効果音は波形と雑音から作りました。柵には毎回同じ高い金属音、木には低く短い二度のかじり音を使いました。口の開閉、爪、紙、回し車、砂、手を下ろす動きや物を置く瞬間に合わせて、音の始まりをコマ単位で決めました。声がある間は最大4.5 dB下げ、文末では効果音を消しています。

[AACの測定](../../../_work/overseas/hamster_final/audio.log)では −14.0 LUFS、真のピークは −1.9 dBTP です。末尾と冒頭を続けると、小さな音の区間は合わせて約0.28秒です。元の言いかけの間を残し、無音は足していません。[効果音の時刻](../../../_work/overseas/hamster_final/cues.json)

## 作り直し方

リポジトリの先頭から実行します。Python、NumPy、Pillow、g++、OpenMP、FFmpeg、ffprobe を使います。録音は保存済みです。第1話からは描画や字幕などの処理を読み込むだけです。

```bash
cd shorts/overseas/hamster
export OPENBLAS_NUM_THREADS=1 OMP_THREAD_LIMIT=1 PYTHONDONTWRITEBYTECODE=1
python finish_hm.py --preview --jobs 4
python finish_hm.py --resume --jobs 4
python master_hm.py
python review.py --jobs 4
python details.py
python deliver.py
```

途中から再開する場合は2番目の Python コマンドから続けます。コマは `_work/overseas/frames_hm_final/` にあります。絵を一部だけ変えた場合は `python finish_hm.py --scenes sand roll bath --jobs 4` のように指定し、接触の検査からやり直します。全体を描き直すときは `--resume` を外します。完成品を再検査するだけなら `python deliver.py --check-only` です。
