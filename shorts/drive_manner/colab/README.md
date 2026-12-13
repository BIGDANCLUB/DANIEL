# 案1を Colab で動画にする

本番は縦 1080×1920、30 fps、50秒です。EEVEE で全1500コマを描き、見出しと字幕を重ね、声と効果音を合わせます。完成ファイルは H.264 と AAC の `draft1.mp4` です。

## 使うもの

- [ノートブック](render_draft1.ipynb)
- `shorts/drive_manner/colab/draft1_colab.zip`。作業場所に作成済みです。Git の管理外なので、別の場所で作業する場合は次のコマンドで作ります。

リポジトリの先頭で実行します。zip は同じ名前で作り直されます。

```bash
cd shorts/drive_manner
python3 colab/pack.py
```

zip には本編の blend、音声、タイミング表、文字画像、書き出し用の Python と各ファイルの検査値が入ります。顔と店の札は blend に埋め込み済みです。素材の下絵、他の動画、VOICEVOX 本体、フォントファイルは送りません。zip の Python を実行するため、自分で作った zip だけを使ってください。

## 書き出す

1. [Google Colab](https://colab.research.google.com/) を開き、「ファイル」からノートブックをアップロードして `render_draft1.ipynb` を開きます。
2. 「ランタイム」→「ランタイムのタイプを変更」で GPU を選びます。
3. コードの左の ▶ を押して `draft1_colab.zip` を選びます。先に左側のファイル欄に同名の zip を上げてある場合は ▶ だけで始まります。
4. 「描画環境」に NVIDIA の機種が表示され、50コマごとに進み具合が出ます。動画ができるとダウンロードが始まります。ブラウザーで止まった場合は、セルに表示された保存先から `draft1.mp4` をダウンロードします。

途中でブラウザーを閉じず、終了したらファイルを手元に保存してください。再実行するときは同じセルの ▶ を押します。同じランタイムで同じ内容の zip を使うと、残っている正常な PNG は再利用します。ランタイムが消えると中間ファイルも消えます。別の版に替えるときは古い `/content/draft1_colab.zip` を削除してから ▶ を押します。

## 描画環境について

ノートブックが専用の Python 3.13 環境を作り、[Blender の Python 版 5.3.1](https://pypi.org/project/bpy/5.3.1/) と Pillow、FFmpeg を準備します。初回はダウンロードが必要です。[Blender 5.3 の描画環境](https://developer.blender.org/docs/release_notes/5.3/eevee/)に合わせ、Blender 内から使用中の GPU 名を確認します。必要な場合は [NVIDIA の配布元](https://download.nvidia.com/XFree86/Linux-x86_64/)から現在のドライバーと同じ版のファイルを取得し、SHA-256 を確認して描画ライブラリだけを作業場所に展開します。システムの GPU ドライバーの入れ替えは行いません。

GPU の割り当てや使える時間には[Colab の利用上の制限](https://research.google.com/colaboratory/faq.html)があります。EEVEE が NVIDIA GPU を認識できなければ処理を止めます。別の GPU ランタイムでやり直してください。ローカルで zip の展開、EEVEE の静止画、文字合成、途中再開、音付き動画の作成を確認しました。Colab 上で1500コマを通したテストは未実施です。

## 公開時の声の表記

説明欄には以下の3名を記載してください。動画のメタデータにも入れています。

- VOICEVOX:四国めたん
- VOICEVOX:青山龍星
- VOICEVOX:雀松朱司
