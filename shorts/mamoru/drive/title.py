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
W, H, FPS, SR = 1080, 1920, 30, 24000
CASE = "運転講習 睡眠薬事件"
Q1, Q2 = "どうすれば", "睡眠薬を飲まされない？"
CALL = "どうすれば、睡眠薬を、飲まされない？"
SPEAKER = int(sys.argv[3]) if len(sys.argv) > 3 else 14       # 冥鳴ひまり（落ちついた若い女性の声）


def F(size):
    return ImageFont.truetype(FONT_CAP, size)


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def outlined(d, xy, s, f, fill, sw, stroke=(14, 14, 16)):
    d.text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=sw, stroke_fill=stroke)


def hazard(d, y0, y1, phase=0.0):
    """黄色と黒のななめのしま（注意の帯）。"""
    d.rectangle((0, y0, W, y1), fill=(18, 18, 20, 255))
    h = y1 - y0
    step = 92
    for k in range(-3, W // step + 4):
        x = k * step + phase
        d.polygon([(x, y1), (x + step * 0.5, y1), (x + step * 0.5 + h, y0), (x + h, y0)], fill=(236, 186, 34, 255))
    d.line((0, y0, W, y0), fill=(120, 90, 20, 255), width=2)
    d.line((0, y1, W, y1), fill=(120, 90, 20, 255), width=2)


def caution_tri(d, cx, cy, r):
    """⚠：暗い三角に金のふちと「！」。"""
    pts = [(cx, cy - r), (cx + r * 0.95, cy + r * 0.7), (cx - r * 0.95, cy + r * 0.7)]
    d.polygon(pts, fill=(40, 20, 12, 255), outline=(232, 186, 60, 255), width=6)
    d.rounded_rectangle((cx - 5, cy - r * 0.45, cx + 5, cy + r * 0.25), 4, fill=(236, 170, 50, 255))
    d.ellipse((cx - 6, cy + r * 0.36, cx + 6, cy + r * 0.48), fill=(236, 170, 50, 255))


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


BAND_Y1 = 610


def banner(g, t):
    """参考元の型：上下に注意のしま、まん中上に事件の名前（金・⚠）、赤い大きな字（白いふち）2行。"""
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    u = ease(t / 0.3)
    off = int(-BAND_Y1 * (1 - u))
    # 帯の地：濃い灰色（上が少し明るい）
    for y in range(0, BAND_Y1):
        k = y / BAND_Y1
        c = int(62 - 22 * k)
        d.line((0, y + off, W, y + off), fill=(c, c, c + 2, 238))
    hazard(d, off, off + 64, phase=-t * 40)
    hazard(d, off + BAND_Y1 - 58, off + BAND_Y1, phase=t * 40)
    # 事件の名前（金）と ⚠
    u2 = ease((t - 0.2) / 0.35)
    if u2 > 0:
        f = F(64)
        name = f"- {CASE} -"
        tw = f.getlength(name)
        cy = off + 148
        gl = Image.new("RGBA", g.size, (0, 0, 0, 0))
        gold_text(gl, (W / 2, cy), name, f)
        dd = ImageDraw.Draw(gl)
        caution_tri(dd, W / 2 - tw / 2 - 70, cy - 4, 46)
        caution_tri(dd, W / 2 + tw / 2 + 70, cy - 4, 46)
        a = gl.split()[3].point(lambda v: int(v * u2))
        gl.putalpha(a)
        lay.alpha_composite(gl)
    # 赤い大きな字（白いふち）：少し大きく出て、もとの大きさに
    for k, (s_, y) in enumerate(((Q1, 300), (Q2, 448))):
        uk = (t - 0.4 - 0.15 * k) / 0.22
        if uk <= 0:
            continue
        sc = 1.0 + 0.2 * max(0.0, 1 - uk) if uk < 1 else 1.0
        size = 126
        while F(size).getlength(s_) > W - 90:
            size -= 4
        f = F(int(size * sc))
        # 外がわに細い暗いふち → 白い太いふち → 赤
        shl = Image.new("L", g.size, 0)
        ImageDraw.Draw(shl).text((W / 2, y + off + 7), s_, font=f, fill=255, anchor="mm", stroke_width=15, stroke_fill=255)
        lay.paste((0, 0, 0, 110), (0, 0), shl.filter(ImageFilter.GaussianBlur(4)))
        m = Image.new("L", (W, 260), 0)                      # 字と白いふちの形 → 外から塗って、残った穴（字の中のすき間）を白でうめる
        ImageDraw.Draw(m).text((W / 2, 130), s_, font=f, fill=255, anchor="mm", stroke_width=12, stroke_fill=255)
        ImageDraw.floodfill(m, (0, 0), 128)
        holes = m.point(lambda v: 255 if v == 0 else 0)
        lay.paste((255, 255, 255, 255), (0, int(y + off - 130)), holes)
        d.text((W / 2, y + off), s_, font=f, fill=(228, 18, 30, 255), anchor="mm", stroke_width=12, stroke_fill=(255, 255, 255, 255))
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
    aq.update(speedScale=1.12, pitchScale=0.0, intonationScale=1.25, prePhonemeLength=0.05, postPhonemeLength=0.1, outputSamplingRate=SR, outputStereo=False)
    wav = post("/synthesis", aq, {"speaker": SPEAKER})
    with wave.open(io.BytesIO(wav)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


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
