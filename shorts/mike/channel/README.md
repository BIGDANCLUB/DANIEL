# Mike Always Comes Home － 玄関での抱擁

YouTube には [アイコン](icon.png) と [バナー](banner.png) を使います。どちらも動画の最後と同じ、マイクがひざを伸ばしたまま上体をかがめ、エミリーを抱きしめる場面です。

## アイコン　800 × 800 px

[丸く切った見え方](preview_icons.png) で、800・176・98・48 px を比べられます。投稿用の画像は四角いままです。

ふたりとも目と口を閉じて、ほほえんでいます。小さな丸でも表情が分かるよう、カメラを寄せて手は画面の外に出しました。マイクの茶色い髪の後ろは明るく、エミリーの金髪の後ろは少し暗くしました。毛先はあごの下を通らず、肩の後ろへ流れます。

## バナー　2560 × 1440 px

[端末別の見え方](preview_banners.png) の左上がテレビの全体図です。水色はパソコンの範囲、黄色は顔と文字を収めた範囲です。枠線は投稿用の画像には入りません。

- **右上**　中央の 1235 × 338 px です。題名を2行、紹介を1行にまとめ、黒いふちを含めて高さ 312 px に収めました。
- **右下**　スマホで見える中央の 1546 × 423 px です。
- **下段**　パソコンで見える中央の 2560 × 423 px です。マイクの肩に回した腕と、エミリーの背に回した手が見えます。腰に回した腕まで見えるのはテレビの全体図です。

玄関の柱はふたりから離し、壁の上に軒を足しました。空の奥の煙は、災難をくぐり抜けて帰ってきたことを伝えるために残しました。

## 作り直すには

リポジトリの一番上で実行します。Python 3.13、bpy 5.3.1、NumPy、Pillow、OpenCV を使います。動画用の `_work/mike/models/mike.blend` と `emily.blend`、`shorts/mike/bus/` と `shorts/mike/models/` のコード、`shorts/fonts/Figtree[wght].ttf` が必要です。

```sh
export PYTHONDONTWRITEBYTECODE=1
nice -n 15 python -B shorts/mike/channel/make.py rough
```

まず `_work/mike/channel/` の `preview_icons.png` と `preview_banners.png` で構図を確かめます。本番は次のコマンドです。

```sh
nice -n 15 python -B shorts/mike/channel/make.py final
```

`make.py` はアイコンのふたり、バナーのふたり、玄関を順に描きます。Cycles を2スレッドに制限し、試し描きは各4サンプル、本番は順に最大40・32・12サンプルでノイズを取り除きます。途中の画像は `_work/mike/channel/` に残ります。文字や配置だけを変更したときは、`rough` の代わりに `sheet`、`final` の代わりに `compose` を指定すると、描画済みの画像を使えます。

- `render.py` でカメラ、照明、表情、髪、玄関を調整します。姿勢は動画の `embrace6.py`、手と服の接触は `fabric6.py` を使います。表情と髪の調整は読み込んだ複製にだけ加えます。
- `atmosphere.py` で遠くの煙とぼかしを作ります。
- `finish.py` でふたりと背景を合わせ、動画の字幕と同じ Figtree の太さ 900 で文字を入れます。HOME だけが黄色です。文字のふちが枠内にあり、人物に重ならないことも調べます。
- `preview.py` で投稿用の大きさと容量を確認し、比較用の画像を作ります。
