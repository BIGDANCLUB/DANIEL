"""冒頭タイトル（短い版）：最初から帯、⚠はふわっと点滅、下に水無瀬（腰から上・紙の切り絵）：疑問 → 笑顔、
顔の左右にキーワードの小物（カプセル薬）、背景は本編の場面をうっすら透かす。読み上げが終わったらすぐ本編へ。
usage: python3 title2.py <背景の画像> <out.mp4> [speaker]"""
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import title as T  # noqa: E402

W, H, FPS, SR = T.W, T.H, T.FPS, T.SR
CUT = os.path.join(HERE, "..", "paper", "cut")
PAPER = (243, 234, 214)
INK = (96, 62, 34)


def paper_card(png, height):
    """切り抜いた絵を、紙の切り絵に：クリーム色の紙のふち＋茶色の細い線＋紙の手ざわり。"""
    im = Image.open(png).convert("RGBA")
    k = height / im.height
    im = im.resize((int(im.width * k), int(height)), Image.LANCZOS)
    a = im.getchannel("A")
    pad = 30
    big = Image.new("L", (im.width + pad * 2, im.height + pad), 0)
    big.paste(a, (pad, pad))
    rim = big.filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: 255 if v > 110 else 0)
    line = rim.filter(ImageFilter.MaxFilter(5))
    card = Image.new("RGBA", big.size, (0, 0, 0, 0))
    card.paste((*INK, 255), (0, 0), line)
    rng = np.random.default_rng(3)
    tex = (rng.random((big.size[1], big.size[0])) * 18 - 9).astype(np.int16)
    pc = np.clip(np.array(PAPER, np.int16)[None, None, :] + tex[:, :, None], 0, 255).astype(np.uint8)
    card.paste(Image.fromarray(pc, "RGB").convert("RGBA"), (0, 0), rim)
    card.alpha_composite(im, (pad, pad))
    return card


def capsule(angle, scale=1.0, c1=(214, 52, 52), c2=(250, 248, 240)):
    """カプセル薬（紙の小物）：半分が赤・半分が白、茶色のふち、光。"""
    w, h = int(190 * scale), int(78 * scale)
    m = 14
    im = Image.new("RGBA", (w + m * 2, h + m * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((m - 6, m - 6, m + w + 6, m + h + 6), (h + 12) // 2, fill=(*PAPER, 255), outline=(*INK, 255), width=4)   # 紙のふち
    d.rounded_rectangle((m, m, m + w, m + h), h // 2, fill=(*c2, 255), outline=(60, 40, 30, 255), width=3)
    half = Image.new("L", im.size, 0)
    ImageDraw.Draw(half).rounded_rectangle((m, m, m + w, m + h), h // 2, fill=255)
    left = Image.new("L", im.size, 0)
    ImageDraw.Draw(left).rectangle((0, 0, m + w // 2, im.height), fill=255)
    im.paste((*c1, 255), (0, 0), Image.fromarray(np.minimum(np.asarray(half), np.asarray(left))))
    d.line((m + w // 2, m + 3, m + w // 2, m + h - 3), fill=(60, 40, 30, 255), width=3)
    d.rounded_rectangle((m + h // 3, m + h // 5, m + w - h // 3, m + h // 3), h // 10, fill=(255, 255, 255, 150))   # 光
    d.rounded_rectangle((m, m, m + w, m + h), h // 2, outline=(60, 40, 30, 255), width=3)
    return im.rotate(angle, resample=Image.BICUBIC, expand=True)


CHIRIN = os.path.join(HERE, "..", "sfx", "chirin.mp3")    # ユーザー提供の「チリン」


def chirin():
    if not os.path.exists(CHIRIN):
        return T.chime()
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", CHIRIN, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    return x / (np.abs(x).max() + 1e-9) * 0.5


def background(src):
    """本編の場面をうっすら：明るく白っぽく、少しぼかす。"""
    im = Image.open(src).convert("RGB").resize((W, H))
    im = T.grade(im).filter(ImageFilter.GaussianBlur(3))
    a = np.asarray(im).astype(np.float32)
    a = a * 0.45 + 255 * 0.55
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")


def shadowed(g, card, x, y, sq=1.0, rot=0.0):
    """紙の切り絵を置く（影つき）。sq：横のつぶれ（めくり）。"""
    c = card
    if sq < 0.999:
        c = c.resize((max(2, int(c.width * sq)), c.height))
    if abs(rot) > 1e-3:
        c = c.rotate(rot, resample=Image.BICUBIC, expand=True, center=(c.width / 2, c.height))
    sh = Image.new("RGBA", c.size, (0, 0, 0, 0))
    sh.paste((40, 24, 10, 120), (0, 0), c.getchannel("A").filter(ImageFilter.GaussianBlur(10)))
    g.alpha_composite(sh, (int(x - c.width / 2 + 14), int(y - c.height + 18)))
    g.alpha_composite(c, (int(x - c.width / 2), int(y - c.height)))


def main(bg_src, out):
    speaker = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    T.SPEAKER = speaker
    x = T.voice()
    v0 = 0.12
    vend = v0 + len(x) / SR
    dur = vend + 0.45                        # 言い終わったら、すぐ本編へ
    n = int(round(dur * FPS))
    bg = background(bg_src)
    top = T.BAND_Y1 - 20
    hgt = H - top + 40                       # 帯の下いっぱい（腰は画面の下で切れる）
    cards = {k: paper_card(os.path.join(CUT, f"{k}.png"), hgt) for k in ("T01", "T03")}
    caps = [(capsule(-28, 0.95), 175, 860, 0.0), (capsule(22, 0.7, (52, 120, 214)), 120, 1130, 1.3),
            (capsule(18, 0.9, (226, 168, 40)), 905, 820, 0.7), (capsule(-35, 0.7), 960, 1090, 2.1)]
    tmp = out + "_frames"
    os.makedirs(tmp, exist_ok=True)
    tswap = v0 + (vend - v0) * 0.55             # 解決の顔：読み上げの半ばすぎ（「飲まされない」のあたり）で
    for i in range(n):
        t = i / FPS
        g = bg.copy()
        zoom = 1 + 0.03 * t / dur                     # 背景はゆっくり寄る
        if zoom > 1:
            z = g.resize((int(W * zoom), int(H * zoom)))
            g = z.crop(((z.width - W) // 2, (z.height - H) // 2, (z.width - W) // 2 + W, (z.height - H) // 2 + H))
        # 小物：ふわふわ浮く（水無瀬のうしろ側から少し前に）
        for c, cx, cy, ph in caps:
            g.alpha_composite(c, (int(cx - c.width / 2), int(cy - c.height / 2 + 14 * np.sin(t * 3 + ph))))
        # 水無瀬：疑問（T01）→ 笑顔（T03）。切りかえは紙をめくるように横につぶれて、はずむ
        key = "T01" if t < tswap else "T03"
        sq, rot, lift = 1.0, -1.6 * np.sin(min(1, t / 0.4) * np.pi / 2), 0
        if abs(t - tswap) < 0.09:
            sq = max(0.05, abs(t - tswap) / 0.09)
        if t >= tswap:
            e = t - tswap
            rot = 1.2 * np.sin(e * 14) * np.exp(-e * 5)
            lift = -26 * np.sin(min(np.pi, e * 9)) * (e < 0.35)
        shadowed(g, cards[key], W / 2, H + 40 + lift, sq, rot)
        T.banner(g, 2.0 + t, appear=t)
        g.convert("RGB").save(os.path.join(tmp, f"c_{i:04d}.jpg"), quality=93)
    Image.open(os.path.join(tmp, f"c_{n - 1:04d}.jpg")).save(os.path.splitext(out)[0] + ".png")
    a = np.zeros(int(dur * SR))
    ch = chirin()
    a[:min(len(a), len(ch))] += ch[:len(a)]
    s0 = int(v0 * SR)
    a[s0:s0 + len(x)] += x[: len(a) - s0]
    a = a / (np.abs(a).max() + 1e-9) * 0.85
    wp = out + ".wav"
    with wave.open(wp, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((a * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "c_%04d.jpg"), "-i", wp,
                    "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
    print("wrote", out, f"{dur:.2f}s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
