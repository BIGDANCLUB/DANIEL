"""「もしも嘘をつくと体が浮いたら？」の合成。ボーナス版（BN-001）の合成（よねあぷ型の文字＋効果音＋BGM）をもとに、文字・音を差しかえる。
usage: python3 compose.py frames_root out.mp4 [bgm.wav]"""
import importlib.util
import os
import sys

import math

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import timeline as TL  # noqa: E402  （ボーナス版より先に読み込む）

_spec = importlib.util.spec_from_file_location("bn_compose", os.path.join(HERE, "..", "bonus", "compose.py"))
BC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(BC)
PC, FC, CC, Y, SC = BC.PC, BC.FC, BC.CC, BC.Y, BC.SC
FPS, SR = TL.FPS, CC.SR
HY, HS = PC.HY, PC.HS
noise, band, lp, env = CC.noise, SC.band, CC.lp, CC.env
PC.LABEL = "ルールが変わってから"
PC.WORD, PC.PRE, PC.POST = "嘘", "もしも", "をつくと浮いたら？"
PC.EXPO = {}


def draw(s, i, base):
    g = PC.look(base, s)
    fade = CC.fade
    W_, P_, Q_ = PC.WORD, PC.PRE, PC.POST
    if s.get("kind") == "open":
        sec = s.get("t0", 0.0) + i / FPS
        if sec < TL.T_RULE:
            open_title(g, sec)
            open_countdown(g, "ルールが変わるまで", TL.T_RULE - sec)
            Y.headline(g, "人は1日 平均[1.65回] 嘘をつく", ["アメリカの調査より", "（2010年）"], fade(sec, 0.4, 2.6), y=HY, size=HS)
            Y.headline(g, "もうすぐ 嘘1回で[1m]浮く", ["小さな嘘も", "ぜんぶ数える"], fade(sec, 2.6, TL.T_RULE + 0.01), y=HY, size=HS)
            Y.note(g, "※研究をもとにした、もしもの話です", fade(sec, 0.2, TL.T_RULE, k=0.3))
        else:
            Y.title_small(g, W_, P_, Q_)
            Y.elapsed(g, PC.LABEL, "1", CC.fmt_elapsed(sec - TL.T_RULE, 1), s.get("loc"))
        return g
    sec = i / FPS
    Y.title_small(g, W_, P_, Q_)
    e, speed = TL.e_of(s, i)
    Y.elapsed(g, PC.LABEL, CC.fmt_speed(speed), CC.fmt_elapsed(e, speed), s.get("loc"))
    for a, b, head, sub in s.get("captions", []):
        Y.headline(g, head, sub, fade(sec, a, b), y=HY, size=HS)
    if s.get("note"):
        Y.note(g, s["note"], fade(sec, 0.3, s["frames"] / FPS + 1, k=0.3))
    if s.get("card"):
        Y.card(g, s["card"], fade(sec, 0.0, 1.3, k=0.12))
    return g


def end_card(im):
    PC.O.shadow_text(im, (540, 860), "次はどんな", Y.f(92, "Black"), anchor="mm", blur=6, alpha=170)
    PC.O.runs_text(im, 540, 1013, [("もしも", Y.KEY), ("が見たい？", Y.WHITE)], Y.f(92, "Black"))
    PC.O.shadow_text(im, (540, 1100), "コメントで聞かせてください", Y.f(40, "Bold"), anchor="mm", blur=4, alpha=150)


# ---------- 音 ----------
def boing(seed=0, dur=0.45, f0=260, f1=900):
    """浮く「ぴょ〜ん」（上がる音、少しゆれる）。"""
    tt = np.arange(int(dur * SR)) / SR
    u = tt / dur
    f = f0 + (f1 - f0) * (1 - (1 - u) ** 2) + 25 * np.sin(2 * np.pi * 14 * tt)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return x * np.minimum(1, tt / 0.01) * np.exp(-tt / (dur * 0.6)) * 0.35


def drop(seed=0, dur=0.5):
    """下がる「ひゅ〜ん」（下がる音）。"""
    return boing(seed, dur, 950, 280) * 0.9


def bonk():
    """頭を天井に「ゴン」。"""
    tt = np.arange(int(0.6 * SR)) / SR
    x = np.sin(2 * np.pi * 180 * tt) * np.exp(-tt / 0.08) * 0.9 + np.sin(2 * np.pi * 523 * tt) * np.exp(-tt / 0.18) * 0.25
    return x + lp(noise(0.6, 3), 400) * np.exp(-tt / 0.03) * 1.2


def mumble(dur, seed=0, f0=140):
    """言い合う声（ことばにならない、ガヤガヤした話し声）。"""
    r = np.random.default_rng(seed)
    tt = np.arange(int(dur * SR)) / SR
    pitch = f0 * (1 + 0.15 * np.sin(2 * np.pi * 2.3 * tt + r.uniform(0, 6)))
    saw = 2 * ((np.cumsum(pitch) / SR) % 1.0) - 1
    syl = np.zeros_like(tt)
    t = 0.0
    while t < dur:
        d = r.uniform(0.09, 0.2)
        i, j = int(t * SR), min(len(tt), int((t + d) * SR))
        syl[i:j] = np.sin(np.pi * np.arange(j - i) / max(1, j - i)) * r.uniform(0.6, 1.0)
        t += d + r.uniform(0.0, 0.05)
    x = band(saw, 400, 2600) * syl
    return x * np.clip((dur - tt) / 0.1, 0, 1) * 0.6


def jet(dur, seed=0):
    """旅客機の「ゴーッ」（近づいて遠ざかる）。"""
    tt = np.arange(int(dur * SR)) / SR
    x = lp(noise(dur, seed), 900) * 1.5 + band(noise(dur, seed + 1), 1500, 5000) * 0.3
    return x * np.sin(np.pi * tt / dur) ** 2


def drone(dur):
    """宇宙の静けさ（低いうなり）。"""
    tt = np.arange(int(dur * SR)) / SR
    x = np.sin(2 * np.pi * 55 * tt) * 0.25 + np.sin(2 * np.pi * 82.5 * tt) * 0.15 + np.sin(2 * np.pi * 110.3 * tt) * 0.08
    return x * np.minimum(1, tt / 0.6) * np.clip((dur - tt) / 0.4, 0, 1)


def stretch(dur=1.6, seed=0):
    """袋がふくらむ「ギュ〜ッ」。"""
    tt = np.arange(int(dur * SR)) / SR
    f = 300 + 500 * tt / dur
    x = band(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.15 + noise(dur, seed) * 0.1, 300, 3000)
    return x * np.minimum(1, tt / 0.2) * np.clip((dur - tt) / 0.2, 0, 1) * 0.6


def chatter(dur, seed=0):
    """寒くて歯が「カチカチ」。"""
    out = np.zeros(int(dur * SR))
    r = np.random.default_rng(seed)
    t = 0.0
    while t < dur - 0.05:
        i = int(t * SR)
        n = int(0.012 * SR)
        out[i:i + n] += band(noise(0.012, int(t * 1000) + seed), 2500, 8000) * 0.5
        t += r.uniform(0.05, 0.08)
    return out


def _bold(lay, xy, text, fnt, fill, stroke_col=(25, 20, 60)):
    """太いふち取り＋影の、大きな文字。"""
    from PIL import ImageDraw, ImageFilter
    sw = max(6, fnt.size // 11)
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 6, xy[1] + 10), text, font=fnt, fill=(0, 0, 0, 170), anchor="mm", stroke_width=sw,
                            stroke_fill=(0, 0, 0, 170))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(lay).text(xy, text, font=fnt, fill=fill, anchor="mm", stroke_width=sw, stroke_fill=stroke_col + (255,))


ROUND_EB = os.path.join(HERE, "..", "fonts", "MPLUSRounded1c-ExtraBold.ttf")
ROUND_B = os.path.join(HERE, "..", "fonts", "MPLUSRounded1c-Bold.ttf")
GREEN = (150, 218, 110)          # 参考（よねあぷ）の見出しの黄緑


def rf(size, weight="Bold"):
    """丸ゴシック（M PLUS Rounded 1c）。太いものは ExtraBold。"""
    from PIL import ImageFont
    return ImageFont.truetype(ROUND_EB if weight in ("Black", "ExtraBold", "Heavy") else ROUND_B, size)


# この動画は、文字をすべて丸ゴシック＋黄緑のキーワードにそろえる
Y.f = rf
Y.KEY = Y.LINE = GREEN


def open_title(g, sec):
    """冒頭のタイトル（2行、白い丸ゴシック＋やわらかい影、キーワードは黄緑）。はじめにポンと出て、「嘘」が小さく弾む。"""
    lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    tf = rf(116, "ExtraBold")
    bump = -14 * max(0.0, math.sin(2 * math.pi * sec / 0.8)) * (sec > 0.5)
    parts = [("もしも", (255, 255, 255)), ("嘘", GREEN), ("をつくと", (255, 255, 255))]
    x = 540 - sum(tf.getlength(s) for s, _ in parts) / 2
    for s, col in parts:
        PC.O.shadow_text(lay, (x, 335 + (bump if s == "嘘" else 0)), s, tf, fill=col, anchor="lm", blur=6, alpha=150)
        x += tf.getlength(s)
    PC.O.shadow_text(lay, (540, 468), "体が浮いたら？", tf, anchor="mm", blur=6, alpha=150)
    PC.O.shadow_text(lay, (540, 588), "国会の答弁中。今日も、あの言葉が出た", rf(42, "ExtraBold"), anchor="mm", blur=4, alpha=160)
    u = min(1.0, sec / 0.3)
    s = 1.0 + 0.2 * (1 - u) ** 2
    if abs(s - 1.0) > 1e-3:
        big = lay.resize((int(1080 * s), int(1920 * s)), Image.BICUBIC)
        lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        lay.alpha_composite(big, (0, 0), ((big.width - 1080) // 2, int((big.height - 1920) * 0.2)))
    if u < 1:
        lay.putalpha(lay.split()[3].point(lambda v: int(v * min(1.0, u * 2.5))))
    g.alpha_composite(lay)


def open_countdown(g, label, sec_left):
    PC.O.shadow_text(g, (100, 692), label, rf(36, "ExtraBold"), anchor="lm", blur=3, alpha=150)
    num = f"{sec_left:.2f}"
    nf = rf(150, "ExtraBold")
    PC.O.shadow_text(g, (92, 842), num, nf, anchor="ls", blur=6, alpha=160)
    PC.O.shadow_text(g, (106 + nf.getlength(num), 842), "秒", rf(60, "ExtraBold"), anchor="ls", blur=4, alpha=160)


def mallet(fq, dur=0.6):
    """マリンバのような、やわらかい木の音。"""
    tt = np.arange(int(dur * SR)) / SR
    x = np.sin(2 * np.pi * fq * tt) * np.exp(-tt * 7) + 0.12 * np.sin(2 * np.pi * fq * 3 * tt) * np.exp(-tt * 25)
    return 0.5 * x * np.minimum(1.0, tt / 0.004)


def chime(fqs, dur=1.5):
    """やさしい鐘の和音（ポロン）。"""
    tt = np.arange(int(dur * SR)) / SR
    x = np.zeros_like(tt)
    for k, fq in enumerate(fqs):
        d = np.clip(tt - 0.04 * k, 0, None)
        x += (np.sin(2 * np.pi * fq * d) + 0.3 * np.sin(2 * np.pi * fq * 2.76 * d) * np.exp(-d * 6)) * np.exp(-d * 2.5) * (tt >= 0.04 * k)
    return 0.3 * x * np.minimum(1.0, tt / 0.006)


def soft_pop(fq=660):
    """ふきだしの、まるい「ぽこっ」。"""
    tt = np.arange(int(0.18 * SR)) / SR
    f = fq * (1 + 0.6 * np.exp(-tt * 40))
    return 0.45 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 22) * np.minimum(1.0, tt / 0.003)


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

    put(CC.ambience(total), 0, 1.0)
    for s in TL.SHOTS:
        name = s["name"]
        if s.get("segs"):
            e0, sp = TL.e_of(s, 0)
            if sp > 50:
                for k, tt in enumerate(np.arange(0.25, s["frames"] / FPS - 0.1, 0.4)):
                    put(SC.clock(k), st[name] + tt, 0.5)
        if s.get("card"):
            put(CC.whoosh(0.9, hash(name) % 50), st[name] - 0.2, 0.7)
        for a0, b0, head, sub in s.get("captions", []):
            put(CC.pop(), st[name] + a0, 0.6)
    # 冒頭：やわらかい「ポロン」→ ぽこぽこ弾むマリンバ＋遠いヤジのざわめき → 5秒で浮く「ぴょ〜ん」＋キラキラ
    put(chime([523.3, 659.3, 784.0, 1046.5], 1.6), 0.0, 0.55)
    notes = [392.0, 523.3, 659.3, 523.3, 440.0, 587.3, 698.5, 587.3, 392.0, 523.3, 659.3, 784.0, 698.5, 587.3, 523.3, 493.9]
    for k, fq in enumerate(notes):
        tt = 0.3 + k * 0.28
        if tt < TL.T_RULE - 0.15:
            put(mallet(fq), tt, 0.34 if k % 4 else 0.44)
            if k % 2 == 0:
                put(mallet(fq / 2, 0.9) * 0.6, tt, 0.25)
    put(lp(SC.murmur(TL.T_RULE, 101), 1800), 0.0, 0.55)
    for k in range(14):
        put(soft_pop(560 + 60 * (k % 4)), f2t(8 + k * 7), 0.45)
        put(lp(mumble(0.7, 200 + k, 150 + 15 * (k % 3)), 2200), f2t(8 + k * 7), 0.4)
    put(soft_pop(500), 3.7, 0.6)
    put(lp(mumble(1.0, 210, 120), 2200), 3.7, 0.6)
    for k in range(1, 5):
        put(mallet(1568.0, 0.35), TL.T_RULE - k, 0.2)
    put(lp(boing(1), 3000), TL.T_RULE, 1.0)
    put(CC.sparkle(1, 2.0), TL.T_RULE, 0.5)
    put(lp(SC.murmur(2.0, 103), 2000), TL.T_RULE + 0.2, 0.7)
    # 1) 同じ瞬間
    t = st["u01_rule"]
    put(SC.murmur(4.0, 104), t, 0.7)
    put(CC.pop(), t + 1.2, 0.8)
    put(mumble(0.8, 211, 160), t + 1.2, 0.8)
    put(boing(2), t + 2.4, 1.2)
    put(PC.poof(3), t + 2.4, 0.6)
    # 2) 家：この服どう？ → 似合うよ → ぴょ〜ん → ゴン
    t = st["u02_home"]
    put(CC.pop(), t + 0.4, 0.8)
    put(mumble(0.6, 212, 230), t + 0.4, 0.6)
    put(CC.pop(), t + 1.5, 0.8)
    put(mumble(0.5, 213, 130), t + 1.5, 0.6)
    put(boing(3), t + 2.2, 1.2)
    put(bonk(), t + 2.2 + 7 / FPS, 1.2)
    put(CC.sparkle(5, 1.0), t + 2.2 + 7 / FPS, 0.6)
    put(CC.pop(), t + 2.2 + 23 / FPS, 0.6)
    # 3) 会社：言うたびに、ぴょ〜ん
    t = st["u03_office"]
    put(SC.murmur(5.0, 105) * 0.7, t, 0.7)
    for k in range(4):
        put(CC.pop(), t + f2t(10 + k * 26), 0.8)
        put(mumble(0.6, 220 + k, 140 + 20 * k), t + f2t(10 + k * 26), 0.6)
        put(boing(10 + k, 0.4, 280 + 30 * k, 950), t + f2t(22 + k * 26), 1.0)
    for k in range(30):
        put(BC.rustle(300 + k), t + rng.uniform(0.2, 4.8), rng.uniform(0.2, 0.4))
    # 4) 街：空にぷかぷか
    t = st["u04_city"]
    d = TL.shot("u04_city")["frames"] / FPS
    put(SC.murmur(d, 106), t, 0.6)
    put(FC.wind(d, 107), t, 0.4)
    for k in range(4):
        put(CC.pop(), t + f2t(14 + 22 * k), 0.8)
        put(mumble(0.6, 230 + k, 150 + 25 * k), t + f2t(14 + 22 * k), 0.5)
    for k in range(6):
        put(boing(20 + k, 0.35, 350, 800) * 0.5, t + rng.uniform(0.3, d - 0.5), 0.5)
    # 5) 国会：答弁のたびに上昇
    t = st["u05_diet"]
    d = TL.shot("u05_diet")["frames"] / FPS
    put(SC.murmur(d, 108) * 0.7, t, 0.6)
    for k in range(4):
        put(CC.pop(), t + f2t(6 + k * 24), 0.8)
        put(mumble(0.8, 240 + k, 120 + 10 * k), t + f2t(6 + k * 24), 0.7)
        put(boing(30 + k, 0.6, 240, 1100), t + f2t(16 + k * 24), 1.1)
    put(CC.whoosh(1.2, 52), t + 3.0, 0.8)
    # 6) 上空1万m：風・飛行機・歯がカチカチ・袋がふくらむ
    t = st["u06_plane"]
    d = TL.shot("u06_plane")["frames"] / FPS
    put(FC.wind(d, 109), t, 1.1)
    put(jet(4.5, 110), t + 0.4, 1.2)
    put(chatter(d, 111), t, 0.5)
    put(stretch(1.8, 112), t + 3.8 + 6 / FPS, 1.0)
    put(CC.pop(), t + 3.8 + 62 / FPS, 0.5)
    # 7) 上空100km：しーん（低いうなり）
    t = st["u07_edge"]
    d = TL.shot("u07_edge")["frames"] / FPS
    put(drone(d), t, 1.0)
    put(CC.sparkle(6, 2.0), t + 0.4, 0.5)
    # 8) 舌戦：言い合い・嘘のたびにぴょ〜ん
    t = st["u08_debate"]
    d = TL.shot("u08_debate")["frames"] / FPS
    put(drone(d) * 0.6, t, 0.8)
    lies = [False, True, False, True, True, False, True, True]
    for j, lie in enumerate(lies):
        tt = 0.5 + j * 1.15
        put(CC.pop(), t + tt, 0.8)
        put(mumble(1.0, 250 + j, 150 if j % 2 else 120), t + tt, 1.0)
        if lie:
            put(boing(40 + j), t + tt + 12 / FPS, 1.2)
    # 9) 地上：「降りてこい！」
    t = st["u09_ground"]
    d = TL.shot("u09_ground")["frames"] / FPS
    put(BC.roar(d, 113), t, 1.1)
    put(BC.chant(d, 114, beat=0.6), t, 0.9)
    put(BC.siren(d, 2) * 0.5, t, 0.5)
    # 10) 白状すると、ひゅ〜ん（下がる）
    t = st["u10_truth"]
    d = TL.shot("u10_truth")["frames"] / FPS
    put(drone(d) * 0.6, t, 0.7)
    put(CC.pop(), t + 0.8, 0.7)
    put(CC.pop(), t + 1.9, 0.8)
    put(mumble(0.6, 260, 110), t + 1.9, 0.6)
    put(drop(1), t + 2.6, 1.2)
    put(CC.sparkle(7, 1.4), t + 2.6, 0.7)
    put(CC.pop(), t + 3.6, 0.8)
    put(mumble(0.7, 261, 140), t + 3.6, 0.6)
    put(drop(2), t + 3.6 + 16 / FPS, 1.1)
    # 11) 白状しながら降りてくる（風）
    t = st["u11_down"]
    d = TL.shot("u11_down")["frames"] / FPS
    put(FC.wind(d, 115), t, 1.0)
    for k in range(5):
        put(CC.pop(), t + f2t(8 + k * 24), 0.8)
        put(mumble(0.7, 270 + k, 120 + 10 * k), t + f2t(8 + k * 24), 0.6)
        put(drop(10 + k, 0.4), t + f2t(18 + k * 24), 1.0)
    # 12) 着地：ドン、ドン、カシャカシャ
    t = st["u12_land"]
    d = TL.shot("u12_land")["frames"] / FPS
    put(SC.murmur(d, 116), t, 0.8)
    for k in range(12):
        put(BC.thump() * 0.7, t + f2t(20 + k * 7), 0.8)
    for k in range(30):
        put(BC.shutter(500 + k), t + rng.uniform(1.5, d - 0.2), rng.uniform(0.5, 0.8))
    # 13) 家：…正直、前のほうがいい
    t = st["u13_home"]
    put(CC.pop(), t + 0.4, 0.8)
    put(mumble(0.6, 280, 230), t + 0.4, 0.6)
    put(CC.pop(), t + 1.6, 0.8)
    put(mumble(0.9, 281, 130), t + 1.6, 0.6)
    put(CC.pop(), t + 3.0 + 4 / FPS, 0.7)
    put(PC.heartbeat(), t + 3.2, 0.8)
    put(PC.heartbeat(), t + 4.2, 0.6)
    a = a / max(1e-6, np.abs(a).max()) * 0.8
    return a


PC.draw = draw
PC.build_audio = build_audio
PC.end_card = end_card

if __name__ == "__main__":
    PC.main()
