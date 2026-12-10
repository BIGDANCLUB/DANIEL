"""「もしも冬のボーナスがなかったら？」の合成。フェロモン版（PH-001）の合成（よねあぷ型の文字＋効果音＋BGM）をもとに、文字・音を差しかえる。
usage: python3 compose.py frames_root out.mp4 [bgm.wav]"""
import importlib.util
import os
import sys

import numpy as np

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
            Y.big_title(g, W_, P_, "が", "なかったら？", "12月10日、冬のボーナスの支給日。明細を開いたら――")
            Y.countdown(g, "明細を開くまで", TL.T_VANISH - sec)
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
    # 冒頭：ドン → 歓声と拍手、走る足音、紙の音が細かく → 5.6秒で消える（キラキラ＋ひゅるる）
    put(PC.impact(), 0.0, 1.0)
    put(FC.cheer(TL.T_VANISH, 81), 0.0, 1.0)
    t0 = 0.05
    while t0 < TL.T_VANISH:
        put(rustle(int(t0 * 991)), t0, rng.uniform(0.5, 0.9))
        t0 += rng.uniform(0.10, 0.16)
    t0 = 0.3
    while t0 < TL.T_VANISH:
        put(SC.step(int(t0 * 977)), t0, rng.uniform(0.5, 0.9))
        t0 += rng.uniform(0.12, 0.2)
    for k, tt in enumerate((0.8, 1.9, 3.0, 4.1)):
        put(PC.pass_by(0.9, 90 + k), tt, 0.7)
    put(CC.whoosh(0.9, 51), 2.5, 0.8)
    for k in range(1, 6):
        put(CC.tick(), TL.T_VANISH - k, 0.6)
    put(PC.poof(2), TL.T_VANISH, 1.0)
    put(CC.sparkle(1, 2.0), TL.T_VANISH, 0.9)
    put(PC.deflate(1.3), TL.T_VANISH + 0.3, 1.2)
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
