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
    (11.7, 4.1, "今、国宝株は、膨大な数の退場者を記憶しはじめている。", "l5"),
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
# Astra が参考元を測った値：各句の始まり（秒）と、こちらの台本での目標の長さ（1秒に約10モーラ＋句の中の間）
REF = {"l1": 0.30, "l2": 2.40, "l3": 4.20, "l4": 8.70, "l5": 12.25, "l6": 16.90, "l7": 18.25, "l8": 20.20, "l9": 23.10, "l10": 25.05, "l11": 26.40, "end": 27.9}
TARGET = {"l1": 1.0, "l2": 1.8, "l3": 5.4, "l4": 3.7, "l5": 3.6, "l6": 0.5, "l7": 1.3, "l8": 1.8, "l9": 1.25, "l10": 1.1, "l11": 1.5}
GAP = {"l1": 0.40, "l2": 0.60, "l3": 0.45, "l4": 0.50, "l5": 1.55, "l6": 0.85, "l7": 0.85, "l8": 1.20, "l9": 0.70, "l10": 0.40}   # 句のあとの間（参考元）
def voices():
    """Gemini の声（voice_g/）。長さを目標に寄せ（0.9〜1.3倍）、参考元の始まりに置く。台本が長い分は後ろへずらし、句のあとの間は参考元と同じにする。"""
    ks = [k for _, _, _, k in LINES]; out, shift, prev_end = {}, 0.0, 0.0
    for n, k in enumerate(ks):
        f = os.path.join(HERE, "voice_g", k + ".wav")
        d0 = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
        tempo = min(1.3, max(0.9, d0 / TARGET[k]))
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-af", f"atempo={tempo:.3f}", "-ar", str(SR), "-ac", "1", "-f", "s16le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
        x = x / max(1e-6, np.sqrt((x ** 2).mean())) * 0.11            # 行ごとの大きさをそろえる
        d = len(x) / SR
        st = REF[k] + shift
        if n: st = prev_end + max(0.22, GAP[ks[n - 1]] * 0.55)        # 句のあとの間：参考元の比率のまま、全体を詰める（スピード感）
        shift = st - REF[k]; prev_end = st + d
        out[k] = (st, d, x)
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
def _img(name):
    if name not in _L:
        f = os.path.join(HERE, "live", name + ".png")
        _L[name] = Image.open(f).convert("RGB") if os.path.exists(f) else None
    return _L[name]
def full(g, name, z, fallback, alpha=1.0):
    """画を画面いっぱいに（z倍に寄る）。無ければ色でぬる。"""
    im = _img(name)
    if im is None:
        if alpha >= 1: g.paste(fallback, (0, 0, W, H))
        return
    cw = im.width / z; ch = cw * H / W
    if ch > im.height: ch = im.height; cw = ch * W / H
    x0 = (im.width - cw) / 2; y0 = (im.height - ch) / 2
    fr = im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
    if alpha >= 1: g.paste(fr, (0, 0))
    else: g.paste(Image.blend(g, fr, alpha), (0, 0))
def strip(g, name, dx):
    """断面の画を、横に流す。"""
    im = _img(name)
    if im is None: g.paste((190, 180, 200), (0, 0, W, H)); return
    key = name + "_s"
    if key not in _L: _L[key] = im.resize((int(im.width * H * 1.0 / im.height * 1.25), int(H * 1.25)), Image.LANCZOS)
    b = _L[key]; x0 = int(dx) % max(1, b.width - W); g.paste(b.crop((x0, int(H * 0.1), x0 + W, int(H * 0.1) + H)), (0, 0))
def wafer(g, cx, cy, rx, squash, rot):
    """上から見たウエハの画を、つぶして回して置く（かたむいて回るように見せる）。"""
    im = _img("d5")
    if im is None:
        d = ImageDraw.Draw(g); ry = rx * squash; d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(214, 170, 70)); return
    if "wf" not in _L:
        a = np.asarray(im).astype(int); m = (a.min(2) < 236); ys, xs = np.where(m)
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); side = max(x1 - x0, y1 - y0)
        c = im.crop((x0, y0, x0 + side, y0 + side)).resize((900, 900), Image.LANCZOS).convert("RGBA")
        mk = Image.new("L", (900 * 2, 900 * 2), 0); ImageDraw.Draw(mk).ellipse((8, 8, 1792, 1792), fill=255)
        c.putalpha(mk.resize((900, 900), Image.LANCZOS)); _L["wf"] = c
    w = _L["wf"].rotate(rot * 3, resample=Image.BICUBIC)           # 面の中で回る
    w = w.resize((max(2, int(rx * 2)), max(2, int(rx * 2 * squash))), Image.BILINEAR).rotate(rot, resample=Image.BICUBIC, expand=True)
    g.paste(w, (int(cx - w.width / 2), int(cy - w.height / 2)), w)
def slide(g, name, bg, z, center):
    """製品の画：画のすみの色で画面をぬり、その上に画を置く。"""
    im = _img(name)
    if im is None: g.paste(bg, (0, 0, W, H)); return
    col = im.getpixel((6, 6)); g.paste(col, (0, 0, W, H))
    w, h = int(W * z), int(H * z); fr = im.resize((w, h), Image.BILINEAR)
    g.paste(fr, (int(center[0] - w / 2), int(center[1] - h / 2)))
PRE = {"l2": 0.08, "l3": 0.1, "l4": 0.08, "l5": 0.08, "l6": 0.7, "l7": 0.06, "l8": 0.06, "l9": 0.08, "l10": 0.06, "l11": 0.06}   # 字幕は声とほぼ同時に出す
def cutpoints(T):
    """各場面の始まり。前の行を読み終える前には、次の場面へ行かない。"""
    ks = list(PRE); out = []
    for k in ks:
        prev = "l%d" % (int(k[1:]) - 1)
        out.append(max(T[k][0] - PRE[k], T[prev][0] + T[prev][1] + 0.06))
    return out
def scene(t, T, g):
    """t: 秒。T: 各行の (開始, 長さ)。g: RGB 画像に描く。"""
    global CH
    d = ImageDraw.Draw(g)
    def at(k): return T[k][0]
    c2, c3, c4, c5, c6, c7, c8, c9, c10, c11 = cutpoints(T)
    end = T["l11"][0] + T["l11"][1] + 0.5
    if t < c2:                            # 1 水色「AIは進化した。」
        g.paste(CYAN, (0, 0, W, H)); x = -900 * (1 - ease((t - 0.12) / 0.22))
        text(d, (60 + x, 540), "AIは進化した。", 262, K, "lm")
    elif t < c3:                                       # 2 水色「ボーナスは、追いついているか？」
        g.paste(CYAN, (0, 0, W, H)); u = t - c2; y = 1100 * (1 - ease(u / 0.2))
        x = twolor(d, 80, 90 + y, [("社員のボーナス", K), ("は、", Wh)], 200)
        text(d, (80, 400 + y), "追いついて", 230, Wh); text(d, (80, 710 + y), "いるか？", 230, Wh)
    elif t < c4:                                       # 3 マゼンタ「2026 / 世界初 / 表 / 会長」
        g.paste(MAG, (0, 0, W, H)); u = t - c3
        if u < 0.9:
            q = ease(u / 0.55); sz = int(1500 - 940 * q)      # 参考元と同じ：左にはみ出した大きな数字が、流れこみながら小さくなる
            text(d, (W * (0.30 + 0.20 * q), H / 2), "2026", sz, Wh, "mm")
        else:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.text((980, 520), "2026", font=font(600), fill=(255, 255, 255, 70), anchor="mm"); g.paste(lay, (0, 0), lay)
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
            parts = ([("今、", None), ("国宝株", "box"), ("は膨大な数の", None), ("退場者", "box"), ("を記憶しはじめている。", None)] if second else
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
            parts = [("今、", None), ("国宝株", "box"), ("は膨大な数の", None), ("退場者", "box"), ("を記憶しはじめている。", None)]; col = MAG
        whole = "".join(p for p, _ in parts); nshow = math.ceil(len(whole) * min(1, u / 1.5)); f = font(58, 700)
        x = W / 2 - d.textlength(whole, font=f) / 2; y = 520; n = 0
        for s, box in parts:
            s2 = s[: max(0, nshow - n)]; n += len(s)
            if not s2: break
            w = d.textlength(s2, font=f)
            if box: d.rectangle((x - 6, y - 8, x + w + 6, y + 78), fill=col)
            d.text((x, y), s2, font=f, fill=K if box else Wh); x += w
    elif t < c9 and _img("e1") is not None:            # 6〜8 「CR国宝」のパチンコ台を売る男（実写風の画）
        k = "e1" if t < c7 else ("e2" if t < c8 else "e3")
        if _img(k) is None: k = "e1"
        st = c6 if t < c7 else (c7 if t < c8 else c8); en = c7 if t < c7 else (c8 if t < c8 else c9)
        live(g, k, (t - st) / (en - st)); d = ImageDraw.Draw(g)
        def stext(xy, s_, size, fill, anchor="la"):
            for o in (8, 5): d.text((xy[0] + o, xy[1] + o), s_, font=font(size), fill=(0, 0, 0), anchor=anchor)
            d.text(xy, s_, font=font(size), fill=fill, anchor=anchor)
        d.text((W - 40, 34), "※写っている人物はフィクションのYouTuberです", font=font(34, 700), fill=(0, 0, 0), anchor="ra", stroke_width=4, stroke_fill=(0, 0, 0))
        d.text((W - 40, 34), "※写っている人物はフィクションのYouTuberです", font=font(34, 700), fill=Wh, anchor="ra")
        if t < c7:
            v = t - T["l6"][0] + 0.1
            if v > 0: stext((W - 120, 430), reveal("積み上げ", v / 0.3), 200, Wh, "ra")
        elif t < c8:
            u = t - c7
            stext((70, 660), reveal("カモレベルの", u / 0.4), 150, YEL); stext((70, 850), reveal("投資力で", (u - 0.45) / 0.25), 150, Wh)   # 顔にかからないよう下に
        else:
            u = t - c8
            stext((70, 640), reveal("損失をさらに", u / 0.45), 160, Wh)         # 顔にかからないよう下に
            if u > 0.8: stext((70, 840), reveal("大容量へ", (u - 0.8) / 0.3), 180, YEL)
    elif t < c7:                                       # 6 CGの円柱 → 紺「積み上げ」 → 金色
        u = t - c6; L = c7 - c6; a_ = min(1.5, L * 0.55)
        if u < a_:
            q = u / a_
            full(g, "d1", 1.0 + 1.6 * q * q, NAVY)
            if q > 0.55: full(g, "d2", 1.0 + 0.25 * (q - 0.55), NAVY, alpha=min(1, (q - 0.55) / 0.25))
        else:
            v = u - a_; gold = v > (L - a_) * 0.55
            full(g, "d4" if gold else "d3", 1.0 + 0.05 * v, (222, 150, 40) if gold else NAVY); d = ImageDraw.Draw(g)
            s_ = reveal("積み上げ", v / 0.3); x = 1060
            for i, ch in enumerate(s_):
                mg = (i == len(s_) - 1 and len(s_) < 4) or (gold and i == 0 and v < (L - a_) * 0.55 + 0.25)
                d.text((x, 440), ch, font=font(190), fill=MAG if mg else Wh); x += d.textlength(ch, font=font(190))
    elif t < c8:                                       # 7 水色「カモレベルの／投資力で」＋回るウエハ
        g.paste(CYAN, (0, 0, W, H)); u = t - c7; q = ease(u / (c8 - c7))
        wafer(g, 1130 + 180 * q, 800 - 110 * q, 820 - 330 * q, 0.16 + 0.62 * q, -6 + 40 * q)
        d = ImageDraw.Draw(g)
        a_ = reveal("カモレベル", u / 0.35); x = 130
        for i, ch in enumerate(a_):
            d.text((x, 90), ch, font=font(190), fill=MAG if (i == len(a_) - 1 and len(a_) < 5) else K); x += d.textlength(ch, font=font(190))
        if u > 0.35: d.text((x, 90), "の", font=font(190), fill=Wh)
        text(d, (130, 320), reveal("投資力で", (u - 0.45) / 0.25), 190, Wh)
    elif t < c9:                                       # 8 水色＋浮くウエハ → 断面「損失をさらに／大容量へ」
        u = t - c8; L = c9 - c8; cut = min(0.9, L * 0.4)
        if u < cut:
            g.paste(CYAN, (0, 0, W, H)); q = u / cut
            wafer(g, 920 + 200 * q, 420 + 60 * q, 340 + 60 * q, 0.55 - 0.42 * q, 12 - 12 * q)
            wafer(g, 1250 - 330 * q, 1080 - 280 * q, 520 - 130 * q, 0.5 - 0.42 * q, -14 + 14 * q)
        else:
            strip(g, "d6", (u - cut) * 90)
        d = ImageDraw.Draw(g)
        a_ = reveal("損失をさらに", u / 0.45); x = 130
        for i, ch in enumerate(a_):
            d.text((x, 80), ch, font=font(190), fill=MAG if (i == len(a_) - 1 and len(a_) < 6) else (K if i < 2 else Wh)); x += d.textlength(ch, font=font(190))
        if u >= cut: text(d, (W - 110, 300), reveal("大容量へ", (u - cut) / 0.3), 190, K, "ra")
    elif t < c10:                                      # 9 黄色の製品スライド（声：キオクシアは挑み続ける）
        u = t - c9; L = c10 - c9
        slide(g, "d7", YEL, 0.72 - 0.12 * ease(u / L), (W / 2 + 330, 690)); d = ImageDraw.Draw(g)
        x = -1500 * (1 - ease(u / 0.3)); text(d, (130 + x, 40), "含み損メモリ", 190, K); text(d, (136 + x, 280), "一度買ったら、忘れられない。", 64, K, wt=700)
        text(d, (130, 990), "※はよ売れ", 40, K, "lm", 700)
        if u > L - 0.25:                               # 斜めのマゼンタと白でめくる
            q = (u - (L - 0.25)) / 0.25; x0 = int(W * 1.4 * (1 - q)) - 400
            d.polygon([(x0, 0), (W + 600, 0), (W + 600, H), (x0 - 400, H)], fill=MAG)
            d.polygon([(x0 + 500, 0), (x0 + 900, 0), (x0 + 500, H), (x0 + 100, H)], fill=Wh)
    elif t < c11:                                      # 10 水色の製品スライド（声：進化する含み損を）
        u = t - c10
        slide(g, "d8", CYAN, 1.0, (W / 2, H / 2)); d = ImageDraw.Draw(g)
        x = -1700 * (1 - ease(u / 0.3))
        text(d, (130 + x, 50), "塩漬け", 215, K); text(d, (130 + x, 330), "ドライブ", 215, K); text(d, (136 + x, 610), "売れないまま、長期保存。", 64, K, wt=700)
        if u < 0.25:
            q = u / 0.25; x0 = int(-W * 1.2 * q)
            d.polygon([(x0, 0), (x0 + W + 600, 0), (x0 + W + 200, H), (x0 - 400, H)], fill=MAG)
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
        text(d, (W / 2, 500), "KOKUHO", 150, (c, c, c), "mm")
        if u > 0.6:
            text(d, (W / 2, 900), "これはパロディ作品です。実在の企業の公式映像ではありません。", 40, (90, 90, 90), "mm", 500)
            text(d, (W / 2, 950), "数字は2026年の報道・SNSの投稿をもとにしています。投資をすすめるものではありません。", 34, (120, 120, 120), "mm", 500)

def main(out):
    V, shift = voices()
    T = {k: (st, d) for k, (st, d, x) in V.items()}
    total = T["l11"][0] + T["l11"][1] + 0.5 + 2.4
    a = music(total) * 0.55
    cuts = [c for n, c in enumerate(cutpoints(T)) if n not in (2, 3)]
    wz = whoosh()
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
