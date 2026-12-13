"""もしも本音を隠すと、背中に本音を叫ぶ応援団が現れたら？　字幕・演出・音の合成。
python3 compose.py frames_root out.mp4 [bgm.wav]
"""
import importlib.util
import math
import os
import subprocess
import sys
import tempfile
import wave
from bisect import bisect_left
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timeline as TL  # ほかの版より先に読む

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("gc_compose", HERE.parent / "gacha" / "compose.py")
GC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(GC)
UC, PC, CC, SC, Y = GC.UC, GC.PC, GC.CC, GC.SC, GC.Y
rf, mallet, chime, soft_pop = GC.rf, GC.mallet, GC.chime, GC.soft_pop
FPS, SR = TL.FPS, GC.SR
PC.WORD, PC.PRE, PC.POST = "応援団", "もしも本音を隠すと", "が出たら？"
PC.EXPO = {"o07_space": 1.08, "o06_city": 1.1, "o01_rule": 1.15}
TEASER = TL.shot("t00_teaser")
SIZE = (Y.W, Y.H)


# 影のぼかしは文字の周りだけで計算。同じ字幕や時計の見出しは使い回す。
_shadow = PC.O.shadow_text


@lru_cache(maxsize=100)
def text_tile(text, font, fill, anchor, blur, alpha):
    left, top, right, bottom = font.getbbox(text, anchor=anchor)
    pad = int(blur*5+10)
    tile = Image.new("RGBA", (right-left+pad*2, bottom-top+pad*2))
    _shadow(tile, (pad-left, pad-top), text, font, fill=fill, anchor=anchor, blur=blur, alpha=alpha)
    return tile, left-pad, top-pad


def shadow_text(im, xy, text, f, fill=(255, 255, 255), anchor="la", blur=6, alpha=150):
    tile, x, y = text_tile(text, f, fill, anchor, blur, alpha)
    im.alpha_composite(tile, (round(xy[0]+x), round(xy[1]+y)))


PC.O.shadow_text = shadow_text
rf = Y.f = UC.rf = lru_cache(maxsize=48)(rf)


@lru_cache(maxsize=48)
def lettering(text, size, color):
    """影とふちを含めて、長い札も画面の幅に収める。"""
    font = rf(size, "ExtraBold")
    if font.getlength(text) > 970:
        size = int(size*970/font.getlength(text))
        font = rf(size, "ExtraBold")
    tile = Image.new("RGBA", (1080, 2*size+100))
    xy = (540, tile.height//2)
    GC.fill_text(tile, xy, text, font, "red" if color=="sunset" else color, 0, stroke=max(7, size//11))
    if color=="sunset":
        mask = Image.new("L", tile.size)
        ImageDraw.Draw(mask).text(xy, text, font=font, fill=255, anchor="mm")
        _, y0, _, y1 = mask.getbbox()
        u = np.clip((np.arange(tile.height)-y0)/(y1-y0), 0, 1)[:, None]
        rgb = (1-u)*[255, 244, 112]+u*[255, 43, 17]
        tile.paste(Image.fromarray(rgb.astype("uint8")[:, None, :]).resize(tile.size), mask=mask)
    return tile


def title(g, text, size, y, color="white", x=540):
    tile = lettering(text, size, color)
    g.alpha_composite(tile, (x-540, y-tile.height//2))


def cutin(g, t, a, b, text, color):
    # 旗と看板が読めるように、帯は下の見出しのすぐ上を通す。
    offset = int(1250*(max(0, 1-(t-a)/0.15)**2 - max(0, 1-(b-t)/0.15)**2))
    y = 1202
    lay = Image.new("RGBA", SIZE)
    d = ImageDraw.Draw(lay)
    poly = [(offset-60, y-58), (offset+1140, y-166), (offset+1140, y+58), (offset-60, y+166)]
    d.polygon(poly, fill=(211, 22, 40, 234) if color == "red" else (228, 143, 9, 240))
    for i in (0, 2):
        d.line(poly[i:i+2], fill="white", width=9)
    title(lay, text, 143, y, "red" if color == "red" else "white", 540+offset)
    g.alpha_composite(lay)


def fx(g, s, sec):
    for e in s.get("fx", []):
        if e[0] in ("flash", "frame"):
            GC.fx(g, {"fx": [e]}, sec)
        elif e[1] <= sec < e[2]:
            if e[0] == "cutin":
                cutin(g, sec, *e[1:])
            elif e[0] == "big":
                t = sec-e[1]
                y = 1260 if e[4] == "rainbow" else 1550
                title(g, e[3], 145, y-int(46*math.exp(-9*t)*math.cos(30*t)), e[4])


def teaser_draw(g, s, i):
    title(g, "本音の応援団", int(132+16*math.exp(-i/3)), 186, "sunset")
    title(g, "500人…!?", 164, 348, "sunset")
    left = s["frames"]-i
    if left <= 10:
        u = 1-left/10
        r = np.random.default_rng(i)
        lay = Image.new("RGBA", SIZE, (255, 255, 255, int(153*u*u)))
        d = ImageDraw.Draw(lay)
        for _ in range(int(10+30*u)):
            y = int(r.uniform(0, 1920))
            d.rectangle((0, y, 1080, y+int(r.uniform(2, 9))), fill=(255, 255, 255, 127))
        g.alpha_composite(lay)
        title(g, "◀◀ 3日前", 132, 990)


# 開始・終了コマ（終了は含まない）、せりふ、しっぽの先の横位置、声の高さ。
# 声の高さが0なら太鼓と合唱。負ならピンクの合唱。
LINES = {
    "o00_open": [(4, 48, "今日も残業　たのむよ", 240, 126), (48, 91, "喜んで！", 786, 177),
                 (91, 151, "帰りてぇー!!", 540, 0)],
    "o02_office": [(24, 62, "いい案ですね", 430, 124), (62, 98, "つまらーん!!", 400, 0),
                   (100, 137, "勉強になります", 626, 219), (137, 181, "早く終われー!!", 672, -1)],
    "o03_izakaya": [(27, 77, "いやあ 楽しいですね", 708, 155), (115, 181, "帰って寝たいー!!", 540, 0)],
    "o04_home": [(24, 61, "おいしいよ", 736, 148), (61, 101, "しょっぱいー!!", 778, 0),
                 (101, 151, "ちゃんと言えー!!", 268, -1)],
    "o05_diet": [(23, 73, "国民のために がんばります", 540, 127), (115, 181, "選挙のためだー!!", 540, 0)],
    "o07_space": [(122, 211, "地球こわいー!!", 725, -1)],
    "o08_honne": [(21, 61, "今日は 定時で帰ります！", 540, 164),
                  (78, 109, "休みたいです！", 236, 141), (119, 151, "私も帰ります！", 844, 227)],
    "o09_home": [(31, 109, "今日の夕飯　うまいな", 744, 157)],
}


@lru_cache(maxsize=40)
def speech(line, pointer, voice):
    """縦画面に合わせて、通常の会話と叫びを別の形にする。"""
    ink = (39, 18, 32)
    tile = Image.new("RGBA", (1080, 340))
    d = ImageDraw.Draw(tile)
    loud = voice <= 0
    size = 121 if loud else 88
    while rf(size, "ExtraBold").getlength(line) > (767 if loud else 881):
        size -= 2
    font = rf(size, "ExtraBold")
    width = font.getlength(line)
    if loud:
        bg = (255, 105, 172) if voice<0 else (255, 221, 27)
        points = []
        for j in range(48):
            a = math.tau*j/48
            k = 1 if j%2 else 0.82
            # 角を少し張り出して、行の両端も黄色の内側に残す。
            x, y = math.cos(a), math.sin(a)
            points.append((540+int(510*k*math.copysign(abs(x)**0.63, x)),
                           153+int(149*k*math.copysign(abs(y)**0.66, y))))
        for shift, color in ((9, ink), (0, bg)):
            poly = [(x, y+shift) for x,y in points]
            d.polygon(poly, fill=color)
            d.line(poly+poly[:1], fill=ink, width=9, joint="curve")
        d.text((540, 147), line, font=font, fill=ink, stroke_width=5, stroke_fill="white", anchor="mm")
    else:
        half = int(width/2+61)
        cx = min(1024-half, max(56+half, pointer))
        d.rounded_rectangle((cx-half, 51, cx+half, 243), radius=91, fill="white", outline=ink, width=10)
        x = min(cx+half-132, max(cx-half+132, pointer))
        tri = [(x-43, 233), (pointer, 301), (x+39, 233)]
        d.polygon(tri, fill="white")
        d.line(tri, fill=ink, width=10, joint="curve")
        d.text((cx, 143), line, font=font, fill=ink, anchor="mm")
    return tile


@lru_cache(maxsize=2)
def rays(phase):
    overlay = Image.new("RGBA", SIZE)
    d = ImageDraw.Draw(overlay)
    r = np.random.default_rng(60+phase)
    for a in np.linspace(0, math.tau, 145, endpoint=False):
        def pt(t, da=0):
            return (540+660*t*math.cos(a+da), 950+1010*t*math.sin(a+da))
        d.polygon([pt(1.38, -0.013), pt(r.uniform(0.57, 1.03)), pt(1.38, 0.013)],
                  fill=(255, 251, 208, int(r.uniform(69, 186))))
    return overlay


def dialogue(g, name, frame):
    for a, b, line, x, voice in LINES.get(name, ()):
        if not a <= frame < b:
            continue
        dt = frame-a
        loud = voice<=0
        if loud and dt < 13:
            g.alpha_composite(rays((dt//4)%2))
        tile = speech(line, x, voice)
        if dt < 4:
            k = (0.64, 0.9, 1.04, 1.02)[dt]
            tile = tile.resize((int(1080*k), int(340*k)), Image.LANCZOS)
        y = 659 if loud else 630
        if name=="o00_open" and loud:
            y = 1292
        elif loud and (name in ("o07_space", "o04_home", "o03_izakaya") or
                       (name=="o05_diet" and frame<=136)):
            y = 1200
        g.alpha_composite(tile, (540-tile.width//2, y-tile.height//2))


def draw(s, i, base):
    g = PC.look(base, s)
    sec = i/FPS + s.get("t0", 0)
    fx(g, s, sec)
    if s.get("kind") == "teaser":
        teaser_draw(g, s, i)
        return g
    opening = s.get("kind") == "open"
    dialogue(g, s["name"], i+1)
    if opening and sec < TL.T_RULE:
        title(g, "もしも本音を隠すと", 103, 224)
        title(g, "背中に応援団が出たら？", 88, 361, "gold")
        shadow_text(g, (540, 1458), "月曜の朝　応援団が現れるまで", rf(48, "ExtraBold"), anchor="mm")
        title(g, f"{TL.T_RULE-sec:.2f}秒", 129, 1579, "gold")
        return g
    if s["name"]=="o01_rule":
        counts = ("1人", "10人", "100人", "500人")
        n = min(4, 1+max(0, (i-12)//30))
        title(g, " → ".join(counts[:n]), 83, 618, "sunset")
    Y.title_small(g, PC.WORD, PC.PRE, PC.POST)
    elapsed, speed = (sec-TL.T_RULE, 1) if opening else TL.e_of(s, i)
    Y.elapsed(g, PC.LABEL, CC.fmt_speed(speed), CC.fmt_elapsed(elapsed, speed), s.get("loc"))
    for a, b, head, sub in s.get("captions", []):
        Y.headline(g, head, [line for line in sub if line], CC.fade(sec, a, b), y=1440, size=PC.HS)
    if s.get("note"):
        Y.note(g, s["note"], CC.fade(sec, 0.3, s["frames"]/FPS+1, k=0.3))
    if s.get("card"):
        Y.card(g, s["card"], CC.fade(sec, 0, 0.66, k=0.12))
    return g


# ---------- 太鼓と掛け声 ----------
def taiko(seed):
    """打ち始めの皮の張りと、胴に残る低い音。"""
    t = np.arange(int(SR*0.72))/SR
    phase = math.tau*((82+seed%6)*t+2.7*(1-np.exp(-23*t)))
    tone = 0.78*np.sin(phase)*np.exp(-7*t) + 0.34*np.sin(phase*1.56)*np.exp(-11*t)
    puff = CC.lp(CC.noise(0.72, seed), 720)*np.exp(-26*t)
    return (tone+1.15*puff+0.25*mallet(240, 0.72))*np.minimum(1, t/0.008)


def chant(dur, seed, count=6):
    """母音の「お」に近い倍音を重ねる。声ごとに音程と息を切る位置をずらす。"""
    rng = np.random.default_rng(seed)
    t = np.arange(int(SR*dur))/SR
    out = np.zeros_like(t)
    for _ in range(count):
        pitch = rng.uniform(123, 183)*(1+0.13*np.sin(np.pi*t/dur)-0.14*(t/dur)**5)
        pitch += rng.uniform(1, 4)*np.sin(31*t+rng.uniform(0, 6.28))
        phase = math.tau*np.cumsum(pitch)/SR+rng.uniform(0, 6.28)
        voice = np.zeros_like(t)
        for k in range(1, 10):
            hz = pitch*k
            amp = 0.27/k + 0.42*np.exp(-((hz-470)/120)**2) + 0.19*np.exp(-((hz-845)/155)**2)
            voice += np.sin(phase*k)*amp
        attack = np.clip((t-rng.uniform(0, 0.06))/0.085, 0, 1)
        release = np.clip((dur-t-rng.uniform(0, 0.08))/0.22, 0, 1)
        out += voice*attack*release
    return out*(0.77/max(0.1, np.abs(out).max()))


def mix(buf, sound, sec, volume=1):
    start = round(sec*SR)
    lo, hi = max(start, 0), min(len(buf), start+len(sound))
    if hi > lo:
        buf[lo:hi] += sound[lo-start:hi-start]*volume


def _build_main(total):
    main = CC.ambience(total)
    origin = TL.start_of("o00_open")
    def put(x, sec, gain=1):
        mix(main, x, offset+sec, gain)

    def talk(f, pitch, dur=0.94):
        t = (f-1)/FPS
        put(soft_pop(pitch*4), t, 0.6)
        put(CC.lp(UC.mumble(dur, f, pitch), 2000), t+0.09, 0.64)

    for index, shot in enumerate(TL.SHOTS):
        if shot.get("kind") == "teaser":
            continue
        name, length = shot["name"], shot["frames"]/FPS
        offset = TL.start_of(name)-origin
        if shot.get("card"):
            mix(main, CC.whoosh(0.64, index), offset-0.15, 0.46)
        for start, *_ in shot.get("captions", []):
            put(soft_pop(690), start, 0.4)
        for kind, start, *_ in shot.get("fx", []):
            if kind == "cutin":
                put(CC.whoosh(0.43, index+61), start-0.06, 0.75)
                put(soft_pop(870), start+0.12, 0.55)
        if name in ("o00_open", "o01_rule", "o02_office", "o03_izakaya", "o05_diet", "o06_city"):
            put(SC.murmur(length, 200+index), 0, 0.63)
        for a, b, _, _, voice in LINES.get(name, ()):
            t = (a-1)/FPS
            if voice>0:
                talk(a, voice, min(1.28, (b-a)/FPS-0.13))
            else:
                put(taiko(a), t, 0.74)
                put(taiko(a+2), t+8/FPS, 0.61)
                put(chant(min(1.69, (b-a)/FPS-0.12), a+index, 13 if name=="o05_diet" else 5), t+0.09, 0.75)
        if name=="o00_open":
            put(chime([523, 659, 784]), 0, 0.42)
            put(GC.arpeggio([523, 659, 784, 659, 587, 698, 880, 698, 784, 988], 0.25), 0, 0.69)
            put(CC.sparkle(22), TL.T_RULE, 0.48)
        elif name=="o01_rule":
            for j in range(17):
                put(SC.step(j, hard=False), 0.15+j*0.28, 0.43)
            for j, f in enumerate((13, 31, 41, 65, 93)):
                put(soft_pop(659+j*70), (f-1)/FPS, 0.7)
                put(chant(0.63, j, 2), f/FPS, 0.35)
        elif name in ("o03_izakaya", "o05_diet"):
            start = 2.4 if name=="o05_diet" else 76/FPS
            for j in range(5):
                put(taiko(50+j), start+0.20*j, 0.46+0.06*j)
            put(chant(1.29, index, 10), start, 0.55)
            put(GC.arpeggio([392, 523, 659, 784, 1047], 0.15), start, 0.66)
        elif name=="o06_city":
            for j in range(7):
                t = 0.1+0.81*j
                put(taiko(j), t, 0.63)
                put(taiko(j+1), t+8/FPS, 0.55)
                if j%2==0:
                    put(chant(0.97, 42+j), t, 0.53)
        elif name=="o07_space":
            put(UC.drone(length), 0, 0.51)
            put(chant(2.68, 88, 16), 0.22, 0.54)
            for j, fq in enumerate((392, 523, 659, 784)):
                t = (8+13*j)/FPS
                put(CC.whoosh(1.87, 37+j), t, 0.31)
                put(mallet(fq), t, 0.59)
            put(chime([659, 988, 1319]), 3.45, 0.62)
        elif name=="o08_honne":
            put(taiko(9), 0, 0.43)
            put(taiko(10), 8/FPS, 0.36)
            for j, f in enumerate((61, 109, 151)):
                t = (f-1)/FPS
                put(soft_pop(620+95*j), t, 0.91)
                put(CC.sparkle(34+j, 0.93), t, 0.42)
                put(chime([523, 659, 784, 1047][j:], 1.32), t, 0.59)
        elif name=="o09_home":
            # 夕食の返事を待つ間は、太鼓も掛け声もなし。
            put(chime([523, 659], 1.3), 2.82, 0.43)
            put(GC.arpeggio([784, 659, 523], 0.25), 4.83, 0.72)
        elif name=="s99_end":
            put(chime([392, 523, 659, 784], 2.3), 0.18, 0.64)
    return main


def build_audio(total):
    duration = TEASER["frames"]/FPS
    pre = np.zeros(round(duration*SR))
    mix(pre, GC.arpeggio([523, 659, 784, 1047], 0.07), 0, 0.59)
    mix(pre, SC.murmur(duration, 19), 0, 0.79)
    mix(pre, chant(1.16, 115, 12), 0, 0.72)
    for i in (0, 8, 24):
        mix(pre, taiko(i), i/FPS, 0.65)
    mix(pre, GC.rise(10/FPS, 1590, 240, 0.24), duration-10/FPS)
    mix(pre, CC.whoosh(0.36, 71)[::-1], duration-0.36, 0.71)
    fade = np.linspace(0, 1, SR//50)
    pre[-len(fade):] *= fade[::-1]
    audio = np.concatenate([pre, _build_main(total-duration)])
    audio[:len(fade)] *= fade
    audio[-len(fade):] *= fade[::-1]
    return audio*(0.8/max(1e-6, np.abs(audio).max()))



# ---------- ザーザー（雑音）をなくす ＋ ドパ感のある効果音 ----------
# 雑音（noise）で作っていた音を、音程のあるやわらかい音に置きかえる。
def _quiet(dur, seed=0):
    return np.zeros(int(dur * SR))


def _soft_crowd(dur, seed=23):
    """ざわめき：ことばにならない話し声を、低めに小さく重ねる（雑音は使わない）。"""
    n = int(dur * SR)
    out = np.zeros(n)
    for k in range(4):
        v = UC.mumble(dur, seed * 7 + k, 120 + 35 * k)[:n]
        out[: len(v)] += v
    tt = np.arange(n) / SR
    return CC.lp(out, 1100) * np.minimum(1, tt / 0.4) * np.clip((dur - tt) / 0.4, 0, 1) * 0.22


def _soft_whoosh(dur=0.8, seed=2):
    tt = np.arange(int(dur * SR)) / SR
    f = 880 - 520 * (tt / dur)
    return 0.12 * np.sin(math.tau * np.cumsum(f) / SR) * np.sin(np.pi * tt / dur) ** 2


def _soft_step(seed=0, hard=True):
    return mallet(196 + 20 * (seed % 3), 0.12) * 0.5


CC.ambience = _quiet
SC.murmur = _soft_crowd
CC.whoosh = _soft_whoosh
SC.step = _soft_step


def taiko(seed):
    """大太鼓「ドン」（低い音だけ。皮の雑音はまぜない）。"""
    t = np.arange(int(SR*0.72))/SR
    phase = math.tau*((82+seed%6)*t+2.7*(1-np.exp(-23*t)))
    tone = 0.78*np.sin(phase)*np.exp(-7*t) + 0.34*np.sin(phase*1.56)*np.exp(-11*t)
    return (tone+0.25*mallet(240, 0.72))*np.minimum(1, t/0.008)


def dopa_hit(big=1.0):
    """ドパッ：キラキラ上がる音の粒 ＋ 明るい和音 ＋ キラーン ＋ やわらかい「ドン」。"""
    out = np.zeros(int(2.2 * SR))
    mix(out, GC.arpeggio([523, 659, 784, 1047, 1319, 1568, 2093], 0.035, 0.45), 0)
    mix(out, chime([1047, 1319, 1568, 2093], 2.0), 0.18, 0.55 * big)
    mix(out, GC.kiran(1.4), 0.08, 0.7)
    mix(out, CC.sparkle(7, 1.6), 0.1, 0.5)
    t = np.arange(int(0.6 * SR)) / SR
    mix(out, 0.5 * np.sin(math.tau * (70 + 40 * np.exp(-12 * t)) * t) * np.exp(-6 * t) * big, 0)
    return out


def coin():
    """チャリーン（高い2音）。"""
    out = np.zeros(int(0.7 * SR))
    mix(out, mallet(1976, 0.5), 0, 0.5)
    mix(out, mallet(2637, 0.6), 0.07, 0.55)
    return out


def level_up():
    """ピロリン↑（上がる3音）。"""
    return GC.arpeggio([784, 988, 1319], 0.06, 0.45)


_build_plain = _build_main


def _build_main(total):
    main = _build_plain(total)
    origin = TL.start_of("o00_open")
    for shot in TL.SHOTS:
        if shot.get("kind") in ("teaser", "end"):
            continue
        name = shot["name"]
        off = TL.start_of(name) - origin
        for start, *_ in shot.get("captions", []):          # 字幕が出るたび：チャリーン
            mix(main, coin(), off + start, 0.55)
        for kind, start, *_ in shot.get("fx", []):
            if kind == "big":                                # 大きな文字：ドパッ（いちばん強く）
                mix(main, dopa_hit(1.0), off + start - 0.03, 0.95)
            elif kind == "cutin":                            # カットイン：上がる音＋ドパッ
                mix(main, GC.rise(0.35, 500, 1500, 0.2), off + start - 0.2, 0.7)
                mix(main, dopa_hit(0.6), off + start + 0.1, 0.7)
            elif kind == "flash":
                mix(main, GC.kiran(1.0), off + start, 0.5)
        for a, b, _, _, voice in LINES.get(name, ()):
            if voice <= 0:                                   # 応援団が叫ぶたび：ピロリン↑＋キラキラ
                mix(main, level_up(), off + (a - 1) / FPS, 0.7)
                mix(main, CC.sparkle(a % 50, 1.0), off + (a - 1) / FPS + 0.1, 0.45)
        if name == "o08_honne":                              # 応援団が消える：ドパッが3回
            for f in (61, 109, 151):
                mix(main, dopa_hit(0.7), off + (f - 1) / FPS, 0.75)
    return main

@lru_cache(maxsize=4)
def read_frame(path):
    with Image.open(path) as im:
        return im.convert("RGB")


def frames(root, shot):
    """チラ見せでは同じ元コマに別の字幕を付ける。間引いたコマは前後から補う。"""
    folder = Path(root) / shot.get("src", shot["name"])
    numbers = sorted(int(p.stem[2:]) for p in folder.glob("f_[0-9][0-9][0-9][0-9].png"))
    if not numbers:
        raise FileNotFoundError(f"{folder} にコマがありません")
    def load(n):
        return read_frame(folder / f"f_{n:04d}.png")
    first = shot.get("src_from", 1)
    for f in range(first, first+shot["frames"]):
        j = bisect_left(numbers, f)
        if j == len(numbers):
            yield load(numbers[-1])
        elif j == 0 or f == numbers[j]:
            yield load(numbers[j])
        else:
            a, b = numbers[j-1], numbers[j]
            yield Image.blend(load(a), load(b), (f-a)/(b-a))


def pictures(root):
    for shot in TL.SHOTS:
        if shot.get("kind") == "end":
            base = PC.look(last_img, last_shot)
            for i in range(shot["frames"]):
                g = base.copy()
                g.alpha_composite(Image.new("RGBA", SIZE, (8, 8, 10, int(150*min(1, i/12)))))
                if i >= 6:
                    GC.end_card(g)
                yield g
        else:
            for i, img in enumerate(frames(root, shot)):
                yield draw(shot, i, img)
                last_img, last_shot = img, shot
        print("合成", shot["name"], flush=True)


def encode(root, out, bgm=None):
    total = TL.total_frames()/FPS
    # 音は先に作っておき、映像は1コマずつ ffmpeg へ渡す。
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "効果音.wav")
        with wave.open(wav, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((build_audio(total)*32767).astype("<i2").tobytes())
        cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{Y.W}x{Y.H}", "-r", str(FPS), "-i", "-", "-i", wav]
        audio = "[1:a]"
        if bgm:
            cmd += ["-stream_loop", "-1", "-i", bgm]
            volume = float(os.environ.get("BGM_VOL", "0.3"))
            audio = (f"[2:a]volume={volume},atrim=0:{total},afade=t=out:st={max(0,total-2.5)}:d=2.5[b];"
                     "[1:a][b]amix=inputs=2:duration=first:normalize=0[m];[m]")
        cmd += ["-filter_complex", audio+"loudnorm=I=-14:TP=-1.5[a]", "-map", "0:v", "-map", "[a]",
                "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-t", str(total), "-movflags", "+faststart", out]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
            for g in pictures(root):
                enc.stdin.write(g.convert("RGB").tobytes())
            enc.stdin.close()
            if enc.wait():
                raise subprocess.CalledProcessError(enc.returncode, cmd)
    print("完成", out, f"{total:.2f}秒")


if __name__ == "__main__":
    encode(*sys.argv[1:])
