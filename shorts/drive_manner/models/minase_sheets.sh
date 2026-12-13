#!/usr/bin/env bash
# Arrange the rendered PNGs and the unmodified character reference on proof sheets.
set -euo pipefail
cd "$(dirname "$0")/.."
OUT="${1:-/home/user/out/drive_manner}"
mkdir -p "$OUT"
OUT=$(realpath "$OUT")
REF=$(realpath ../mamoru/ref/anime/turnaround.webp)
FONT=$(fc-match -f '%{file}' 'Noto Sans CJK JP')
cd .work/minase
text_style=(-font "$FONT" -fill '#253048' -gravity center -pointsize 27)
jpeg=(-sampling-factor 4:4:4 -quality 96)

# Use a narrower canvas for the profile, keeping identical vertical scale.
view() {
    convert "$1" -background '#f3f4f6' -alpha remove -gravity center \
        -extent "${2}x1050" -gravity south -background '#f3f4f6' -splice 0x65 \
        "${text_style[@]}" -annotate +0+517 "$3" "label-$1"
}
view turn0.png 975 正面
view turn1.png 745 斜め
view turn2.png 370 横
view turn3.png 975 後ろ
convert label-turn{0,1,2,3}.png +append "${jpeg[@]}" "$OUT/minase3d_turn.jpg"

# Pair the original with matching orthographic views in the relaxed pose.
for i in 0 1 2; do
    convert "standing$i.png" -background white -alpha remove -gravity center \
        -extent 350x960 "figure$i.png"
done
for index in 0 1 2; do
    centers=(283 760 1253)
    convert "$REF" -crop "380x1024+$((centers[index]-190))+0" +repage \
        -resize x938 -gravity center -background white -extent 350x960 "ref$index.png"
done
convert ref{0,1,2}.png +append original.png
convert figure{0,1,2}.png +append winter.png
convert "$REF" -crop 230x201+168+0 +repage -resize 515x450 face-reference.png
convert "$REF" -crop 230x201+645+0 +repage -resize 515x450 side-reference.png
convert face-reference.png side-reference.png +append -gravity center -background white -extent 1050x450 before.png
convert portrait0.png portrait2.png -background white -alpha remove -gravity center \
    -extent 525x450 +append after.png
for panel in original winter; do
    if [[ "$panel" == original ]]; then
        title="水無瀬　／　参考の三面図"
        detail=before.png
    else
        title="水無瀬　／　冬服の 3D モデル"
        detail=after.png
    fi
    convert -size 1050x84 xc:'#f3f4f6' "${text_style[@]}" -annotate +0+0 "$title" \
        "$panel.png" -size 1050x2 xc:'#d4dae3' "$detail" -append "panel-$panel.png"
done
convert panel-original.png -size 2x1496 xc:'#d4dae3' panel-winter.png \
    +append "${jpeg[@]}" "$OUT/minase3d_compare.jpg"

# Include the pose study by the build script for use without a Blender install.
for i in 25 49 73; do
    convert "pose${i}_0.png" -background '#f3f4f6' -alpha remove -trim +repage \
        -resize x700 -gravity center -extent 502x760 "sample$i.png"
done
convert sample{25,49,73}.png +append "${jpeg[@]}" ../../models/minase_poses.jpg
