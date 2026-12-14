# DM-001 第1周

台本 v3.2 と収録済み20本を使う。実測と変更理由は [比較記録](../compare/round_1.md) にまとめた。作業場所はこのフォルダ。出力先は `/home/user/out/drive_manner/draft4_r1.mp4`。

```bash
bash make.sh
```

- [draft3 の環境](../draft3/README.md) を使う。`edit.py` は旧版の `timeline.py` と `art.py` を **このフォルダを作業場所として** 呼ぶ。音声処理と看板の寸法を共有し、カット表と字幕だけを上書きする。元の音声、旧版のファイルや中間画像には書き込まない。再制作には参考動画は不要。
- `shots_b.json` と `cuts_b.json` が変更後の画、`captions.json` が字幕。元の20本の時刻は生成時の `timing.json` に残る。`stage.js` は人物とカメラ、`lens.js` は背景ぼけ、`film.js` は字幕と札を担当する。`mix.py` は環境音と効果音を合成する。
- `node render.cjs final_b` は `.work/final_b` 内に完成済みのコマがあれば飛ばす。画像の変更後は該当するコマを再描画する。たとえば冒頭なら `REDRAW=1 node render.cjs final_b $(seq 0 23)`。全コマなら `REDRAW=1 bash make.sh`。試し書きは `python3 edit.py && node render.cjs proof_b`。
- 画像の再描画後、または音だけを `python3 mix.py` で変更した後は `bash mux.sh && python3 verify.py`。完成版の検査と一覧を `../compare/round_1*` に出す。別の周では出力名と検査先を変える。
