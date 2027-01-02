#!/bin/bash
# 新しい作業場所（コンテナ）に入れ替わったあとに、消えた道具と字体を入れ直す。
#   bash catmeme/tools/setup_env.sh
# fonts/ は .gitignore に入っているので、字体は毎回ここから取り直す（どれも SIL OFL の字体・Google Fonts）。
set -e
cd "$(dirname "$0")/.."
python3 -c "import cv2" 2>/dev/null || pip install -q opencv-python-headless
mkdir -p fonts out
B=https://raw.githubusercontent.com/google/fonts/main/ofl
get() { [ -s "fonts/$1" ] || curl -sfL -m 90 -o "fonts/$1" "$B/$2" || echo "取れなかった: $1"; }
get KaiseiTokumin-ExtraBold.ttf kaiseitokumin/KaiseiTokumin-ExtraBold.ttf   # 強調の字（kaisetsu.py）
get ReggaeOne-Regular.ttf reggaeone/ReggaeOne-Regular.ttf                 # 筆文字（赤い叫び・怒り）
get DelaGothicOne-Regular.ttf delagothicone/DelaGothicOne-Regular.ttf     # 衝撃の太い字
get YuseiMagic-Regular.ttf yuseimagic/YuseiMagic-Regular.ttf             # 猫メモの手書きの字
get NotoSerifJP.ttf 'notoserifjp/NotoSerifJP%5Bwght%5D.ttf'               # 自堕落シリーズの明朝
get 'NotoSansJP[wght].ttf' 'notosansjp/NotoSansJP%5Bwght%5D.ttf'
get MPLUSRounded1c-ExtraBold.ttf mplusrounded1c/MPLUSRounded1c-ExtraBold.ttf
get MPLUSRounded1c-Bold.ttf mplusrounded1c/MPLUSRounded1c-Bold.ttf
ls -la fonts | awk '{print $5, $9}'
