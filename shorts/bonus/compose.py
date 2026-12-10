"""「もしも冬のボーナスがなかったら？」の合成。フェロモン版（PH-001）の合成（よねあぷ型の文字＋効果音＋BGM）をもとに、文字・音を差しかえる。
usage: python3 compose.py frames_root out.mp4 [bgm.wav]"""
import importlib.util
import os
import sys

import math

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import timeline as TL  # noqa: E402  （フェロモン版より先に読み込む）

_spec = importlib.util.spec_from_file_location("ph_compose", os.path.join(HERE, "..", "pheromone", "compose.py"))
PC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(PC)
FC, CC, Y, SC = PC.FC, PC.CC, PC.Y, PC.SC
FPS, SR = TL.FPS, CC.SR
HY, HS = PC.HY, PC.HS
noise, band, lp, env, tone = CC.noise, SC.band, CC.lp, CC.env, CC.tone
PC.LABEL = "ボーナスが消えてから"
PC.WORD, PC.PRE, PC.POST = "ボーナス", "もしも冬の", "がなかったら？"
PC.EXPO = {}


def draw(s, i, base):
    g = PC.look(base, s)
    fade = CC.fade
    W_, P_, Q_ = PC.WORD, PC.PRE, PC.POST
    if s.get("kind") == "open":
        sec = s.get("t0", 0.0) + i / FPS
        if sec < TL.T_VANISH:
            open_title(g, sec)
            open_countdown(g, "明細を開くまで", TL.T_VANISH - sec)
            Y.headline(g, "冬のボーナスは平均[約41万円]", ["2024年・厚生労働省", "（従業員5人以上の会社）"], fade(sec, 0.4, 2.75), y=HY, size=HS)
            Y.headline(g, "ローンの[ボーナス払い]も", ["みんな、この日を", "待っていた"], fade(sec, 2.75, TL.T_VANISH + 0.01), y=HY, size=HS)
            Y.note(g, "※統計をもとにした、もしもの話です", fade(sec, 0.2, TL.T_VANISH, k=0.3))
        else:
            Y.title_small(g, W_, P_, Q_)
            Y.elapsed(g, PC.LABEL, "1", CC.fmt_elapsed(sec - TL.T_VANISH, 1), s.get("loc"))
        return g
    sec = i / FPS
    Y.title_small(g, W_, P_, Q_)
    e, speed = TL.e_of(s, i)
    Y.elapsed(g, PC.LABEL, CC.fmt_speed(speed), CC.fmt_elapsed(e, speed), s.get("loc"))
    for a, b, head, sub in s.get("captions", []):
        Y.headline(g, head, sub, fade(sec, a, b), y=HY, size=HS)
    if s.get("card"):
        Y.card(g, s["card"], fade(sec, 0.0, 1.3, k=0.12))
    return g


def _bold(lay, xy, text, fnt, fill, stroke_col=(25, 20, 60)):
    """太いふち取り＋影の、大きな文字。"""
    from PIL import ImageDraw, ImageFilter
    sw = max(6, fnt.size // 11)
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 6, xy[1] + 10), text, font=fnt, fill=(0, 0, 0, 170), anchor="mm", stroke_width=sw,
                            stroke_fill=(0, 0, 0, 170))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(lay).text(xy, text, font=fnt, fill=fill, anchor="mm", stroke_width=sw, stroke_fill=stroke_col + (255,))


def open_title(g, sec):
    """冒頭の特大タイトル（3行）。はじめにポンと飛び出し、「ボーナス」が弾む。"""
    lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    _bold(lay, (540, 300), "もしも冬の", Y.f(132, "Black"), (255, 255, 255))
    k = 1.0 + 0.06 * max(0.0, math.sin(2 * math.pi * sec / 0.9)) * (sec > 0.5)
    wf = Y.f(int(184 * k), "Black")
    _bold(lay, (540, 505), "ボーナスが", wf, (255, 196, 40), stroke_col=(150, 20, 40))
    _bold(lay, (540, 705), "なかったら？", Y.f(132, "Black"), (255, 255, 255))
    PC.O.shadow_text(lay, (540, 812), "12月10日、支給日の朝。明細を開いたら――", Y.f(40, "Bold"), anchor="mm", blur=4, alpha=170)
    u = min(1.0, sec / 0.35)
    s = 1.0 + 0.35 * (1 - u) ** 2 - 0.05 * math.sin(math.pi * u) * (u < 1)
    if abs(s - 1.0) > 1e-3:
        big = lay.resize((int(1080 * s), int(1920 * s)), Image.BICUBIC)
        lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        lay.alpha_composite(big, (0, 0), ((big.width - 1080) // 2, int((big.height - 1920) * 0.27)))
    if u < 1:
        lay.putalpha(lay.split()[3].point(lambda v: int(v * min(1.0, u * 2.5))))
    g.alpha_composite(lay)


def open_countdown(g, label, sec_left):
    PC.O.shadow_text(g, (108, 935), label, Y.f(34, "Bold"), anchor="lm", blur=3, alpha=150)
    num = f"{sec_left:.2f}"
    nf = Y.f(120, "Bold")
    PC.O.shadow_text(g, (104, 1075), num, nf, anchor="ls", blur=5, alpha=160)
    PC.O.shadow_text(g, (110 + nf.getlength(num), 1075), "秒", Y.f(56, "Bold"), anchor="ls", blur=4, alpha=160)


def end_card(im):
    PC.O.shadow_text(im, (540, 860), "次は何が", Y.f(92, "Black"), anchor="mm", blur=6, alpha=170)
    PC.O.runs_text(im, 540, 1013, [("なかったら", Y.KEY), ("見たい？", Y.WHITE)], Y.f(92, "Black"))
    PC.O.shadow_text(im, (540, 1100), "コメントで聞かせてください", Y.f(40, "Bold"), anchor="mm", blur=4, alpha=150)


# ---------- 音 ----------
def rustle(seed=0, dur=0.25):
    """紙の「カサッ」。"""
    n = int(dur * SR)
    return band(noise(dur, seed), 1500, 8000) * env(n, 0.004, dur * 0.3) * 0.5


def roar(dur, seed=0):
    """大勢の怒鳴り声（低めのざわめき＋うなり）。"""
    tt = np.arange(int(dur * SR)) / SR
    x = band(noise(dur, seed), 180, 1400) * (0.75 + 0.25 * np.sin(2 * np.pi * 1.7 * tt))
    r = np.random.default_rng(seed)
    for k in range(10):
        f0 = r.uniform(110, 220)
        ph = 2 * np.pi * np.cumsum(f0 * (1 + 0.06 * np.sin(2 * np.pi * r.uniform(3, 6) * tt))) / SR
        x += np.sign(np.sin(ph)) * 0.025 * (0.6 + 0.4 * np.sin(2 * np.pi * r.uniform(0.5, 1.5) * tt + r.uniform(0, 6)))
    return x * np.minimum(1, tt / 0.15) * np.clip((dur - tt) / 0.3, 0, 1) * 0.9


def chant(dur, seed=0, beat=0.62):
    """シュプレヒコール（「返せ！返せ！」のような区切った叫び）。"""
    out = np.zeros(int(dur * SR))
    k = 0
    for t0 in np.arange(0.0, dur - 0.4, beat):
        x = roar(0.36, seed + k) * 1.6
        i = int(t0 * SR)
        j = min(len(out), i + len(x))
        out[i:j] += x[: j - i]
        k += 1
    return out


def crash(seed=0):
    """机がひっくり返る「ガシャーン」。"""
    n = int(0.9 * SR)
    tt = np.arange(n) / SR
    x = lp(noise(0.9, seed), 200) * 2.5 * np.exp(-tt / 0.12)
    x += band(noise(0.9, seed + 1), 1200, 7000) * np.exp(-tt / 0.25) * 0.6
    r = np.random.default_rng(seed)
    x += sum(np.sin(2 * np.pi * r.uniform(1500, 4000) * tt) * np.exp(-tt / 0.1) * 0.08 for _ in range(4))
    return x


def glass_crack(seed=0):
    n = int(0.8 * SR)
    tt = np.arange(n) / SR
    x = band(noise(0.8, seed), 2500, 10000) * np.exp(-tt / 0.08) * 1.2
    r = np.random.default_rng(seed)
    for t0 in r.uniform(0.02, 0.5, 14):
        i = int(t0 * SR)
        m = int(0.05 * SR)
        x[i:i + m] += np.sin(2 * np.pi * r.uniform(3000, 6000) * np.arange(m) / SR) * np.exp(-np.arange(m) / SR / 0.012) * 0.25
    return x


def rattle(dur, seed=0):
    """窓ガラスのビリビリ。"""
    tt = np.arange(int(dur * SR)) / SR
    return band(noise(dur, seed), 300, 3000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 28 * tt))) * np.minimum(1, tt / dur) * 0.35


def phone_ring(dur=2.0, f=(420, 470)):
    """会社の電話の「プルルル」。"""
    tt = np.arange(int(dur * SR)) / SR
    x = (np.sin(2 * np.pi * f[0] * tt) + np.sin(2 * np.pi * f[1] * tt)) * 0.5
    gate = (np.sin(2 * np.pi * 16 * tt) > 0) * ((tt % 1.0) < 0.6)
    return x * gate * 0.12


def kettle(dur, seed=0):
    """湯気の「シューッ」（だんだん強く）。"""
    tt = np.arange(int(dur * SR)) / SR
    return band(noise(dur, seed), 2500, 9000) * np.minimum(1, tt / dur) ** 1.5 * 0.35


def thump():
    """着地の「ドン」（床がゆれる）。"""
    n = int(0.35 * SR)
    tt = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(55 - 20 * tt) / SR) * np.exp(-tt / 0.09) * 0.9 + lp(noise(0.35, 5), 300) * np.exp(-tt / 0.05)


def siren(dur, seed=0):
    """遠くのサイレン（ウー、ウー）。"""
    tt = np.arange(int(dur * SR)) / SR
    f = 620 + 260 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.35 * tt + seed))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.10
    return lp(x, 2500) * np.minimum(1, tt / 0.8)


def shutter(seed=0):
    """カメラの「カシャ」。"""
    n = int(0.12 * SR)
    tt = np.arange(n) / SR
    x = band(noise(0.12, seed), 2000, 9000) * (np.exp(-tt / 0.012) + 0.6 * np.exp(-np.maximum(0, tt - 0.05) / 0.01) * (tt > 0.05))
    return x * 0.8


def ding(f0=1568):
    """レジの「チーン」。"""
    tt = np.arange(int(1.2 * SR)) / SR
    return (np.sin(2 * np.pi * f0 * tt) + 0.4 * np.sin(2 * np.pi * f0 * 2.76 * tt)) * np.exp(-tt / 0.35) * 0.18


def creak(seed=0, dur=0.7):
    """車がゆれる「ギシッ」。"""
    tt = np.arange(int(dur * SR)) / SR
    f = 180 + 60 * np.sin(2 * np.pi * 1.5 * tt + seed)
    return band(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.2 + noise(dur, seed) * 0.05, 200, 2500) * np.sin(np.pi * tt / dur)


def mallet(fq, dur=0.6):
    """マリンバのような、やわらかい木の音。"""
    tt = np.arange(int(dur * SR)) / SR
    x = np.sin(2 * np.pi * fq * tt) * np.exp(-tt * 7) + 0.12 * np.sin(2 * np.pi * fq * 3 * tt) * np.exp(-tt * 25)
    x *= np.minimum(1.0, tt / 0.004)
    return 0.5 * x


def chime(fqs, dur=1.5):
    """やさしい鐘の和音（ポロン）。"""
    tt = np.arange(int(dur * SR)) / SR
    x = np.zeros_like(tt)
    for k, fq in enumerate(fqs):
        d = np.clip(tt - 0.04 * k, 0, None)
        x += (np.sin(2 * np.pi * fq * d) + 0.3 * np.sin(2 * np.pi * fq * 2.76 * d) * np.exp(-d * 6)) * np.exp(-d * 2.5) * (tt >= 0.04 * k)
    return 0.3 * x * np.minimum(1.0, tt / 0.006)


def clap(seed):
    """遠くの、やわらかい拍手1回。"""
    n = int(0.08 * SR)
    tt = np.arange(n) / SR
    return lp(band(noise(0.08, seed), 700, 3500), 3000)[:n] * np.exp(-tt * 45) * 0.8


def build_audio(total):
    st = {s["name"]: TL.start_of(s["name"]) for s in TL.SHOTS}
    a = np.zeros(int(total * SR) + SR)

    def put(x, at, gain=1.0):
        i = int(at * SR)
        j = min(len(a), i + len(x))
        if j > i and i >= 0:
            a[i:j] += gain * x[: j - i]

    put(CC.ambience(total), 0, 1.0)
    rng = np.random.default_rng(5)
    # 冒頭：やわらかい「ポロン」→ マリンバの明るいフレーズ＋やさしい拍手と歓声 → 5.6秒で消える（キラキラ＋しぼむ音）
    put(chime([523.3, 659.3, 784.0, 1046.5], 1.6), 0.0, 0.55)
    notes = [523.3, 659.3, 784.0, 659.3, 880.0, 784.0, 659.3, 784.0, 1046.5, 880.0, 784.0, 659.3, 698.5, 784.0, 880.0, 1046.5]
    for k, fq in enumerate(notes):
        tt = 0.35 + k * 0.3
        if tt < TL.T_VANISH - 0.2:
            put(mallet(fq), tt, 0.32 if k % 4 else 0.42)
            if k % 2 == 0:
                put(mallet(fq / 2, 0.9) * 0.6, tt, 0.25)
    put(lp(FC.cheer(TL.T_VANISH, 81), 2200), 0.0, 0.45)
    t0 = 0.4
    while t0 < TL.T_VANISH - 0.1:
        put(clap(int(t0 * 991)), t0, rng.uniform(0.10, 0.18))
        t0 += rng.uniform(0.05, 0.11)
    for k in range(1, 6):
        put(mallet(1568.0 if k > 1 else 2093.0, 0.35), TL.T_VANISH - k, 0.22)
    put(lp(PC.poof(2), 3000), TL.T_VANISH, 0.6)
    put(CC.sparkle(1, 2.0), TL.T_VANISH, 0.5)
    put(lp(PC.deflate(1.3), 2500), TL.T_VANISH + 0.3, 0.9)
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
    t = st["b01_zero"]
    put(PC.heartbeat(), t + 0.3, 0.9)
    put(PC.heartbeat(), t + 1.3, 0.7)
    t = st["b02_confuse"]
    put(SC.murmur(4.5, 82), t, 0.9)
    for k in range(17):
        put(CC.pop(), t + (8 + k * 3) / FPS, 0.25)
    t = st["b03_home"]
    for k in range(3):
        put(rustle(200 + k, 0.4), t + (20 + 28 * k) / FPS, 1.0)
        put(FC.thud() * 0.25, t + (29 + 28 * k) / FPS, 0.6)
    t = st["b04_heat"]
    put(kettle(5.0, 83), t, 1.0)
    put(SC.murmur(5.0, 84) * 0.8, t, 0.7)
    t = st["b05_reveal"]
    for k in range(10):
        put(PC.clink(k), t + 0.4 + 0.22 * k, 0.6)
    put(CC.sparkle(2, 1.6), t + 0.4, 0.6)
    put(PC.impact() * 0.6, t + 2.6, 0.8)
    put(kettle(2.4, 85), t + 2.6, 0.8)
    t = st["b06_shout"]
    put(roar(5.0, 86), t, 1.2)
    put(rattle(3.4, 87), t, 1.0)
    put(glass_crack(88), t + 3.4, 1.2)
    t = st["b07_strike"]
    put(FC.wind(6.0, 89), t, 0.6)
    put(chant(6.0, 90), t, 1.1)
    t = st["b08_empty"]
    for k in range(5):
        put(phone_ring(2.0, (420 + 30 * k, 470 + 30 * k)), t + 0.2 + 0.5 * k, 0.8)
    # 大暴れ：怒鳴り声・書類の音・机がひっくり返る音・着地のドン（16コマおき）
    for name, t_off in (("b09_riot", 0), ("b10_peak", 270)):
        s = TL.shot(name)
        t = st[name]
        dur = s["frames"] / FPS
        put(roar(dur, 91 + t_off), t, 1.1)
        k = 0
        while k * 0.12 < dur:
            put(rustle(400 + k + t_off), t + k * 0.12 + rng.uniform(0, 0.05), rng.uniform(0.3, 0.6))
            k += 1
        for f in range(1, s["frames"] + 1):
            if (f + t_off) % 16 == 0:
                put(thump(), t + (f - 1) / FPS, 0.9)
        for j in range(7):
            f0 = 10 + j * 26 - t_off + 9
            if 1 <= f0 <= s["frames"]:
                put(crash(500 + j), t + (f0 - 1) / FPS, 1.0)
    # 国会議員のボーナス：お金のチャリン・キラキラ・議員の歓声
    t = st["b11_diet"]
    put(FC.cheer(5.0, 92) * 0.8, t, 0.8)
    put(CC.sparkle(3, 2.0), t + 0.3, 0.7)
    for k in range(14):
        put(PC.clink(20 + k), t + 0.3 + 0.3 * k, 0.5)
    put(PC.impact() * 0.6, t + 2.6, 0.8)
    # 街中で大暴動：怒鳴り声・シュプレヒコール・サイレン・ビラ・ごみ箱・車のきしみ・跳ねる足音
    t = st["b12_city"]
    dur = TL.shot("b12_city")["frames"] / FPS
    put(roar(dur, 93), t, 1.2)
    put(chant(dur, 94, beat=0.55), t, 0.8)
    put(siren(dur, 1), t, 0.9)
    for k in range(int(dur / 0.15)):
        put(rustle(600 + k), t + k * 0.15 + rng.uniform(0, 0.05), rng.uniform(0.2, 0.45))
    for f in range(16, TL.shot("b12_city")["frames"], 16):
        put(thump() * 0.6, t + f / FPS, 0.7)
    for k in range(int(dur / 0.73)):
        put(creak(k), t + 0.3 + k * 0.73, 0.7)
    for k, tt in enumerate((1.2, 3.1, 5.4, 6.8)):
        put(crash(700 + k) * 0.5, t + tt, 0.6)
    # 記者会見：カシャカシャ → 頭を下げる瞬間にドン
    t = st["b13_giveup"]
    put(SC.murmur(4.5, 95) * 0.6, t, 0.6)
    for k in range(40):
        put(shutter(800 + k), t + rng.uniform(0.1, 4.3), rng.uniform(0.5, 0.9))
    for k in range(10):
        put(shutter(900 + k), t + 2.2 + 0.05 * k, 0.8)
    put(PC.impact(), t + 2.2, 0.9)
    # 倍額支給：ドン → キラキラ → 大歓声
    t = st["b14_double"]
    put(PC.heartbeat(), t + 0.2, 0.6)
    put(CC.sparkle(4, 2.0), t + 0.45, 1.0)
    put(PC.impact(), t + 1.8, 1.0)
    put(FC.cheer(3.2, 96), t + 1.8, 1.1)
    # 商店街で爆買い：にぎわい・足音・レジのチーン
    t = st["b15_shop"]
    dur = TL.shot("b15_shop")["frames"] / FPS
    put(SC.murmur(dur, 97), t, 0.9)
    put(FC.cheer(dur, 98) * 0.4, t, 0.5)
    k = 0
    while k * 0.17 < dur:
        put(SC.step(1000 + k), t + k * 0.17 + rng.uniform(0, 0.05), rng.uniform(0.3, 0.6))
        k += 1
    for k, tt in enumerate((0.6, 1.5, 2.3, 3.0, 3.9, 4.8, 5.6, 6.5, 7.2)):
        put(ding(1568 if k % 2 else 1760), t + tt, 0.8)
    a = a / max(1e-6, np.abs(a).max()) * 0.8
    return a


PC.draw = draw
PC.build_audio = build_audio
PC.end_card = end_card

if __name__ == "__main__":
    PC.main()
