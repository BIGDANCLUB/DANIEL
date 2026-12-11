"""「もしも文句を言うと口から火が出たら？」の合成。嘘版（US-001）の合成（丸ゴシック＋黄緑のキーワード、やわらかい冒頭の音）をもとに、文字・音を差しかえる。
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
PC.WORD, PC.PRE, PC.POST = "文句", "もしも", "で口から火が出たら？"
PC.EXPO = {}


def draw(s, i, base):
    g = PC.look(base, s)
    fade = CC.fade
    W_, P_, Q_ = PC.WORD, PC.PRE, PC.POST
    if s.get("kind") == "open":
        sec = s.get("t0", 0.0) + i / FPS
        if sec < TL.T_RULE:
            open_title(g, sec)
            UC.open_countdown(g, "ルールが変わるまで", TL.T_RULE - sec)
            Y.headline(g, "月曜の朝 日本中で[文句]", ["「また月曜か」", "「電車おそい」"], fade(sec, 0.2, 1.6), y=HY, size=HS)
            Y.headline(g, "もうすぐ 文句で[口から火]", ["小さな文句も", "ぜんぶ"], fade(sec, 1.6, TL.T_RULE + 0.01), y=HY, size=HS)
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
    """冒頭のタイトル（2行、白い丸ゴシック＋やわらかい影、「文句」は黄緑）。ポンと出て、「文句」が小さく弾む。"""
    lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    size = 116
    tf = rf(size, "ExtraBold")
    while tf.getlength("口から火が出たら？") > 990:
        size -= 2
        tf = rf(size, "ExtraBold")
    bump = -14 * max(0.0, math.sin(2 * math.pi * sec / 0.8)) * (sec > 0.5)
    parts = [("もしも", (255, 255, 255)), ("文句", GREEN), ("を言うと", (255, 255, 255))]
    x = 540 - sum(tf.getlength(s) for s, _ in parts) / 2
    for s, col in parts:
        PC.O.shadow_text(lay, (x, 335 + (bump if s == "文句" else 0)), s, tf, fill=col, anchor="lm", blur=6, alpha=150)
        x += tf.getlength(s)
    PC.O.shadow_text(lay, (540, 335 + size * 1.15), "口から火が出たら？", tf, anchor="mm", blur=6, alpha=150)
    PC.O.shadow_text(lay, (540, 588), "月曜の朝、駅前で", rf(42, "ExtraBold"), anchor="mm", blur=4, alpha=160)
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
def fire(dur=1.0, seed=0, big=1.0):
    """口から火「ボォーッ」（やわらかい、こもった風の音）。"""
    tt = np.arange(int(dur * SR)) / SR
    x = lp(noise(dur, seed), 500 + 300 * big) * 1.6 + band(noise(dur, seed + 1), 600, 2200) * 0.25
    x += 0.15 * np.sin(2 * np.pi * (70 + 10 * big) * tt) * big
    return x * np.minimum(1, tt / 0.06) * np.clip((dur - tt) / 0.25, 0, 1)


def hiss(dur, seed=0):
    """スプリンクラー・放水の「シャーッ」。"""
    tt = np.arange(int(dur * SR)) / SR
    return lp(band(noise(dur, seed), 2000, 7000), 6000) * 0.5 * np.minimum(1, tt / 0.3) * np.clip((dur - tt) / 0.3, 0, 1)


def sizzle(dur, seed=0):
    """焼き鳥の「ジュウ」。"""
    out = np.zeros(int(dur * SR))
    r = np.random.default_rng(seed)
    for _ in range(int(dur * 60)):
        i = int(r.uniform(0, len(out) - 400))
        out[i:i + 300] += band(noise(300 / SR, int(r.integers(0, 9999))), 3000, 9000)[:300] * r.uniform(0.1, 0.4)
    return out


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

    def gr(at, seed, f0=150, d=0.6):
        put(soft_pop(560 + 40 * (seed % 4)), at, 0.45)
        put(lp(mumble(d, seed, f0), 2400), at, 0.55)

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
    # 冒頭：やわらかい「ポロン」→ ぽこぽこマリンバ＋ぶつぶつ文句 → 5秒で「ボォーッ」
    put(chime([523.3, 659.3, 784.0, 1046.5], 1.6), 0.0, 0.55)
    notes = [392.0, 523.3, 659.3, 523.3, 440.0, 587.3, 698.5, 587.3, 392.0, 523.3, 659.3, 784.0, 698.5, 587.3, 523.3, 493.9]
    for k, fq in enumerate(notes):
        tt = 0.3 + k * 0.28
        if tt < TL.T_RULE - 0.15:
            put(mallet(fq), tt, 0.34 if k % 4 else 0.44)
            if k % 2 == 0:
                put(mallet(fq / 2, 0.9) * 0.6, tt, 0.25)
    put(lp(SC.murmur(TL.T_RULE, 501), 1800), 0.0, 0.55)
    for k in range(10):
        gr(f2t(3 + k * 7), 510 + k, 130 + 15 * (k % 3), 0.4)
    gr(1.3, 525, 120, 1.0)
    for k in range(1, 5):
        put(mallet(1568.0, 0.35), TL.T_RULE - k, 0.2)
    put(fire(1.8, 530, 1.6), TL.T_RULE, 1.0)
    put(CC.sparkle(1, 1.6), TL.T_RULE, 0.4)
    for k in range(10):
        put(fire(0.8, 531 + k, 0.8), TL.T_RULE + (10 + k * 5) / FPS, 0.45)
    put(lp(SC.murmur(2.0, 545), 2200), TL.T_RULE + 0.3, 0.8)
    # 1) 小さな火・大きな火
    t = st["h01_rule"]
    put(lp(SC.murmur(dur("h01_rule"), 550), 2000), t, 0.6)
    gr(t + f2t(10), 551, 140)
    put(fire(0.7, 552, 0.5), t + f2t(34), 0.6)
    gr(t + f2t(70), 553, 120, 0.8)
    put(fire(1.4, 554, 1.6), t + f2t(92), 1.0)
    # 2) 会社：部長 → スプリンクラー
    t = st["h02_office"]
    gr(t + f2t(8), 560, 110, 0.9)
    put(fire(1.5, 561, 1.4), t + f2t(28), 1.0)
    for k in range(30):
        put(BC.rustle(570 + k), t + f2t(34) + rng.uniform(0, 1.5), rng.uniform(0.2, 0.4))
    for k in range(4):
        gr(t + f2t(40 + k * 18), 580 + k, 150, 0.5)
        put(fire(0.6, 585 + k, 0.5), t + f2t(52 + k * 18), 0.5)
    put(hiss(dur("h02_office") - 2.0, 590), t + 2.0, 0.8)
    # 3) 居酒屋：ジュウ
    t = st["h03_izakaya"]
    put(lp(SC.murmur(dur("h03_izakaya"), 600), 2000), t, 0.7)
    put(sizzle(dur("h03_izakaya"), 601), t, 0.5)
    for k in range(4):
        gr(t + f2t(8 + k * 34), 610 + k, 130 + 10 * k, 0.7)
        put(fire(0.8, 615 + k, 0.6), t + f2t(22 + k * 34), 0.6)
        put(sizzle(0.8, 620 + k) * 2, t + f2t(24 + k * 34), 0.6)
    # 4) 駅のホーム
    t = st["h04_station"]
    put(lp(BC.roar(dur("h04_station"), 630), 2500), t, 0.7)
    for k in range(4):
        gr(t + f2t(14 + k * 8), 631 + k, 130, 0.6)
    for k in range(12):
        put(fire(1.0, 640 + k, 1.0), t + f2t(30) + rng.uniform(0, 1.8), 0.4)
    # 5) 国会：ヤジの火 → 特大
    t = st["h05_diet"]
    put(lp(SC.murmur(dur("h05_diet"), 650), 2000), t, 0.6)
    gr(t + f2t(10), 651, 110, 1.0)
    for k in range(4):
        gr(t + f2t(30 + k * 6), 652 + k, 140, 0.6)
    for k in range(10):
        put(fire(0.9, 660 + k, 0.9), t + f2t(40) + rng.uniform(0, 1.5), 0.4)
    gr(t + 4.0, 670, 100, 1.2)
    put(fire(2.2, 671, 2.5), t + 4.5, 1.2)
    # 6) 消防車：サイレン・放水・あちこちの火
    t = st["h06_fire"]
    put(BC.siren(dur("h06_fire"), 3) * 0.6, t, 0.5)
    put(hiss(dur("h06_fire"), 680), t, 0.6)
    gr(t + f2t(20), 681, 140, 0.8)
    for k in range(10):
        put(fire(0.9, 690 + k, 0.9), t + rng.uniform(0, dur("h06_fire") - 1), 0.35)
    # 7) 増税のニュース → いっせいに
    t = st["h07_news"]
    put(lp(BC.roar(dur("h07_news"), 700), 2500), t + 0.5, 0.8)
    for k in range(8):
        put(fire(1.6, 701 + k, 1.2), t + f2t(20) + rng.uniform(0, 0.7), 0.4)
    # 8) 宇宙：低いうなり＋遠いゴォーッ
    t = st["h08_space"]
    put(drone(dur("h08_space")), t, 0.8)
    put(fire(dur("h08_space"), 710, 2.5) * 0.6, t, 0.6)
    # 9) がまん：プー（ふくらむ）
    t = st["h09_gaman"]
    put(lp(SC.murmur(dur("h09_gaman"), 720), 1500), t, 0.4)
    tt = np.arange(int(4.5 * SR)) / SR
    put(0.25 * np.sin(2 * np.pi * np.cumsum(200 + 120 * tt / 4.5) / SR) * np.minimum(1, tt / 0.3) * np.clip((4.5 - tt) / 0.3, 0, 1), t + 1.0, 0.6)
    put(PC.heartbeat(), t + 2.5, 0.6)
    put(PC.heartbeat(), t + 3.5, 0.7)
    put(PC.heartbeat(), t + 4.5, 0.8)
    # 10) 社長のひとこと → 全員が爆発
    t = st["h10_boom"]
    gr(t + f2t(12), 730, 150, 1.2)
    put(UC.CC.whoosh(0.8, 731), t + f2t(70), 0.6)
    put(fire(2.4, 732, 3.0), t + f2t(75), 1.4)
    put(lp(BC.roar(3.0, 733), 2500), t + f2t(78), 0.8)
    # 11) 発電所：ブースの文句と火・タービンの回る音
    t = st["h11_power"]
    tt = np.arange(int(dur("h11_power") * SR)) / SR
    put(0.12 * np.sin(2 * np.pi * 110 * tt) + lp(noise(dur("h11_power"), 740), 400) * 0.5, t, 0.6)
    for k in range(6):
        gr(t + f2t(10 + k * 22), 741 + k, 130 + 15 * k, 0.6)
        put(fire(1.0, 750 + k, 0.6), t + f2t(18 + k * 22), 0.5)
        put(BC.ding(1568 + 100 * k), t + f2t(20 + k * 22), 0.25)
    # 12) 家：妻の文句 → 火 → 消火器
    t = st["h12_home"]
    gr(t + f2t(10), 760, 230, 0.9)
    put(fire(1.2, 761, 0.7), t + f2t(30), 0.8)
    put(hiss(1.4, 762), t + f2t(60), 0.8)
    gr(t + f2t(70), 763, 120, 0.5)
    a = a / max(1e-6, np.abs(a).max()) * 0.8
    return a


PC.draw = draw
PC.build_audio = build_audio
PC.end_card = end_card

if __name__ == "__main__":
    PC.main()
