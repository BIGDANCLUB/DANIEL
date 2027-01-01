# できた動画から、字幕の全ページ（消える直前）とスライドのコマを抜いて一覧にする。python3 check_pages.py ep11 出力フォルダ
import sys, os, subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
import render as R
ep, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
tl, cfg, pos, desc, cuts = R.load(ep); T = []
for c in cuts:
    if "slide" in c:
        T += [(it["t"] + it.get("d", 1) * 0.9, "SLIDE") for it in c["items"] if "t" in it]
    else:
        T += [(min(e, c["end"]) - 0.35, c["img"]) for e in sorted({x[4] for x in R.layout(c, pos, cfg.get("face_box", 1.0))})]
def g(a):
    k, (t, n) = a; p = f"{out}/f{k:03d}.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, min(t, tl['duration'] - .1)):.2f}", "-i", f"{ep}/release.mp4", "-frames:v", "1", "-vf", "scale=640:-1", p]); return p, t, n
with ThreadPoolExecutor(4) as e: F = list(e.map(g, enumerate(T)))
for k in range(0, len(F), 15):
    s = Image.new("RGB", (1920, 1800))
    for i, (p, t, n) in enumerate(F[k:k + 15]):
        im = Image.open(p).convert("RGB"); ImageDraw.Draw(im).text((4, 346), f"{t:.1f} {n}", fill=(255, 255, 0)); s.paste(im, ((i % 3) * 640, (i // 3) * 360))
    s.save(f"{out}/p{k // 15}.jpg", quality=82)
print(len(F), "コマ")
