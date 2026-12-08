"""冒頭のタイトル場面（約3秒）：上に帯「事件の名前／どうすれば被害にあわない？」、水無瀬が指を立てて首をかしげる。女性の声でタイトルコール。
usage: python3 title.py <frames/s00_title> <out.mp4> [speaker]   → out.mp4 と out.png（帯が出そろった画）"""
import io
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_CAP = os.path.join(HERE, "..", "..", "fonts", "MPLUSRounded1c-ExtraBold.ttf")
FONT_MIN = os.path.join(HERE, "..", "..", "fonts", "ZenOldMincho-Black.ttf")   # 見出しの太い明朝（参考画像の字体）
W, H, FPS, SR = 1080, 1920, 30, 24000
CASE = "運転講習 睡眠薬事件"
Q1, Q2 = "どうすれば", "睡眠薬を飲まされない？"
CALL = "どうすれば睡眠薬を飲まされない？"     # 読点で区切らず、早口で言い切る
SPEAKER = int(sys.argv[3]) if len(sys.argv) > 3 else 14       # 冥鳴ひまり（落ちついた若い女性の声）


def F(size):
    return ImageFont.truetype(FONT_CAP, size)


_GR = {}


def grunge(size, seed):
    """かすれた印刷の手ざわり：0.7〜1 のむら＋小さな白っぽいかすれ。"""
    if (size, seed) not in _GR:
        rng = np.random.default_rng(seed)
        w, h = size
        n = rng.random((h // 6 + 1, w // 6 + 1)).astype(np.float32)
        n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(np.float32) / 255
        sp = (rng.random((h, w)) > 0.985).astype(np.float32)
        sp = np.asarray(Image.fromarray((sp * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) / 255
        _GR[(size, seed)] = (0.78 + 0.22 * n, sp)
    return _GR[(size, seed)]


def mincho(lay, cx, cy, s, size, color, seed=0):
    """参考画像の見出し：太い明朝、かすれた色、黒い太いふち、右下へ落ちる黒い影。"""
    f = ImageFont.truetype(FONT_MIN, size)
    pad = 40
    tw = int(f.getlength(s)) + pad * 2
    th = size + pad * 2
    fill = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(fill).text((tw / 2, th / 2), s, font=f, fill=255, anchor="mm", stroke_width=max(2, size // 34), stroke_fill=255)   # 字をさらに太く
    edge = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(edge).text((tw / 2, th / 2), s, font=f, fill=255, anchor="mm", stroke_width=max(8, size // 11), stroke_fill=255)
    shadow = edge.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(5))
    mul, sp = grunge((tw, th), seed)
    c = np.array(color, np.float32)[None, None, :] * mul[:, :, None]
    c = c * (1 - 0.2 * sp[:, :, None]) + 255 * 0.2 * sp[:, :, None] * 0.6
    col = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    x0, y0 = int(cx - tw / 2), int(cy - th / 2)
    lay.paste((0, 0, 0, 200), (x0 + 7, y0 + 9), shadow)
    lay.paste((10, 8, 8, 255), (x0, y0), edge)
    lay.paste(col, (x0, y0), fill)


FONT_SANS = os.path.join(HERE, "..", "..", "fonts", "NotoSansJP[wght].ttf")
HEAD_FONT = os.environ.get("HEAD_FONT", os.path.join(HERE, "..", "..", "fonts", "cand", "noto-serif-jp-900.ttf"))   # B：Noto Serif JP Black      # sans: Noto Sans JP Black ／ または ttf のパス
SMALL = {"を": 0.82, "？": 0.88, "ば": 1.0}            # 助詞や記号は少し小さく（参考の「の」と同じ）


def _hfont(size):
    if HEAD_FONT == "sans":
        f = ImageFont.truetype(FONT_SANS, size)
        try:
            f.set_variation_by_axes([900])
        except Exception:
            pass
        return f
    return ImageFont.truetype(HEAD_FONT, size)


GAP = 0.07       # 字と字の見える形（インク）のすき間：字の大きさに対する割合。全部の字で同じにする


def _ink(ch, size):
    f = _hfont(int(size * SMALL.get(ch, 1)))
    l, _, r, _ = f.getbbox(ch, anchor="ls")
    return f, l, r


def _profile(ch, size):
    """字の行ごとの左はし・右はし（見える形）。ぼかして、斜めの線も自然に。"""
    f, l, r = _ink(ch, size)
    h = int(size * 1.4)
    m = Image.new("L", (int(r - l) + 4, h), 0)
    ImageDraw.Draw(m).text((2 - l, int(size * 1.1)), ch, font=f, fill=255, anchor="ls")
    a = np.asarray(m.filter(ImageFilter.MaxFilter(int(size * 0.12) | 1))) > 60
    rows = np.where(a.any(1))[0]
    L = np.full(h, np.inf); R = np.full(h, -np.inf)
    for y in rows:
        xs = np.where(a[y])[0]; L[y] = xs[0]; R[y] = xs[-1]
    return f, l, r, L, R


def _layout(s, size):
    """見た目のすき間を一定に：となりの字との、いちばん近い所の距離をそろえる（GAP）。字ごとの左はし x を返す。"""
    xs, prevR, px = [], None, 0.0
    for ch in s:
        f, l, r, L, R = _profile(ch, size)
        if prevR is None:
            x = 0.0
        else:
            d = np.nanmin(np.where(np.isfinite(L) & np.isfinite(prevR), L - prevR, np.inf))   # 字を px と同じ位置に置いた時の行ごとの距離
            if not np.isfinite(d):
                d = 0.0
            x = px + (size * GAP - d)
        xs.append((ch, f, l, r, x))
        prevR = R + (x - (xs[-2][4] if len(xs) > 1 else 0)) if False else R + 0   # 次の比較用（この字の左はし基準）
        px = x
        prevR = R
    return xs


def head_width(s, size, track=None):
    xs = _layout(s, size)
    ch, f, l, r, x = xs[-1]
    return x + (r - l)


def heavy(lay, cx, cy, s, size, color, seed=0, track=-0.05):
    """参考の見出し（Gemini と目で見た分析）：ベタ塗りの強い色＋かすれで欠ける、黒く細いふち、右下にくっきり落ちる黒い影、字を詰める。"""
    pad = int(size * 0.4)
    tw = int(head_width(s, size, track)) + pad * 2
    th = int(size * 1.5) + pad
    fill = Image.new("L", (tw, th), 0)
    edge = Image.new("L", (tw, th), 0)
    df, de = ImageDraw.Draw(fill), ImageDraw.Draw(edge)
    x = pad
    base = th * 0.5 + size * 0.36            # 字の下の線（小さい字も下をそろえる）
    sw = max(3, int(size * 0.035))
    for ch, f, l, r, xx in _layout(s, size):     # 見た目のすき間が一定になる位置に置く
        df.text((x + xx - l, base), ch, font=f, fill=255, anchor="ls")
        de.text((x + xx - l, base), ch, font=f, fill=255, anchor="ls", stroke_width=sw, stroke_fill=255)
    # かすれ：むらのあるノイズと、細いひっかき傷で字を欠く（欠けた所は黒いふちの色が見える）
    rng = np.random.default_rng(seed + 7)
    n = rng.random((th // 5 + 1, tw // 5 + 1)).astype(np.float32)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((tw, th), Image.BICUBIC)).astype(np.float32) / 255
    fine = rng.random((th, tw)).astype(np.float32)
    cut = ((n > 0.86) & (fine > 0.6)) | (fine > 0.996)     # 参考のかすれは控えめ
    scr = Image.new("L", (tw, th), 0)
    ds = ImageDraw.Draw(scr)
    for _ in range(int(tw * th / 30000)):
        x0, y0 = rng.random() * tw, rng.random() * th
        ln, ang = size * (0.1 + rng.random() * 0.3), rng.random() * np.pi
        ds.line((x0, y0, x0 + ln * np.cos(ang), y0 + ln * np.sin(ang)), fill=255, width=max(1, size // 60))
    cut = cut | (np.asarray(scr) > 0)
    fa = np.asarray(fill).astype(np.float32) * (1 - cut.astype(np.float32) * 0.45)
    fill2 = Image.fromarray(fa.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    off = int(size * 0.05)
    shadow = edge.filter(ImageFilter.GaussianBlur(max(1, size // 70)))
    x0, y0 = int(cx - tw / 2), int(cy - th / 2)
    # 字の後ろの黒いもや（参考のように強く、広く）
    haze = edge.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(max(6, size // 5)))
    haze = haze.point(lambda v: min(255, int(v * 1.6)))
    lay.alpha_composite(Image.composite(Image.new("RGBA", (tw, th), (0, 0, 0, 215)), Image.new("RGBA", (tw, th), (0, 0, 0, 0)), haze), (x0, y0))
    lay.paste((0, 0, 0, 235), (x0 + off, y0 + off), shadow)
    lay.paste((8, 6, 6, 255), (x0, y0), edge)
    lay.paste((*color, 255), (x0, y0), fill2)


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def outlined(d, xy, s, f, fill, sw, stroke=(14, 14, 16)):
    d.text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=sw, stroke_fill=stroke)


def hazard(d, y0, y1, phase=0.0, k=1.0):
    """黄色と黒のななめのしま（注意の帯）。"""
    d.rectangle((0, y0, W, y1), fill=(18, 18, 20, 255))
    h = y1 - y0
    step = 92
    for j in range(-3, W // step + 4):
        x = j * step + phase
        d.polygon([(x, y1), (x + step * 0.5, y1), (x + step * 0.5 + h, y0), (x + h, y0)], fill=(int(236 * k), int(186 * k), int(34 * k), 255))
    d.line((0, y0, W, y0), fill=(120, 90, 20, 255), width=2)
    d.line((0, y1, W, y1), fill=(120, 90, 20, 255), width=2)


def caution_tri(d, cx, cy, r, on=1.0):
    """⚠：三角に「！」。on（0〜1）で点滅：明るい時は黄色い三角に黒い「！」、暗い時は暗い三角に金のふち。"""
    pts = [(cx, cy - r), (cx + r * 0.95, cy + r * 0.7), (cx - r * 0.95, cy + r * 0.7)]
    mix = lambda a, b: tuple(int(a[i] + (b[i] - a[i]) * on) for i in range(3)) + (255,)
    d.polygon(pts, fill=mix((40, 20, 12), (255, 214, 0)), outline=mix((232, 186, 60), (20, 16, 10)), width=6)
    mk = mix((236, 170, 50), (20, 16, 10))
    d.rounded_rectangle((cx - 5, cy - r * 0.45, cx + 5, cy + r * 0.25), 4, fill=mk)
    d.ellipse((cx - 6, cy + r * 0.36, cx + 6, cy + r * 0.48), fill=mk)


def gold_text(lay, xy, s, f):
    """金色の字（上が明るく下が濃い）。"""
    m = Image.new("L", lay.size, 0)
    ImageDraw.Draw(m).text(xy, s, font=f, anchor="mm", fill=255)
    bb = m.getbbox()
    if not bb:
        return
    grad = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(bb[1], bb[3] + 1):
        u = (y - bb[1]) / max(1, bb[3] - bb[1])
        c = (int(250 - 60 * u), int(214 - 80 * u), int(120 - 70 * u), 255)
        gd.line((bb[0], y, bb[2], y), fill=c)
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    sh.paste((10, 6, 4, 200), (0, 0), m.filter(ImageFilter.MaxFilter(5)))
    lay.alpha_composite(sh, (0, 3))
    lay.paste(grad, (0, 0), m)


BAND_Y1 = 520


def banner(g, t, appear=None):
    """参考元の型：上下に注意のしま、まん中上に事件の名前（⚠）、見出し2行。
    appear を渡すと：帯と事件名は最初から出ていて、見出しは appear 秒から少しずつ出る（短い冒頭用）。"""
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    u = 1.0 if appear is not None else ease(t / 0.3)
    off = int(-BAND_Y1 * (1 - u))
    # 帯の地：濃い灰色（上が少し明るい）
    for y in range(0, BAND_Y1):
        k = y / BAND_Y1
        c = int(62 - 22 * k)
        d.line((0, y + off, W, y + off), fill=(c, c, c + 2, 238))
    flick = 0.86 + 0.14 * (0.5 + 0.5 * np.sin(t * 2 * np.pi * 2.2))       # しま模様：軽く明滅しながら、速く流す
    hazard(d, off, off + 48, phase=(-t * 220) % 92, k=flick)
    hazard(d, off + BAND_Y1 - 44, off + BAND_Y1, phase=(t * 220) % 92, k=flick)
    # 事件の名前（金）と ⚠
    u2 = 1.0 if appear is not None else ease((t - 0.2) / 0.35)
    if u2 > 0:
        f = F(64)
        name = f"- {CASE} -"
        tw = f.getlength(name)
        cy = off + 112
        gl = Image.new("RGBA", g.size, (0, 0, 0, 0))
        dd = ImageDraw.Draw(gl)               # 事件名：目立つ白い字に、黒い太いふち＋オレンジの光
        glow = Image.new("L", g.size, 0)
        ImageDraw.Draw(glow).text((W / 2, cy), name, font=f, fill=255, anchor="mm", stroke_width=10, stroke_fill=255)
        gl.paste((255, 120, 0, 150), (0, 0), glow.filter(ImageFilter.GaussianBlur(10)))
        dd.text((W / 2, cy), name, font=f, fill=(255, 255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(10, 8, 6, 255))
        tl = Image.new("RGBA", g.size, (0, 0, 0, 0))                  # ⚠：参考のように、ふわっと消えて、また現れる（1秒に約1.6回）
        td = ImageDraw.Draw(tl)
        caution_tri(td, W / 2 - tw / 2 - 82, cy + 2, 58, 1.0)
        caution_tri(td, W / 2 + tw / 2 + 82, cy + 2, 58, 1.0)
        ph = (t * 1.6) % 1
        ta = 1.0 if ph < 0.45 else (max(0.0, 1 - (ph - 0.45) / 0.15) if ph < 0.6 else (0.0 if ph < 0.85 else (ph - 0.85) / 0.15))
        tl.putalpha(tl.getchannel("A").point(lambda v: int(v * ta)))
        gl.alpha_composite(tl)
        a = gl.split()[3].point(lambda v: int(v * u2))
        gl.putalpha(a)
        lay.alpha_composite(gl)
    # 見出し：黄色「どうすれば」、赤「睡眠薬を飲まされない？」（参考の色：黄 #FFE500・赤 #E60012）。少し大きく出て、もとの大きさに
    for k, (s_, y, col) in enumerate(((Q1, 248, (239, 221, 83)), (Q2, 392, (210, 56, 49)))):     # 参考の色（画素の中央値）
        uk = ((appear - 0.05 - 0.12 * k) / 0.18) if appear is not None else (t - 0.4 - 0.15 * k) / 0.22
        if uk <= 0:
            continue
        size = 150
        while head_width(s_, size) > W - 60:
            size -= 4
        sc = 1.0 + 0.2 * max(0.0, 1 - uk) if uk < 1 else 1.0
        heavy(lay, W / 2, y + off, s_, int(size * sc), col, seed=k)
    g.alpha_composite(lay)


def grade(im):
    a = np.asarray(im).astype(np.float32) / 255
    a = a ** 0.82 * 1.02
    a = a * np.array([0.94, 1.0, 1.08], np.float32)
    m = a.mean(axis=2, keepdims=True)
    a = m + (a - m) * 0.9
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def post(path, data=None, params=None):
    q = urllib.parse.urlencode(params or {})
    req = urllib.request.Request(f"http://127.0.0.1:50021{path}?{q}", data=json.dumps(data).encode() if data is not None else b"",
                                 method="POST", headers={"Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=120).read()


def voice():
    aq = json.loads(post("/audio_query", None, {"text": CALL, "speaker": SPEAKER}))
    aq.update(speedScale=1.38, pitchScale=0.0, intonationScale=1.2, prePhonemeLength=0.03, postPhonemeLength=0.1, outputSamplingRate=SR, outputStereo=False)
    wav = post("/synthesis", aq, {"speaker": SPEAKER})
    with wave.open(io.BytesIO(wav)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def chime():
    """チリン：高い鈴の音（倍音が少しずれて、ゆっくり消える）。"""
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for f0, a, dec in ((2093, 1.0, 0.55), (2637, 0.6, 0.45), (3136, 0.45, 0.35), (4186, 0.3, 0.25), (5274, 0.18, 0.18)):
        x += a * np.sin(2 * np.pi * f0 * t + 0.3 * np.sin(2 * np.pi * 6 * t)) * np.exp(-t / dec)
    x2 = np.zeros(n); d = int(0.11 * SR)                     # 「チ・リン」：少し遅れて2つめ
    x2[d:] = x[: n - d] * 0.7
    y = (x + x2) * np.minimum(1, t / 0.003)
    return (y / np.abs(y).max() * 0.38).astype(np.float32)


def main(src, out):
    tmp = out + "_frames"
    os.makedirs(tmp, exist_ok=True)
    fs = sorted(f for f in os.listdir(src) if f.startswith("f_"))
    x = voice()
    dur = max(len(fs) / FPS, 0.3 + len(x) / SR + 0.4)
    n = int(round(dur * FPS))
    for i in range(n):
        t = i / FPS
        im = grade(Image.open(os.path.join(src, fs[min(i, len(fs) - 1)])).convert("RGB").resize((W, H)))
        g = im.convert("RGBA")
        banner(g, t)
        g.convert("RGB").save(os.path.join(tmp, f"c_{i:04d}.jpg"), quality=93)
    Image.open(os.path.join(tmp, f"c_{n - 1:04d}.jpg")).save(os.path.splitext(out)[0] + ".png")
    a = np.zeros(int(dur * SR))
    c = chime()
    a[:min(len(a), len(c))] += c[:len(a)]
    s0 = int(0.3 * SR)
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
