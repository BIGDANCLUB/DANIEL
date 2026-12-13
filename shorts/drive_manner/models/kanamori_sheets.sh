#!/usr/bin/env bash
# Arrange the PNG proofs from build_kanamori.py. The blend files are untouched.
set -euo pipefail
cd "$(dirname "$0")/.."
OUT="${1:-/home/user/out/drive_manner}"
mkdir -p "$OUT"
OUT=$(realpath "$OUT")
ART=$(realpath art)
MODELS=$(realpath models)
FONT=$(fc-match -f '%{file}' 'Noto Sans CJK JP')
cd .work/kanamori
bg='#f3f4f6'
ink='#242038'
jpeg=(-sampling-factor 4:4:4 -quality 96)
label() {
    convert -size "${1}x68" xc:"${3:-$bg}" -font "$FONT" -fill "${4:-$ink}" \
        -pointsize 28 -gravity center -annotate +0+0 "$2" "$5"
}

# The four silhouettes share a single magnification and baseline.
turn() {
    label "$2" "$3" "$bg" "$ink" text.png
    convert "turn$1.png" -background "$bg" -alpha remove -gravity center \
        -extent "${2}x1050" text.png -append "view-$1.png"
}
turn 0 1000 正面
turn 1 760 斜め
turn 2 360 横
turn 3 1000 後ろ
convert view-{0,1,2,3}.png +append "${jpeg[@]}" "$OUT/kanamori3d_turn.jpg"

# Compare the original expression, its anime drawing and the 3D character.
label 600 '元の絵　／　金森' "$ink" white ref.png
label 600 '正面の下絵' "$ink" white drawing.png
label 600 '3D モデル' '#82253a' white model.png
convert ref.png drawing.png model.png +append heads.png
convert "$ART/cast.png" -crop 512x568+0+0 +repage -resize 600x666! cast-ref.png
convert "$ART/kanamori3d/front.png" -crop 288x320+481+0 +repage -resize 600x666! anime.png
convert portrait97_1.png -background "$bg" -alpha remove -gravity center \
    -resize x666 -extent 600x666 three.png
convert cast-ref.png anime.png three.png +append details.png
label 900 '全身の下絵' "$ink" white left.png
label 900 '全身の 3D モデル' '#82253a' white right.png
convert left.png right.png +append titles.png
convert "$ART/kanamori3d/front.png" -resize 850x850 -gravity center -background '#dddce0' -extent 900x900 ref-t.png
convert turn0.png -background "$bg" -alpha remove -resize 900x900 model-t.png
convert ref-t.png model-t.png +append figures.png
convert heads.png details.png titles.png figures.png -append "${jpeg[@]}" "$OUT/kanamori3d_compare.jpg"

sample() {
    label 610 "$2" "$ink" white pose-title.png
    label 610 "$4" '#82253a' white face-title.png
    convert "pose${1}_0.png" -background "$bg" -alpha remove -trim +repage \
        -resize 570x790 -gravity center -extent 610x846 figure.png
    convert "portrait${3}_0.png" -background white -alpha remove -resize 530x530 \
        -gravity center -extent 610x530 face.png
    convert pose-title.png figure.png face-title.png face.png -append "column$1.png"
}
sample 25 '25　運転' 97 'にやにや'
sample 121 '121　指さし' 145 'おどろき'
sample 169 '169　しょんぼり' 169 'しょんぼり'
convert column{25,121,169}.png +append "${jpeg[@]}" "$MODELS/kanamori_poses.jpg"

label 1440 '水無瀬　165 cm　　　　 　  　　　 金森　約 184 cm' "$ink" white lineup-text.png
convert cast0.png -background "$bg" -alpha remove -gravity center -extent 1440x1420 full.png
convert conversation.png -background white -alpha remove -resize 1440x detail.png
convert full.png lineup-text.png detail.png -append "${jpeg[@]}" "$MODELS/cast3d_lineup.jpg"
