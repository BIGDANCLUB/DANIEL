# 第1話 冒頭1分の動画化（MiniMax H3 / Colab）用の素材

パソコン側のセッション（C:\work\daniel\darwin）で使う。

1. このフォルダの `episode.json` を `episodes\rogo_ep01_open\episode.json` にコピーする
2. 絵（Google ドライブの第1話フォルダにあるもの）を `episodes\rogo_ep01_open\images\` に、同じ名前でコピーする
   - A01_village_winter.png / A02_kakeibo_freeze.png / A03_kakeibo_closeup.png / A04_flyer.png（850万円の新しい絵） / A05_wife_smiles.png / B01_factory.png
   - `_b` のついたものは続きのクリップなので、絵はいらない
3. 横 16:9 なので 1344x768。どのクリップも 12 秒以下
4. `python tools/comfy_h3.py rogo_ep01_open --plan` → `--only A02_kakeibo_freeze` → 全部
5. できた `out\clips\*.mp4` を Google ドライブの第1話フォルダの `clips\` に入れてもらえば、クラウド側のセッションで動画に組みこむ

注意：A04_flyer は画面内の文字（850万円）が崩れやすい。崩れたら、動きを小さくして撮り直すか、止まった絵のままにする。
