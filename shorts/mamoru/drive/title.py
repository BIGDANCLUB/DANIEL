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
Q1, Q2 = "どうすれば", "被害にあわない？"
CALL = "運転講習、睡眠薬事件。どうすれば、被害にあわない？"
SPEAKER = int(sys.argv[3]) if len(sys.argv) > 3 else 14       # 冥鳴ひまり（落ちついた若い女性の声）


def F(size):
    return ImageFont.truetype(FONT_CAP, size)


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def outlined(d, xy, s, f, fill, sw, stroke=(14, 14, 16)):
    d.text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=sw, stroke_fill=stroke)


def banner(g, t):
    """上の帯：赤い札（事件の名前）が上から下りてきて、黄色い大きな問いがはずんで出る。"""
    lay = Image.new("RGBA", g.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    # 帯の地：紺の紙（少し透ける）、下のふちに黄色い線
    u = ease(t / 0.35)
    y1 = int(640 * u)
    if y1 > 0:
        d.rectangle((0, 0, W, y1), fill=(24, 32, 58, 225))
        d.rectangle((0, y1 - 12, W, y1), fill=(242, 196, 48, 255))
    # 赤い札：事件の名前
    u2 = ease((t - 0.15) / 0.35)
    if u2 > 0:
        f = F(70)
        tw = f.getlength(CASE)
        cy = int(-80 + (210 + 80) * u2)
        d.rounded_rectangle((W / 2 - tw / 2 - 44, cy - 62, W / 2 + tw / 2 + 44, cy + 62), 22, fill=(214, 38, 50, 255), outline=(255, 255, 255, 255), width=6)
        outlined(d, (W / 2, cy), CASE, f, (255, 255, 255), 0)
    # 黄色の問い（2行）：少し大きく出て、もとの大きさに
    for k, (s, y) in enumerate(((Q1, 360), (Q2, 505))):
        uk = (t - 0.45 - 0.18 * k) / 0.25
        if uk <= 0:
            continue
        sc = 1.0 + 0.18 * max(0.0, 1 - uk) if uk < 1 else 1.0
        f = F(int(118 * sc))
        outlined(d, (W / 2, y), s, f, (255, 222, 60), 10)
    sh = lay.filter(ImageFilter.GaussianBlur(6))
    shadow = Image.new("RGBA", g.size, (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 120), (0, 0), sh.split()[3])
    g.alpha_composite(shadow, (0, 8))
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
