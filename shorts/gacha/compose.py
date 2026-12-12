"""「もしも給料がガチャになったら？」の合成。虹・金の演出（ふち・フラッシュ・カットイン・大きな文字）を重ねる。嘘版（US-001）の合成（丸ゴシック＋黄緑のキーワード、やわらかい冒頭の音）をもとに、文字・音を差しかえる。
usage: python3 compose.py frames_root out.mp4 [bgm.wav]"""
import importlib.util
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import timeline as TL  # noqa: E402  （嘘版より先に読み込む）

_spec = importlib.util.spec_from_file_location("us_compose", os.path.join(HERE, "..", "uso", "compose.py"))
UC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(UC)
BC, PC, FC, CC, Y, SC = UC.BC, UC.PC, UC.FC, UC.CC, UC.Y, UC.SC
FPS, SR = TL.FPS, CC.SR
HY, HS = PC.HY, PC.HS
noise, band, lp = CC.noise, SC.band, CC.lp
rf, GREEN = UC.rf, UC.GREEN
mallet, chime, soft_pop, mumble, drone = UC.mallet, UC.chime, UC.soft_pop, UC.mumble, UC.drone
PC.LABEL = "ルールが変わってから"
PC.WORD, PC.PRE, PC.POST = "給料", "もしも", "がガチャになったら？"
PC.EXPO = {}


def draw(s, i, base):
    g = PC.look(base, s)
    fade = CC.fade
    fx(g, s, (s.get("t0", 0.0) if s.get("kind") == "open" else 0.0) + i / FPS)
    W_, P_, Q_ = PC.WORD, PC.PRE, PC.POST
    if s.get("kind") == "teaser":
        teaser_draw(g, s, i)
        return g
    if s.get("kind") == "open":
        sec = s.get("t0", 0.0) + i / FPS
        if sec < TL.T_RULE:
            open_title(g, sec)
            UC.open_countdown(g, "ガチャまで", TL.T_RULE - sec)
            Y.headline(g, "今月から 給料は[ガチャ]", ["1回まわして", "決まる"], fade(sec, 0.2, 1.6), y=HY, size=HS)
            Y.headline(g, "もうすぐ 運命の[1回]", ["虹が出たら", "給料10倍"], fade(sec, 1.6, TL.T_RULE + 0.01), y=HY, size=HS)
        else:
            Y.title_small(g, W_, P_, Q_)
            Y.elapsed(g, PC.LABEL, "1", CC.fmt_elapsed(sec - TL.T_RULE, 1), s.get("loc"))
        return g
    sec = i / FPS
    Y.title_small(g, W_, P_, Q_)
    e, speed = TL.e_of(s, i)
    Y.elapsed(g, PC.LABEL, CC.fmt_speed(speed), CC.fmt_elapsed(e, speed), s.get("loc"))
    for a, b, head, sub in s.get("captions", []):
        Y.headline(g, head, [x for x in sub if x], fade(sec, a, b), y=HY, size=HS)
    if s.get("note"):
        Y.note(g, s["note"], fade(sec, 0.3, s["frames"] / FPS + 1, k=0.3))
    if s.get("card"):
        Y.card(g, s["card"], fade(sec, 0.0, 1.3, k=0.12))
    return g


# ---------- 虹・金の演出 ----------
_RB = [(255, 40, 60), (255, 140, 0), (255, 225, 20), (40, 210, 80), (20, 140, 255), (100, 60, 255), (220, 60, 240)]


def hue_rgb(h):
    """h（0〜1、配列）→ 虹の色（配列 N×3）。"""
    h = (np.asarray(h) % 1.0) * len(_RB)
    i = np.floor(h).astype(int) % len(_RB)
    j = (i + 1) % len(_RB)
    t = (h - np.floor(h))[..., None]
    a, b = np.array(_RB)[i], np.array(_RB)[j]
    return a * (1 - t) + b * t


_FRAME = {}


def rainbow_frame(g, sec, alpha=1.0, th=30):
    """画面のふちが虹色に光って流れる。"""
    if "mask" not in _FRAME:
        yy, xx = np.mgrid[0:1920, 0:1080]
        d = np.minimum(np.minimum(xx, 1079 - xx), np.minimum(yy, 1919 - yy)).astype(np.float32)
        m = np.clip(1.0 - d / th, 0, 1) ** 1.5
        idx = m > 0.01
        _FRAME["mask"] = (idx, m[idx], ((xx + yy) / 3000.0)[idx])
    idx, m, base = _FRAME["mask"]
    col = hue_rgb(base - sec * 0.6)
    a = (m * (0.75 + 0.25 * np.sin(sec * 9)) * alpha * 255).astype(np.uint8)
    arr = np.zeros((1920, 1080, 4), np.uint8)
    arr[idx, :3] = col.astype(np.uint8)
    arr[idx, 3] = a
    g.alpha_composite(Image.fromarray(arr, "RGBA"))


def flash(g, k, color):
    if k <= 0.01:
        return
    if color == "rainbow":
        yy = np.linspace(0, 1, 1920)
        col = hue_rgb(yy * 1.2)
        arr = np.zeros((1920, 1080, 4), np.uint8)
        arr[..., :3] = col[:, None, :].astype(np.uint8)
        arr[..., 3] = int(200 * k)
        g.alpha_composite(Image.fromarray(arr, "RGBA"))
        return
    c = {"gold": (255, 205, 60), "white": (255, 255, 255), "red": (255, 40, 40)}[color]
    g.alpha_composite(Image.new("RGBA", g.size, c + (int(210 * k),)))


def fill_text(lay, xy, text, fnt, color, sec, stroke=12, anchor="mm"):
    """色つきの太い文字（虹・金はグラデーション）。ふちは濃い色。"""
    from PIL import ImageDraw, ImageFilter
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 8, xy[1] + 12), text, font=fnt, fill=(0, 0, 0, 160), anchor=anchor, stroke_width=stroke,
                            stroke_fill=(0, 0, 0, 160))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    edge = {"rainbow": (40, 20, 70), "gold": (110, 50, 0), "gray": (40, 40, 40), "red": (90, 0, 0)}.get(color, (30, 30, 30))
    ImageDraw.Draw(lay).text(xy, text, font=fnt, fill=edge + (255,), anchor=anchor, stroke_width=stroke, stroke_fill=edge + (255,))
    mask = Image.new("L", lay.size, 0)
    ImageDraw.Draw(mask).text(xy, text, font=fnt, fill=255, anchor=anchor)
    bb = mask.getbbox()
    if not bb:
        return
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    if color == "rainbow":
        xs = np.linspace(0, 1, w)
        col = hue_rgb(xs * 1.0 - sec * 0.8)
        arr = np.repeat(col[None, :, :], h, axis=0).astype(np.uint8)
    elif color == "gold":
        ys = np.linspace(0, 1, h)[:, None]
        top, bot = np.array([255, 245, 170]), np.array([235, 150, 20])
        arr = np.repeat((top * (1 - ys) + bot * ys)[:, None, :], w, axis=1).reshape(h, w, 3).astype(np.uint8)
    elif color == "gray":
        arr = np.full((h, w, 3), 175, np.uint8)
    elif color == "red":
        arr = np.full((h, w, 3), (255, 235, 60), np.uint8)
    else:
        arr = np.full((h, w, 3), 255, np.uint8)
    tile = Image.fromarray(arr, "RGB").convert("RGBA")
    tile.putalpha(mask.crop(bb))
    lay.alpha_composite(tile, (bb[0], bb[1]))


def cutin(g, sec, a, b, text, color):
    """ななめの帯がシュッと入って、太い文字（激アツ!! など）。"""
    from PIL import ImageDraw
    u = (sec - a) / 0.15
    if sec < a or sec > b:
        return
    lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    off = int(1200 * (1 - min(1.0, u)) ** 2)
    out = max(0.0, (sec - (b - 0.15)) / 0.15)
    off -= int(1300 * out ** 2)
    y0 = 870
    poly = [(-50 + off, y0 + 60), (1130 + off, y0 - 60), (1130 + off, y0 + 170), (-50 + off, y0 + 290)]
    d = ImageDraw.Draw(lay)
    if color == "rainbow":
        band = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        xs = np.linspace(0, 1, 1080)
        col = hue_rgb(xs - sec)
        arr = np.zeros((1920, 1080, 4), np.uint8)
        arr[y0 - 70:y0 + 300, :, :3] = col[None, :, :].astype(np.uint8)
        arr[y0 - 70:y0 + 300, :, 3] = 235
        band = Image.fromarray(arr, "RGBA")
        m = Image.new("L", (1080, 1920), 0)
        ImageDraw.Draw(m).polygon(poly, fill=255)
        band.putalpha(Image.fromarray(np.minimum(np.array(band.split()[3]), np.array(m))))
        lay.alpha_composite(band)
    else:
        c = {"red": (210, 20, 40), "gold": (235, 165, 20)}.get(color, (40, 40, 40))
        d.polygon(poly, fill=c + (235,))
    d.line([poly[0], poly[1]], fill=(255, 255, 255, 255), width=10)
    d.line([poly[3], poly[2]], fill=(255, 255, 255, 255), width=10)
    jit = 0          # 文字はゆらさない
    tc = "white" if color == "rainbow" else ("red" if color == "red" else "gold")
    fill_text(lay, (540 + off + jit, y0 + 115), text, rf(150, "ExtraBold"), tc if color != "gold" else "white", sec, stroke=14)
    g.alpha_composite(lay)


def big(g, sec, a, b, text, color):
    """大きな結果の文字（虹 確定!! / 金!! / はずれ）。ポンと出て弾む。"""
    if sec < a or sec > b:
        return
    lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    t = sec - a
    s = 1.0 + 0.6 * math.exp(-t * 9) * math.cos(t * 30) if color != "gray" else 1.0
    size = int(190 * s)
    fnt = rf(max(40, size), "ExtraBold")
    while fnt.getlength(text) > 1000:
        size -= 6
        fnt = rf(size, "ExtraBold")
    y = 760 if color != "gray" else 780 + min(40, int(60 * t))
    fill_text(lay, (540, y), text, fnt, color, sec, stroke=16)
    if t < 0.12:
        lay.putalpha(lay.split()[3].point(lambda v: int(v * t / 0.12)))
    g.alpha_composite(lay)


def fx(g, s, sec):
    for e in s.get("fx", []):
        if e[0] == "frame" and e[1] <= sec <= e[2]:
            rainbow_frame(g, sec, min(1.0, (sec - e[1]) / 0.2, (e[2] - sec) / 0.2 + 0.0001))
        elif e[0] == "flash" and e[1] <= sec <= e[1] + 0.5:
            flash(g, math.exp(-(sec - e[1]) / 0.1), e[2])
        elif e[0] == "cutin":
            cutin(g, sec, *e[1:])
        elif e[0] == "big":
            big(g, sec, *e[1:])


def open_title(g, sec):
    """冒頭のタイトル（2行）。「ガチャ」は虹色で流れる。"""
    lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    size = 116
    tf = rf(size, "ExtraBold")
    while tf.getlength("ガチャになったら？") > 990:
        size -= 2
        tf = rf(size, "ExtraBold")
    bump = -14 * max(0.0, math.sin(2 * math.pi * sec / 0.8)) * (sec > 0.5)
    PC.O.shadow_text(lay, (540, 335), "もしも給料が", tf, anchor="mm", blur=6, alpha=150)
    y2 = 335 + size * 1.15
    x = 540 - tf.getlength("ガチャになったら？") / 2
    fill_text(lay, (x + tf.getlength("ガチャ") / 2, y2 + bump), "ガチャ", tf, "rainbow", sec, stroke=8)
    PC.O.shadow_text(lay, (x + tf.getlength("ガチャ"), y2), "になったら？", tf, anchor="lm", blur=6, alpha=150)
    PC.O.shadow_text(lay, (540, 588), "今日は 給料日", rf(42, "ExtraBold"), anchor="mm", blur=4, alpha=160)
    u = min(1.0, sec / 0.3)
    s = 1.0 + 0.2 * (1 - u) ** 2
    if abs(s - 1.0) > 1e-3:
        bigl = lay.resize((int(1080 * s), int(1920 * s)), Image.BICUBIC)
        lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        lay.alpha_composite(bigl, (0, 0), ((bigl.width - 1080) // 2, int((bigl.height - 1920) * 0.2)))
    if u < 1:
        lay.putalpha(lay.split()[3].point(lambda v: int(v * min(1.0, u * 2.5))))
    g.alpha_composite(lay)


def end_card(im):
    PC.O.shadow_text(im, (540, 860), "次はどんな", Y.f(92, "Black"), anchor="mm", blur=6, alpha=170)
    PC.O.runs_text(im, 540, 1013, [("もしも", Y.KEY), ("が見たい？", Y.WHITE)], Y.f(92, "Black"))
    PC.O.shadow_text(im, (540, 1100), "コメントで聞かせてください", Y.f(40, "Bold"), anchor="mm", blur=4, alpha=150)


# ---------- 音 ----------
def ratchet(dur=0.5, seed=0):
    """取っ手をまわす「ガチャガチャ」。"""
    out = np.zeros(int(dur * SR) + 2000)
    r = np.random.default_rng(seed)
    t = 0.0
    while t < dur:
        i = int(t * SR)
        x = band(noise(0.02, int(r.integers(0, 9999))), 1500, 6000) * np.exp(-np.arange(int(0.02 * SR)) / SR / 0.004) * 0.8
        out[i:i + len(x)] += x
        t += 0.07
    return out[: int(dur * SR)]


def clunk():
    """カプセルが落ちる「コトン」。"""
    x = mallet(330, 0.4) * 0.9
    y = mallet(660, 0.2) * 0.2
    x[: len(y)] += y
    return x


def arpeggio(notes, dt=0.05, amp=0.5):
    out = np.zeros(int((len(notes) * dt + 0.8) * SR))
    for k, fq in enumerate(notes):
        x = mallet(fq, 0.7) * amp
        i = int(k * dt * SR)
        out[i:i + len(x)] += x[: len(out) - i]
    return out


def kiran(dur=1.2):
    """キラーン（高い音がふわっと上がって消える）。"""
    tt = np.arange(int(dur * SR)) / SR
    f = 1800 + 1600 * (1 - np.exp(-tt * 6))
    return 0.18 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 3) * np.minimum(1, tt / 0.01)


def rise(dur=1.0, f0=200, f1=900, amp=0.25):
    """ギュイーン（上がっていく音、やわらかめ）。"""
    tt = np.arange(int(dur * SR)) / SR
    f = f0 + (f1 - f0) * (tt / dur) ** 1.5
    saw = 2 * ((np.cumsum(f) / SR) % 1.0) - 1
    return lp(saw, 2500) * amp * np.minimum(1, tt / 0.05) * np.clip((dur - tt) / 0.1, 0, 1)


RB_NOTES = [523.3, 659.3, 784.0, 1046.5, 1318.5, 1568.0, 2093.0]
GD_NOTES = [523.3, 659.3, 784.0, 1046.5]
HZ_NOTES = [392.0, 349.2, 329.6, 293.7]


def build_audio(total):
    st = {s["name"]: TL.start_of(s["name"]) for s in TL.SHOTS}
    a = np.zeros(int(total * SR) + SR)
    rng = np.random.default_rng(7)

    def put(x, at, gain=1.0):
        i = int(at * SR)
        j = min(len(a), i + len(x))
        if j > i and i >= 0:
            a[i:j] += gain * x[: j - i]

    def f2t(f):
        return (f - 1) / FPS

    def dur(n):
        return TL.shot(n)["frames"] / FPS

    def gacha(t, f_turn, f_drop, f_open, kind, g=1.0):
        put(ratchet(0.5, int(f_turn)), t + f2t(f_turn), 0.6 * g)
        put(clunk(), t + f2t(f_drop), 0.7 * g)
        put(soft_pop(500), t + f2t(f_open), 0.6 * g)
        if kind == "rainbow":
            put(arpeggio(RB_NOTES, 0.045), t + f2t(f_open), 0.8 * g)
            put(chime([1046.5, 1318.5, 1568.0, 2093.0], 2.0), t + f2t(f_open) + 0.3, 0.6 * g)
            put(kiran(), t + f2t(f_open) + 0.1, 0.8 * g)
            put(CC.sparkle(int(f_open) % 50, 1.6), t + f2t(f_open), 0.5 * g)
        elif kind == "gold":
            put(arpeggio(GD_NOTES, 0.06), t + f2t(f_open), 0.7 * g)
            put(PC.bell(1318.5, 1.8) * 0.6, t + f2t(f_open) + 0.2, 0.6 * g)
            put(CC.sparkle(int(f_open) % 50 + 1, 1.2), t + f2t(f_open), 0.4 * g)
        elif kind == "white":
            put(arpeggio(HZ_NOTES, 0.22, 0.4), t + f2t(f_open) + 0.2, 0.7 * g)
        else:
            put(chime([659.3, 784.0], 1.0), t + f2t(f_open), 0.4 * g)

    put(CC.ambience(total), 0, 1.0)
    for s in TL.SHOTS:
        name = s["name"]
        if s.get("segs"):
            e0, sp = TL.e_of(s, 0)
            if sp > 50:
                for k, tt in enumerate(np.arange(0.25, s["frames"] / FPS - 0.1, 0.4)):
                    put(mallet(1568.0, 0.3), st[name] + tt, 0.18)
        if s.get("card"):
            put(CC.whoosh(0.9, hash(name) % 50), st[name] - 0.2, 0.6)
        for a0, b0, head, sub in s.get("captions", []):
            put(soft_pop(700), st[name] + a0, 0.45)
        for e in s.get("fx", []):
            if e[0] == "cutin":
                put(CC.whoosh(0.5, int(e[1] * 10)), st[name] + e[1] - 0.05, 0.6)
                put(soft_pop(900), st[name] + e[1] + 0.1, 0.5)
    # 冒頭：ポロン → 楽しいマリンバ＋歓声 → ガチャガチャ → 虹！
    put(chime([523.3, 659.3, 784.0, 1046.5], 1.6), 0.0, 0.55)
    notes = [523.3, 659.3, 784.0, 659.3, 587.3, 698.5, 880.0, 698.5, 523.3, 659.3]
    for k, fq in enumerate(notes):
        tt = 0.25 + k * 0.25
        if tt < TL.T_RULE - 0.2:
            put(mallet(fq), tt, 0.34 if k % 4 else 0.44)
    put(lp(SC.murmur(TL.T_RULE + 2, 801), 2200), 0.0, 0.7)
    put(rise(1.2, 220, 700, 0.15), 1.7, 0.7)
    gacha(0.0, 49, 85, 91, "rainbow", 1.2)
    put(lp(SC.murmur(2.0, 802), 2600), TL.T_RULE + 0.2, 1.0)
    # 1) ルール
    t = st["g01_rule"]
    put(lp(SC.murmur(dur("g01_rule"), 810), 1800), t, 0.5)
    for k in range(4):
        put(mallet([1046.5, 784.0, 659.3, 523.3][k], 0.5), t + 0.6 + 0.35 * k, 0.4)
    # 2) 予兆 → 金
    t = st["g02_yocho"]
    put(ratchet(0.5, 820), t + f2t(12), 0.6)
    for k in range(3):
        put(PC.heartbeat(), t + 1.4 + 0.55 * k, 0.7)
    put(lp(noise(1.8, 821), 180) * 1.5 * np.minimum(1, np.arange(int(1.8 * SR)) / SR / 0.3), t + 1.4, 0.6)
    put(rise(1.4, 180, 600, 0.2), t + 2.0, 0.7)
    gacha(t, 0, 103, 112, "gold", 1.1)
    put(lp(SC.murmur(2.0, 822), 2600), t + 3.9, 0.9)
    # 3) 先バレ → 虹
    t = st["g03_sakibare"]
    put(ratchet(0.4, 830), t + f2t(6), 0.6)
    put(rise(0.6, 300, 1400, 0.25), t + 0.6, 0.8)
    put(chime([784.0, 1046.5, 1318.5, 1568.0], 1.6), t + 0.85, 0.7)
    put(CC.sparkle(31, 1.4), t + 0.85, 0.5)
    put(lp(BC.roar(4.5, 831), 2800), t + 1.0, 0.8)
    gacha(t, 0, 82, 91, "rainbow", 1.2)
    # 4) はずれ
    t = st["g04_hazure"]
    gacha(t, 8, 55, 76, "white")
    put(soft_pop(400), t + f2t(94), 0.4)
    # 5) ドパドパ：引き直しの連続
    t = st["g05_dopa"]
    put(lp(SC.murmur(dur("g05_dopa"), 850), 2400), t, 0.8)
    for k, kind in enumerate(["gold", "rainbow", "silver", "gold", "white", "rainbow", "gold"]):
        f0 = 8 + k * 24
        gacha(t, f0, f0 + 10, f0 + 14, kind, 0.7)
    # 6) 街中
    t = st["g06_city"]
    put(lp(BC.roar(dur("g06_city"), 860), 2600), t, 0.6)
    for k in range(5):
        for j in range(3):
            f0 = 10 + 40 * j + 9 * k
            if f0 + 14 <= TL.shot("g06_city")["frames"]:
                kind = ["rainbow", "gold"][(k + j) % 2]
                put(soft_pop(500 + 60 * k), t + f2t(f0 + 14), 0.4)
                if (k + j) % 3 == 0:
                    put(arpeggio(RB_NOTES if kind == "rainbow" else GD_NOTES, 0.045, 0.3), t + f2t(f0 + 14), 0.5)
    # 7) 国会：議員のガチャ → FEVER!! → ドパる
    t = st["g07_diet"]
    put(lp(SC.murmur(dur("g07_diet"), 870), 2000), t, 0.6)
    gacha(t, 8, 31, 37, "rainbow", 1.0)
    put(rise(0.5, 400, 1600, 0.2), t + 1.0, 0.7)
    for k in range(10):
        put(mallet([1046.5, 1318.5, 1568.0, 1318.5][k % 4], 0.3), t + 1.4 + 0.2 * k, 0.35)
    put(soft_pop(700), t + f2t(47), 0.5)
    put(lp(mumble(0.9, 871, 160), 2400), t + f2t(47), 0.7)
    put(lp(SC.murmur(4.0, 872), 2600), t + 1.6, 0.8)
    # 8) 社長：止まらない
    t = st["g08_boss"]
    for k, kind in enumerate(["rainbow", "gold", "white", "rainbow", "gold", "silver", "rainbow", "gold", "rainbow"]):
        f0 = 6 + k * 22
        if f0 + 12 <= TL.shot("g08_boss")["frames"]:
            gacha(t, f0, f0 + 8, f0 + 12, kind, 0.7)
    put(soft_pop(600), t + 4.0, 0.5)
    put(lp(mumble(1.2, 880, 120), 2400), t + 4.0, 0.6)
    # 9) 日本ガチャ
    t = st["g09_mega"]
    put(lp(SC.murmur(dur("g09_mega"), 890), 2200), t, 0.8)
    put(ratchet(3.4, 891) * 0.8, t + f2t(20), 0.7)
    for k in range(4):
        put(PC.heartbeat(), t + 2.6 + 0.45 * k, 0.8)
    put(rise(1.8, 150, 800, 0.25), t + 2.8, 0.8)
    put(arpeggio(RB_NOTES + [2637.0, 3136.0], 0.05), t + 4.6, 1.0)
    put(chime([523.3, 784.0, 1046.5, 1568.0], 2.4), t + 4.7, 0.8)
    put(kiran(1.6), t + 4.7, 0.9)
    put(lp(BC.roar(1.5, 892), 2600), t + 4.7, 0.9)
    # 10) 宇宙 → はずれ
    t = st["g10_space"]
    put(drone(dur("g10_space")), t, 0.7)
    put(CC.sparkle(51, 2.0), t + 0.2, 0.5)
    put(arpeggio(HZ_NOTES, 0.25, 0.45), t + 2.5, 0.9)
    # 11) 家
    t = st["g11_home"]
    put(soft_pop(640), t + f2t(12), 0.5)
    put(lp(mumble(0.8, 900, 240), 2400), t + f2t(12), 0.6)
    put(soft_pop(520), t + f2t(62), 0.5)
    put(lp(mumble(1.0, 901, 130), 2400), t + f2t(62), 0.6)
    a = a / max(1e-6, np.abs(a).max()) * 0.8
    return a


def teaser_draw(g, s, i):
    """冒頭のチラ見せ：「社長の頭まで ドパった…!?」→ 最後に ◀◀ で巻き戻し。"""
    from PIL import ImageDraw
    sec = i / FPS
    lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    s1 = 1.0 + 0.25 * math.exp(-sec * 10)
    fill_text(lay, (540, 330), "社長の頭まで", rf(int(120 * s1), "ExtraBold"), "white", sec, stroke=12)
    fill_text(lay, (540, 480), "ドパった…!?", rf(int(150 * s1), "ExtraBold"), "rainbow", sec, stroke=14)
    PC.O.shadow_text(lay, (540, 600), "給料が ガチャになった世界", rf(44, "ExtraBold"), anchor="mm", blur=4, alpha=170)
    g.alpha_composite(lay)
    n = s["frames"]
    if i >= n - 10:                       # 巻き戻し：白い横線がザザッ ＋ ◀◀ 70日前
        k = (i - (n - 10)) / 10
        rnd = np.random.default_rng(i)
        d = ImageDraw.Draw(g)
        for _ in range(int(10 + 30 * k)):
            y = int(rnd.uniform(0, 1920))
            d.rectangle((0, y, 1080, y + int(rnd.uniform(2, 10))), fill=(255, 255, 255, int(120 + 100 * k)))
        g.alpha_composite(Image.new("RGBA", g.size, (255, 255, 255, int(160 * k * k))))
        lay2 = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        fill_text(lay2, (540, 1000), "◀◀ 70日前", rf(110, "ExtraBold"), "white", sec, stroke=12)
        g.alpha_composite(lay2)


_build_main = build_audio


def build_audio(total):
    """チラ見せがあるときは、本編の音のまえに、チラ見せの音をつける。"""
    t = next((s for s in TL.SHOTS if s.get("kind") == "teaser"), None)
    if not t:
        return _build_main(total)
    T0 = t["frames"] / FPS
    TL.SHOTS.remove(t)
    try:
        main = _build_main(total - T0)
    finally:
        TL.SHOTS.insert(0, t)
    pre = np.zeros(int(T0 * SR))

    def put(x, at, gain=1.0):
        i = int(at * SR)
        j = min(len(pre), i + len(x))
        if j > i:
            pre[i:j] += gain * x[: j - i]
    put(arpeggio(RB_NOTES, 0.04), 0.0, 0.8)
    put(kiran(1.2), 0.05, 0.9)
    put(lp(BC.roar(T0, 950), 2600), 0.0, 0.5)
    put(ratchet(0.6, 951), 0.3, 0.5)
    put(rise(0.35, 1600, 200, 0.25), T0 - 0.35, 0.9)
    pre = pre / max(1e-6, np.abs(pre).max()) * 0.7
    return np.concatenate([pre, main])


PC.draw = draw
PC.build_audio = build_audio
PC.end_card = end_card

if __name__ == "__main__":
    PC.main()
