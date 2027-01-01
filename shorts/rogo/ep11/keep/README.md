# 第11話の元データの控え
作業環境が変わると images/・voice_gemini/・clips/ は消えるので、ここに控えを置く。
- images/*.jpg … 絵（高画質 JPEG）。`images/<ID>.png` に直せば、そのまま書き出しに使える。
- voice.tar … 声（FLAC）。展開して WAV に直し、`voice_gemini/` に置く。
- 読みまちがいの直しは config.json の yomi。
- clips/（動き）は `astra_motion.py`・`map_route.py` で絵から作り直せる。
