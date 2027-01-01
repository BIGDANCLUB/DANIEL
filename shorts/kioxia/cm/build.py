"""国宝CMパロディ（16:9・約30秒）。参考CMのテンポと文字の出し方だけを手本にし、
映像・音・ロゴは使わず、すべて自作の図形・文字・音で作る。
usage: python3 build.py 出力.mp4"""
import io, json, math, os, subprocess, sys, urllib.request, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, SR = 1920, 1080, 30, 24000
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "../../fonts/NotoSansJP[wght].ttf")
CYAN, MAG, YEL, NAVY = (38, 198, 234), (214, 0, 126), (250, 220, 10), (8, 52, 92)
K, Wh = (12, 12, 12), (255, 255, 255)
_F = {}
def font(size, wt=900):
    k = (size, wt)
    if k not in _F:
        f = ImageFont.truetype(FONT, size); f.set_variation_by_axes([wt]); _F[k] = f
    return _F[k]
ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3

# ---- 声（VOICEVOX 青山龍星）。参考の各行の始まりに合わせ、長い行だけ後ろへずらす ----
SPK = 13
LINES = [  # (参考の開始秒, 枠の秒, 読み, id)
    (0.55, 1.0, "エーアイは進化した。", "l1"),
    (1.75, 1.9, "社員のボーナス、は、追いついているか？", "l2"),
    (3.9, 3.6, "2026年、世界初、利益3.5兆円企業が、社員ボーナスわずか10万円。", "l3"),
    (7.7, 3.6, "その賞与で、ジェーティーシーの進化に貢献してきたキオクシア。", "l4"),
    (11.7, 4.1, "今、国宝株は、膨大な数の退場者を記録しはじめている。", "l5"),
    (16.2, 0.8, "積み上げ、", "l6"),
    (17.1, 1.3, "カモレベルの投資力で、", "l7"),
    (18.7, 2.6, "損失をさらに大容量へ。", "l8"),
    (22.0, 1.7, "キオクシアは挑み続ける。", "l9"),
    (23.9, 1.4, "進化する含み損を、", "l10"),
    (25.4, 2.2, "入金のチカラで支えるため。", "l11"),
]
def post(path, data=None):
    r = urllib.request.Request("http://127.0.0.1:50021" + path, data=data, headers={"Content-Type": "application/json"}, method="POST")
    return urllib.request.urlopen(r, timeout=120).read()
def tts(text, speed):
    q = json.loads(post("/audio_query?speaker=%d&text=%s" % (SPK, urllib.parse.quote(text))))
    q.update(speedScale=speed, pitchScale=-0.02, intonationScale=1.15, prePhonemeLength=0.0, postPhonemeLength=0.0, outputSamplingRate=SR)
    w = wave.open(io.BytesIO(post("/synthesis?speaker=%d" % SPK, json.dumps(q).encode())))
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
import urllib.parse
def voices():
    out, shift = {}, 0.0
    for st, slot, text, k in LINES:
        x = tts(text, 1.05)
        d = len(x) / SR
        if d > slot:                                  # 枠に入るまで速く（上限1.45倍）
            sp = min(1.45, 1.05 * d / slot); x = tts(text, sp); d = len(x) / SR
        st += shift
        out[k] = (st, d, x)
        over = d - slot
        if over > 0.15: shift += over                 # 入りきらない分だけ、後ろをずらす
    return out, shift

# ---- 音楽（自作・120BPM のシンセ）----
def music(dur):
    n = int(dur * SR); t = np.arange(n) / SR; a = np.zeros(n, np.float32)
    beat = 0.5
    notes = [57, 64, 69, 72, 69, 64, 60, 64]          # Am のアルペジオ
    for i in range(int(dur / (beat / 2))):
        s = int(i * beat / 2 * SR); L = int(0.22 * SR)
        f = 440 * 2 ** ((notes[i % 8] + (5 if (i // 16) % 2 else 0) - 69) / 12)
        tt = np.arange(L) / SR
        g = 0.05 * min(1.0, 0.35 + i * beat / 2 / 20)  # 後半へ少しずつ高まる
        a[s:s + L] += (g * np.sign(np.sin(2 * np.pi * f * tt)) * np.exp(-tt * 14))[: n - s]
    for i in range(int(dur / beat)):                  # キック（3.5秒から）
        if i * beat < 3.5: continue
        s = int(i * beat * SR); L = int(0.18 * SR); tt = np.arange(L) / SR
        a[s:s + L] += (0.22 * np.sin(2 * np.pi * (55 + 90 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 18))[: n - s]
    pad = 0.035 * (np.sin(2 * np.pi * 110 * t) + np.sin(2 * np.pi * 164.8 * t) + np.sin(2 * np.pi * 220.5 * t))
    a += pad.astype(np.float32)
    k = np.ones(40) / 40; a = np.convolve(a, k, "same")  # 角を丸める
    fade = np.minimum(1, np.minimum(t / 0.4, (dur - t) / 1.5)); return a * np.clip(fade, 0, 1)
def whoosh(L=0.35):
    tt = np.arange(int(L * SR)) / SR
    x = np.random.RandomState(1).randn(len(tt)) * np.sin(np.pi * tt / L) ** 2
    return np.convolve(x, np.ones(30) / 30, "same").astype(np.float32) * 0.25

# ---- 絵 ----
def text(d, xy, s, size, fill, anchor="la", wt=900):
    d.text(xy, s, font=font(size, wt), fill=fill, anchor=anchor)
def twolor(d, x, y, parts, size):                     # [(文字, 色)...] を続けて書く
    for s, c in parts:
        d.text((x, y), s, font=font(size), fill=c); x += d.textlength(s, font=font(size))
    return x
def reveal(s, p):                                     # p(0-1) で1文字ずつ出す
    return s[: max(0, math.ceil(len(s) * min(1, p)))]
def chair():
    im = Image.open(os.path.join(HERE, "chair.png")).convert("RGB")
    return im
CH = None
_L = {}
def live(g, name, p):
    """Astra の実写風の静止画を、ゆっくり寄りながら敷く。無ければ False。"""
    f = os.path.join(HERE, "live", name + ".png")
    if not os.path.exists(f): return False
    if name not in _L:
        im = Image.open(f).convert("RGB"); r = max(W * 1.12 / im.width, H * 1.12 / im.height)
        _L[name] = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    im = _L[name]; z = 1.0 + 0.10 * p; cw, ch = im.width / (1.12 * z) * 1.0, im.height / (1.12 * z) * 1.0
    cw, ch = W * 1.12 / z / 1.12 * (im.width / (W * 1.12)) * 1.12, 0
    cw = im.width / z; ch = cw * H / W
    x0 = (im.width - cw) / 2 + (im.width - cw) * 0.3 * (p - 0.5); y0 = (im.height - ch) / 2
    g.paste(im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch)), (0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 70)); g.paste(sh, (0, 0), sh)
    return True
def scene(t, T, g):
    """t: 秒。T: 各行の (開始, 長さ)。g: RGB 画像に描く。"""
    global CH
    d = ImageDraw.Draw(g)
    def at(k): return T[k][0]
    c3, c4, c5, c6, c7, c8, c9, c10, c11 = at("l3") - 0.4, at("l4") - 0.3, at("l5") - 0.3, at("l6") - 0.3, at("l7") - 0.15, at("l8") - 0.2, at("l9") - 0.3, at("l10") - 0.2, at("l11") - 0.2
    end = T["l11"][0] + T["l11"][1] + 0.5
    if t < at("l2") - 0.25:                            # 1 水色「AIは進化した。」
        g.paste(CYAN, (0, 0, W, H)); x = -900 * (1 - ease((t - 0.1) / 0.4))
        text(d, (60 + x, 540), "AIは進化した。", 262, K, "lm")
    elif t < c3:                                       # 2 水色「ボーナスは、追いついているか？」
        g.paste(CYAN, (0, 0, W, H)); u = t - (at("l2") - 0.25); y = 1100 * (1 - ease(u / 0.35))
        x = twolor(d, 80, 90 + y, [("ボーナス", K), ("は、", Wh)], 230)
        text(d, (80, 400 + y), "追いついて", 230, Wh); text(d, (80, 710 + y), "いるか？", 230, Wh)
    elif t < c4:                                       # 3 マゼンタ「2026 / 世界初 / 表 / 会長」
        g.paste(MAG, (0, 0, W, H)); u = t - c3
        if u < 0.9:
            sz = int(1100 - 560 * ease(u / 0.5)); text(d, (W / 2, H / 2), "2026", sz, Wh, "mm")
        else:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.text((720, 470), "2026", font=font(560), fill=(255, 255, 255, 70), anchor="mm"); g.paste(lay, (0, 0), lay)
            v = u - 0.9
            twolor(d, 70, 40, [(reveal("世界", v / 0.2), K), (reveal("初", (v - 0.2) / 0.1), Wh)], 150)
            text(d, (70, 250), reveal("利益3.5兆円企業が", (v - 0.3) / 0.5), 118, Wh)
            if v > 0.9:                                # 比較表
                rows = [("サムスン", "8,400万円", Wh, K), ("SKハイニックス", "8,500万円", Wh, K), ("国宝（社員の追加ボーナス）", "わずか10万円", YEL, K)]
                for i, (a_, b_, bg, fg) in enumerate(rows):
                    p = ease((v - 0.9 - i * 0.18) / 0.3)
                    if p <= 0: continue
                    y = 440 + i * 150; x0 = int(70 - 800 * (1 - p))
                    d.rectangle((x0, y, x0 + 1130, y + 130), fill=bg)
                    text(d, (x0 + 30, y + 65), a_, 44 if i == 2 else 74, fg, "lm"); text(d, (x0 + 1100, y + 65), b_, 84 if i == 2 else 96, MAG if i == 2 else fg, "rm")
                text(d, (70, 905), "特別ボーナス（報道・SNSより。国宝は業績連動の上乗せ額。条件は各社で異なる）", 30, Wh, wt=500)
            if v > 1.5:                                # 会長の写真
                if CH is None: CH = chair().resize((520, 520), Image.LANCZOS)
                p = ease((v - 1.5) / 0.35); x0 = int(1310 + 700 * (1 - p))
                d.rectangle((x0 - 14, 300, x0 + 534, 848), fill=Wh); g.paste(CH, (x0, 314))
                d.rectangle((x0 - 14, 860, x0 + 534, 985), fill=K)
                text(d, (x0 + 260, 922), "※会長は44億円", 66, YEL, "mm")
    elif t < c6:                                       # 4・5 自作の背景＋小さい字幕（色つきの箱）
        second = t >= c5
        u = t - (c5 if second else c4)
        top, bot = ((18, 30, 52), (60, 84, 120)) if not second else ((34, 16, 28), (110, 40, 70))
        grad = np.linspace(0, 1, H)[:, None, None]
        g.paste(Image.fromarray((np.array(top) * (1 - grad) + np.array(bot) * grad).astype(np.uint8).repeat(W, 1)), (0, 0)); d = ImageDraw.Draw(g)
        pre = "b" if second else "a"; n = max(1, sum(os.path.exists(os.path.join(HERE, "live", f"{pre}{i}.png")) for i in range(1, 9)))
        seg = (c6 - c5) if second else (c5 - c4); k = min(n - 1, int(u / (seg / n))); pk = (u - k * seg / n) / (seg / n)
        has = live(g, ("b" if second else "a") + str(k + 1), pk); d = ImageDraw.Draw(g)
        if has:
            parts = ([("今、", None), ("国宝株", "box"), ("は膨大な数の", None), ("退場者", "box"), ("を記録しはじめている。", None)] if second else
                     [("その賞与", "box"), ("で、", None), ("JTC", "box"), ("の進化に貢献してきたキオクシア。", None)]); col = MAG if second else CYAN
        elif not second:                               # オフィスのビル（窓の明かりが増える）
            rs = np.random.RandomState(4)
            for i in range(9):
                bx = 60 + i * 210 - int(u * 25); bh = rs.randint(330, 760); d.rectangle((bx, H - bh, bx + 170, H), fill=(28, 40, 66))
                for wy in range(H - bh + 30, H - 30, 58):
                    for wx in range(bx + 18, bx + 150, 40):
                        on = rs.rand() < 0.25 + 0.12 * u
                        d.rectangle((wx, wy, wx + 24, wy + 34), fill=(255, 226, 130) if on else (44, 60, 92))
            parts = [("その賞与", "box"), ("で、", None), ("JTC", "box"), ("の進化に貢献してきたキオクシア。", None)]; col = CYAN
        else:                                          # 右下がりのチャートと、出ていく人
            pts = [(120 + i * 70, 260 + i * 19 + 60 * math.sin(i * 1.7)) for i in range(int(min(25, 2 + u * 9)))]
            if len(pts) > 1: d.line(pts, fill=(255, 70, 90), width=12, joint="curve")
            for i in range(int(u * 6)):
                px = 1850 - (u * 6 - i) * 150; py = 930
                d.ellipse((px - 22, py - 120, px + 22, py - 76), fill=(230, 230, 236)); d.rectangle((px - 26, py - 72, px + 26, py), fill=(230, 230, 236))
            d.rectangle((1780, 760, 1900, 950), fill=(20, 20, 24)); text(d, (1840, 735), "EXIT", 40, (120, 255, 140), "mm")
            parts = [("今、", None), ("国宝株", "box"), ("は膨大な数の", None), ("退場者", "box"), ("を記録しはじめている。", None)]; col = MAG
        full = "".join(p for p, _ in parts); nshow = math.ceil(len(full) * min(1, u / 2.2)); f = font(58, 700)
        x = W / 2 - d.textlength(full, font=f) / 2; y = 520; n = 0
        for s, box in parts:
            s2 = s[: max(0, nshow - n)]; n += len(s)
            if not s2: break
            w = d.textlength(s2, font=f)
            if box: d.rectangle((x - 6, y - 8, x + w + 6, y + 78), fill=col)
            d.text((x, y), s2, font=f, fill=K if box else Wh); x += w
    elif t < c7:                                       # 6 紺「積み上げ」＋積み上がる層
        g.paste(NAVY, (0, 0, W, H)); u = t - c6
        for i in range(int(min(9, u * 12))):
            y = H - 90 - i * 95; d.rounded_rectangle((120, y, 1000, y + 70), 30, fill=(240, 120, 100) if i % 2 else (60, 190, 220))
        s = reveal("積み上げ", u / 0.4); x = 1200
        for i, ch in enumerate(s):
            last = i == len(s) - 1 and len(s) < 4
            d.text((x, 450), ch, font=font(150), fill=MAG if last else Wh); x += d.textlength(ch, font=font(150))
    elif t < c8:                                       # 7 水色「カモレベルの投資力で」＋金の円盤
        g.paste(CYAN, (0, 0, W, H)); u = t - c7
        twolor(d, 80, 60, [(reveal("カモレベル", u / 0.3), K), (reveal("の", (u - 0.3) / 0.05), Wh)], 170)
        text(d, (80, 290), reveal("投資力で", (u - 0.35) / 0.25), 170, Wh)
        cx, cy = 1350, 720; rx = 430; ry = int(90 + 250 * ease(u / 1.2))
        for r in range(0, 40):
            k = r / 40; col = (int(250 - 60 * k), int(190 - 110 * k), int(60 + 120 * k))
            d.ellipse((cx - rx * (1 - k), cy - ry * (1 - k), cx + rx * (1 - k), cy + ry * (1 - k)), fill=col)
        text(d, (cx, cy), "カモ", 120, Wh, "mm")
    elif t < c9:                                       # 8 しま模様「損失をさらに／大容量へ」
        u = t - c8; g.paste((200, 170, 190), (0, 0, W, H))
        for i in range(24):
            y = i * 46 + int(u * 60) % 46; d.rectangle((0, y, W, y + 20), fill=(238, 120, 110) if i % 2 else (70, 200, 225))
        w = int(W * ease(u / 0.5)); d.rectangle((0, 40, w, 250), fill=CYAN)
        twolor(d, 80, 50, [(reveal("損失", u / 0.2), K), (reveal("をさらに", (u - 0.2) / 0.3), Wh)], 170)
        if u > 0.9: text(d, (W - 80, 330), reveal("大容量へ", (u - 0.9) / 0.3), 190, K, "ra")
        if u > 1.0:
            for i in range(int(min(7, (u - 1.0) * 6))):  # 損失の棒が大きくなる
                bh = 70 + i * 75; d.rectangle((160 + i * 170, H - 40 - bh, 280 + i * 170, H - 40), fill=(220, 30, 60))
    elif t < c10:                                      # 9 黄色「キオクシアは挑み続ける」
        g.paste(YEL, (0, 0, W, H)); u = t - c9; x = 1900 * (1 - ease(u / 0.35))
        text(d, (70 + x, 70), "キオクシアは", 200, K); text(d, (70 + x, 340), "挑み続ける", 200, K)
        text(d, (70, 960), "※パロディです", 44, K, wt=700)
    elif t < c11:                                      # 10 水色「進化する含み損を」
        g.paste(CYAN, (0, 0, W, H)); u = t - c10; x = -1900 * (1 - ease(u / 0.3))
        text(d, (70 + x, 80), "進化する", 210, K); twolor(d, 70 + x, 360, [("含み損", K), ("を", Wh)], 210)
        pts = [(1100 + i * 40, 520 + i * i * 1.1 * ease(u / 1.0)) for i in range(20)]
        d.line(pts, fill=(220, 30, 60), width=16, joint="curve")
    elif t < end and live(g, "c1", (t - c11) / (end - c11)):
        u = t - c11; d = ImageDraw.Draw(g)
        for i, s in enumerate(["入金の", "チカラで", "支えるため"]):
            p = ease((u - i * 0.45) / 0.3)
            if p > 0: text(d, (40, 0 + i * 330 + 200 * (1 - p)), s, 290, Wh)
    elif t < end:                                      # 11 空と建物「入金のチカラで支えるため」
        u = t - c11; grad = np.linspace(0, 1, H)[:, None, None]
        g.paste(Image.fromarray((np.array((150, 190, 225)) * (1 - grad) + np.array((120, 150, 120)) * grad).astype(np.uint8).repeat(W, 1)), (0, 0)); d = ImageDraw.Draw(g)
        z = 1 + 0.06 * u; bx, by, bw, bh = 700, 420, int(900 * z), int(330 * z)
        d.polygon([(bx, by), (bx + bw, by - 40), (bx + bw, by + bh), (bx, by + bh + 60)], fill=(214, 220, 226))
        for i in range(12): d.line((bx + 40 + i * bw / 12, by + 20, bx + 40 + i * bw / 12, by + bh), fill=(170, 180, 190), width=8)
        for i, s in enumerate(["入金の", "チカラで", "支えるため"]):
            p = ease((u - i * 0.45) / 0.3)
            if p > 0: text(d, (40, 0 + i * 330 + 200 * (1 - p)), s, 290, Wh)
    else:                                              # 終わり 白地（ロゴは入れない）
        g.paste(Wh, (0, 0, W, H)); u = t - end; c = int(255 - 90 * ease(u / 0.5))
        text(d, (W / 2, 470), "国宝", 200, (c, c, c), "mm")
        if u > 0.6:
            text(d, (W / 2, 700), "これはパロディ作品です。実在の企業の公式映像ではありません。", 40, (90, 90, 90), "mm", 500)
            text(d, (W / 2, 770), "数字は2026年の報道・SNSの投稿をもとにしています。投資をすすめるものではありません。", 34, (120, 120, 120), "mm", 500)

def main(out):
    V, shift = voices()
    T = {k: (st, d) for k, (st, d, x) in V.items()}
    total = T["l11"][0] + T["l11"][1] + 0.5 + 2.4
    a = music(total) * 0.55
    cuts = [T["l2"][0] - 0.25, T["l3"][0] - 0.4, T["l6"][0] - 0.3, T["l7"][0] - 0.15, T["l8"][0] - 0.2, T["l9"][0] - 0.3, T["l10"][0] - 0.2, T["l11"][0] - 0.2]
    wz = whoosh()
    for c in cuts:
        s = int(max(0, c - 0.1) * SR); a[s:s + len(wz)] += wz[: len(a) - s]
    for k, (st, d, x) in V.items():
        s = int(st * SR); e = min(len(a), s + len(x))
        a[s:e] *= 0.45; a[s:e] += x[: e - s] * 1.5
    a = np.tanh(a * 1.3) * 0.89
    wav = out + ".wav"; w = wave.open(wav, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes()); w.close()
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                          "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(int(total * FPS)):
        g = Image.new("RGB", (W, H)); scene(i / FPS, T, g); p.stdin.write(g.tobytes())
    p.stdin.close(); p.wait(); os.remove(wav)
    json.dump({k: [round(v[0], 2), round(v[1], 2)] for k, v in T.items()}, open(os.path.join(HERE, "timing.json"), "w"), indent=1)
    print("total", round(total, 2), "shift", round(shift, 2), {k: [round(v[0], 2), round(v[1], 2)] for k, v in T.items()})

if __name__ == "__main__":
    main(sys.argv[1])
