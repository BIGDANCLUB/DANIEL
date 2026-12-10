"""「もしも給料が空から降ってきたら？」の合成。嘘版（US-001）の合成（丸ゴシック＋黄緑のキーワード、やわらかい冒頭の音）をもとに、文字・音を差しかえる。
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
PC.WORD, PC.PRE, PC.POST = "給料", "もしも", "が空から降ったら？"
PC.EXPO = {}


def draw(s, i, base):
    g = PC.look(base, s)
    fade = CC.fade
    W_, P_, Q_ = PC.WORD, PC.PRE, PC.POST
    if s.get("kind") == "open":
        sec = s.get("t0", 0.0) + i / FPS
        if sec < TL.T_RULE:
            open_title(g, sec)
            UC.open_countdown(g, "給料が降るまで", TL.T_RULE - sec)
            Y.headline(g, "日本の給料 1か月で[約20兆円]", ["働く人 約6000万人分", ""], fade(sec, 0.4, 2.6), y=HY, size=HS)
            Y.headline(g, "もうすぐ 給料は[空]から降る", ["正午ちょうど", "1万円札で"], fade(sec, 2.6, TL.T_RULE + 0.01), y=HY, size=HS)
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


def open_title(g, sec):
    """冒頭のタイトル（2行、白い丸ゴシック＋やわらかい影、「給料」は黄緑）。ポンと出て、「給料」が小さく弾む。"""
    lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    size = 116
    tf = rf(size, "ExtraBold")
    while tf.getlength("空から降ってきたら？") > 990:
        size -= 2
        tf = rf(size, "ExtraBold")
    bump = -14 * max(0.0, math.sin(2 * math.pi * sec / 0.8)) * (sec > 0.5)
    parts = [("もしも", (255, 255, 255)), ("給料", GREEN), ("が", (255, 255, 255))]
    x = 540 - sum(tf.getlength(s) for s, _ in parts) / 2
    for s, col in parts:
        PC.O.shadow_text(lay, (x, 335 + (bump if s == "給料" else 0)), s, tf, fill=col, anchor="lm", blur=6, alpha=150)
        x += tf.getlength(s)
    PC.O.shadow_text(lay, (540, 335 + size * 1.15), "空から降ってきたら？", tf, anchor="mm", blur=6, alpha=150)
    PC.O.shadow_text(lay, (540, 588), "今日は 給料日", rf(42, "ExtraBold"), anchor="mm", blur=4, alpha=160)
    u = min(1.0, sec / 0.3)
    s = 1.0 + 0.2 * (1 - u) ** 2
    if abs(s - 1.0) > 1e-3:
        big = lay.resize((int(1080 * s), int(1920 * s)), Image.BICUBIC)
        lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        lay.alpha_composite(big, (0, 0), ((big.width - 1080) // 2, int((big.height - 1920) * 0.2)))
    if u < 1:
        lay.putalpha(lay.split()[3].point(lambda v: int(v * min(1.0, u * 2.5))))
    g.alpha_composite(lay)


def end_card(im):
    PC.O.shadow_text(im, (540, 860), "次はどんな", Y.f(92, "Black"), anchor="mm", blur=6, alpha=170)
    PC.O.runs_text(im, 540, 1013, [("もしも", Y.KEY), ("が見たい？", Y.WHITE)], Y.f(92, "Black"))
    PC.O.shadow_text(im, (540, 1100), "コメントで聞かせてください", Y.f(40, "Bold"), anchor="mm", blur=4, alpha=150)


# ---------- 音 ----------
def flutter(dur, seed=0, dens=14.0):
    """札がひらひら・バサバサ（紙の音をたくさん重ねる）。"""
    out = np.zeros(int(dur * SR) + SR)
    r = np.random.default_rng(seed)
    t = 0.0
    while t < dur:
        x = BC.rustle(int(r.integers(0, 10000)), r.uniform(0.12, 0.3)) * r.uniform(0.3, 0.8)
        i = int(t * SR)
        out[i:i + len(x)] += x
        t += r.exponential(1.0 / dens)
    out = out[: int(dur * SR)]
    tt = np.arange(len(out)) / SR
    return lp(out, 6000) * np.minimum(1, tt / 0.3) * np.clip((dur - tt) / 0.3, 0, 1)


def vacuum(dur, seed=0):
    """空の掃除機「ゴォォー」（低いモーター音＋吸いこむ風）。"""
    tt = np.arange(int(dur * SR)) / SR
    x = 0.25 * np.sin(2 * np.pi * 95 * tt) + 0.12 * np.sin(2 * np.pi * 190 * tt) + lp(noise(dur, seed), 700) * 1.2
    x += band(noise(dur, seed + 1), 800, 2500) * 0.25 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * tt))
    return x * np.minimum(1, tt / 0.5) * np.clip((dur - tt) / 0.4, 0, 1)


def rocket_rumble(dur, seed=0):
    tt = np.arange(int(dur * SR)) / SR
    x = lp(noise(dur, seed), 260) * 2.2 + band(noise(dur, seed + 1), 300, 1500) * 0.3
    return x * np.minimum(1, tt / 0.6) * np.clip((dur - tt) / 0.5, 0, 1)


def soft_boom(seed=0):
    """やわらかい「ボフッ」（はじける）。"""
    tt = np.arange(int(1.6 * SR)) / SR
    x = lp(noise(1.6, seed), 220) * np.exp(-tt / 0.35) * 3.0 + np.sin(2 * np.pi * 70 * tt) * np.exp(-tt / 0.25) * 0.6
    return x * np.minimum(1, tt / 0.01)


def kids(dur, seed=0):
    """子どもたちのはしゃぐ声（高めのガヤガヤ）。"""
    out = np.zeros(int(dur * SR))
    for k in range(5):
        x = mumble(dur, seed + k, 260 + 40 * k)
        out += x[: len(out)] * 0.5
    return lp(out, 4000)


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
            put(soft_pop(700), st[name] + a0, 0.5)
    # 冒頭：やわらかい「ポロン」→ ぽこぽこ弾むマリンバ＋遠いざわめき → 正午に札がバサーッ＋歓声
    put(chime([523.3, 659.3, 784.0, 1046.5], 1.6), 0.0, 0.55)
    notes = [523.3, 659.3, 784.0, 659.3, 587.3, 698.5, 880.0, 698.5, 523.3, 659.3, 784.0, 1046.5, 880.0, 784.0, 698.5, 659.3]
    for k, fq in enumerate(notes):
        tt = 0.3 + k * 0.28
        if tt < TL.T_RULE - 0.15:
            put(mallet(fq), tt, 0.34 if k % 4 else 0.44)
            if k % 2 == 0:
                put(mallet(fq / 2, 0.9) * 0.6, tt, 0.25)
    put(lp(SC.murmur(TL.T_RULE, 301), 1800), 0.0, 0.6)
    for k in range(1, 5):
        put(mallet(1568.0, 0.35), TL.T_RULE - k, 0.2)
    put(chime([784.0, 987.8, 1174.7, 1568.0], 2.0), TL.T_RULE, 0.6)
    put(CC.sparkle(1, 2.0), TL.T_RULE, 0.5)
    put(flutter(dur("k00_open") - TL.T_RULE, 302, 22), TL.T_RULE, 0.8)
    put(lp(SC.murmur(2.0, 303), 2200), TL.T_RULE + 0.2, 1.0)
    # 1) 札の雨
    t = st["k01_rain"]
    put(flutter(dur("k01_rain"), 310, 20), t, 0.8)
    put(lp(SC.murmur(dur("k01_rain"), 311), 2200), t, 0.8)
    # 2) 争奪戦
    t = st["k02_grab"]
    put(flutter(dur("k02_grab"), 320, 14), t, 0.6)
    put(lp(BC.roar(dur("k02_grab"), 321), 2500), t, 0.6)
    for f in (12, 50):
        put(soft_pop(560), t + f2t(f), 0.5)
        put(lp(mumble(0.7, 322 + f, 170), 2400), t + f2t(f), 0.6)
    # 3) 天引き：空の掃除機
    t = st["k03_tax"]
    put(vacuum(dur("k03_tax"), 330), t, 0.9)
    put(flutter(dur("k03_tax"), 331, 10), t, 0.5)
    put(lp(BC.chant(dur("k03_tax"), 332, beat=0.6), 2500), t + 1.0, 0.5)
    for f in (20, 70):
        put(soft_pop(560), t + f2t(f), 0.5)
        put(lp(mumble(0.6, 333 + f, 160), 2400), t + f2t(f), 0.6)
    # 4) 国会の網 → 怒り
    t = st["k04_diet"]
    put(flutter(dur("k04_diet"), 340, 12), t, 0.5)
    put(lp(SC.murmur(4.2, 341), 2000), t, 0.6)
    put(soft_pop(600), t + f2t(20), 0.5)
    put(lp(mumble(1.2, 342, 120), 2200), t + f2t(20), 0.6)
    put(lp(BC.roar(3.8, 343), 2500), t + 4.2, 0.8)
    put(lp(BC.chant(3.8, 344, beat=0.6), 2500), t + 4.2, 0.7)
    for f in (fr_(4.2) + 6, fr_(4.2) + 30):
        put(soft_pop(560), t + f2t(f), 0.5)
    # 5) 雲の上：風・気球のバーナー
    t = st["k05_sky"]
    put(FC.wind(dur("k05_sky"), 350), t, 0.8)
    put(flutter(dur("k05_sky"), 351, 10), t, 0.5)
    put(UC.jet(4.0, 352) * 0.6, t + 1.5, 0.6)
    put(soft_pop(600), t + f2t(15), 0.5)
    put(lp(mumble(0.8, 353, 150), 2400), t + f2t(15), 0.6)
    # 6) 宇宙：静けさ＋ロケット
    t = st["k06_space"]
    put(drone(dur("k06_space")), t, 0.8)
    put(rocket_rumble(dur("k06_space"), 360), t, 0.6)
    put(CC.sparkle(6, 2.0), t + 0.4, 0.4)
    for f in (fr_(4.2), fr_(4.2) + 24):
        put(soft_pop(520), t + f2t(f), 0.5)
        put(lp(mumble(0.9, 361 + f, 130), 2200), t + f2t(f), 0.6)
    # 7) はじける：ボフッ＋キラキラ＋札のあらし
    t = st["k07_burst"]
    put(drone(dur("k07_burst")) * 0.6, t, 0.6)
    put(soft_boom(370), t + f2t(24), 1.0)
    put(CC.sparkle(7, 2.2), t + f2t(24), 0.6)
    put(CC.whoosh(1.6, 371), t + f2t(26), 0.7)
    put(flutter(dur("k07_burst") - 1.0, 372, 26), t + 1.0, 0.8)
    # 8) 札の海：ガサガサ＋楽しいざわめき
    t = st["k08_flood"]
    put(flutter(dur("k08_flood"), 380, 18), t, 0.7)
    put(lp(SC.murmur(dur("k08_flood"), 381), 2200), t, 0.7)
    put(soft_pop(620), t + f2t(30), 0.5)
    put(lp(mumble(0.8, 382, 140), 2400), t + f2t(30), 0.6)
    # 9) コンビニ：入店のチャイム・レジ
    t = st["k09_value"]
    put(PC.door_chime(), t + 0.1, 0.5)
    put(soft_pop(620), t + f2t(20), 0.5)
    put(lp(mumble(0.8, 390, 200), 2400), t + f2t(20), 0.6)
    put(BC.ding(), t + f2t(60), 0.4)
    put(soft_pop(520), t + f2t(90), 0.5)
    put(lp(mumble(0.6, 391, 130), 2400), t + f2t(90), 0.6)
    # 10) 公園：子どもの声・ぼふっ
    t = st["k10_park"]
    put(kids(dur("k10_park"), 400), t, 0.5)
    put(flutter(dur("k10_park"), 401, 6), t, 0.4)
    for k in range(10):
        put(BC.thump() * 0.4, t + rng.uniform(0.6, dur("k10_park") - 0.3), 0.5)
    # 11) 家
    t = st["k11_home"]
    put(soft_pop(600), t + f2t(14), 0.5)
    put(lp(mumble(0.9, 410, 230), 2400), t + f2t(14), 0.6)
    put(soft_pop(500), t + f2t(62), 0.5)
    put(lp(mumble(0.4, 411, 130), 2400), t + f2t(62), 0.6)
    a = a / max(1e-6, np.abs(a).max()) * 0.8
    return a


def fr_(sec):
    return int(round(sec * FPS)) + 1


PC.draw = draw
PC.build_audio = build_audio
PC.end_card = end_card

if __name__ == "__main__":
    PC.main()
