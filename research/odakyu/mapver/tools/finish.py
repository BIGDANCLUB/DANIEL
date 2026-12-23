"""書き出した区間をつなぎ、チャンネルアイコンを重ねて、音を付ける → out/final.mp4
アイコンは graphics/channel_icon_ekimachi3d.png。区間は RENDER_QUERY に nologo を付けて作っておく。"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).resolve().parent.parent; O = R / "out"; S = 4
tl = json.loads((O / "timeline.json").read_text(encoding="utf-8")); D = tl["duration"]
cs = sorted((O / "chunks").glob("chunk_?????.mp4"))
(O / "chunks/list.txt").write_text("".join(f"file '{c.name}'\n" for c in cs))
n = 124 * S; im = Image.new("RGBA", (n, n)); d = ImageDraw.Draw(im); c = n / 2
for r, col in ((62, "#07121b"), (59, "#fff")): d.ellipse([c - r*S, c - r*S, c + r*S, c + r*S], fill=col)
ic = Image.open(R / "graphics/channel_icon_ekimachi3d.png").convert("RGBA").resize((110*S, 110*S), Image.LANCZOS)
m = Image.new("L", ic.size); ImageDraw.Draw(m).ellipse([0, 0, 110*S - 1, 110*S - 1], fill=255)
ly = Image.new("RGBA", im.size); ly.paste(ic, (7*S, 7*S), m); im = Image.alpha_composite(im, ly).resize((124, 124), Image.LANCZOS); im.save(O / "logo.png")
op, end = tl["scenes"][0]["end"], tl["scenes"][-1]["start"]
# 冒頭の板と一緒に出入りし、駅の場面は出たまま、まとめで消える
# 駅の場面の右上に出す車両の写真（駅, 写真, 名札）。出来事の箱の上の空きに収める
CARDS = [("新宿", "gse", "ロマンスカー GSE"), ("代々木上原", "5000", "5000形"), ("小田急多摩センター", "3000b", "3000形", 8.6),
         ("藤沢", "3000a", "3000形", 9.0), ("町田", "5000", "5000形"), ("小田原", "gse", "ロマンスカー GSE")]
W, H, CX, CY, ON, LEN = 471, 314, 1389, 242, 3.2, 6.5
font = Path.home() / ".fonts/NotoSansJP.ttf"
def heavy(size):
    q = ImageFont.truetype(str(font), size); q.set_variation_by_axes([900]); return q
def card(name, tag):
    w, h = W + 14, H + 14; k = 3
    c = Image.new("RGBA", (w*k, h*k)); g = ImageDraw.Draw(c); g.rounded_rectangle([0, 0, w*k - 1, h*k - 1], 16*k, fill="#fff")
    ph = Image.open(R / "graphics/photos" / (name + ".jpg")).convert("RGBA").resize((W*k, H*k), Image.LANCZOS)
    mk = Image.new("L", ph.size); ImageDraw.Draw(mk).rounded_rectangle([0, 0, W*k - 1, H*k - 1], 11*k, fill=255); c.paste(ph, (7*k, 7*k), mk)
    g.text((24*k, (H - 8)*k), tag, font=heavy(34*k), fill="#fff", stroke_width=4*k, stroke_fill="#07121b", anchor="ls")
    p = O / f"card_{name}.png"; c.resize((w, h), Image.LANCZOS).save(p); return p
at = {x.get("station"): x for x in tl["scenes"]}; extra, chain, last = [], "", "v2"
for n, (st, ph, tag, *on) in enumerate(CARDS):
    t = at[st]["start"] + (on[0] if on else ON); assert t + LEN < at[st]["end"], st
    extra += ["-loop", "1", "-framerate", "30", "-t", str(LEN), "-i", str(card(ph, tag))]
    chain += (f";[{n+3}:v]format=rgba,fade=in:st=0:d=0.35:alpha=1,fade=out:st={LEN-.4:.2f}:d=0.35:alpha=1,setpts=PTS+{t:.4f}/TB[c{n}]"
              f";[{last}][c{n}]overlay={CX-7}:{CY-7}:eof_action=pass[w{n}]"); last = f"w{n}"
f = (f"[1:v]format=rgba,split[a][b];[a]fade=in:st=0.15:d=0.4:alpha=1,fade=out:st={op-.75:.3f}:d=0.55:alpha=1[a1];[b]fade=out:st={end:.3f}:d=0.6:alpha=1[b1];"
     f"[0:v][a1]overlay=1749:907:enable='lt(t,{op:.3f})':shortest=1[v1];[v1][b1]overlay=1749:907:enable='between(t,{op:.3f},{end+.6:.3f})':shortest=1[v2]") + chain
r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(O / "chunks/list.txt"), "-loop", "1", "-framerate", "30", "-i", str(O / "logo.png"),
    "-i", str(O / "mix.wav"), *extra, "-filter_complex", f, "-map", f"[{last}]", "-map", "2:a", "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30",
    "-c:a", "aac", "-b:a", "256k", "-t", f"{D:.3f}", "-movflags", "+faststart", str(O / "final.mp4")] if "--cards" not in sys.argv else ["true"])
sys.exit(r.returncode)
