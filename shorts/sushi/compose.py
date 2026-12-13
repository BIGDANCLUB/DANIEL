"""もしも定時になると、回転寿司のレーンで帰宅したら？　字幕・演出・音の合成。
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
PC.WORD, PC.PRE, PC.POST = "回転寿司", "もしも定時に", "のレーンで帰宅したら？"
PC.EXPO = {"s01_rule": 1.08, "s02_city": 1.12, "t00_teaser": 1.12, "s04_diet": 1.12,
           "s05_jam": 1.1, "s06_space": 1.1, "s07_home": 1.09}
PC.FC.GRADE.update(sat=0.94, vib=0.56, gam=1.23)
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
    if color == "scarlet":
        # 赤い文字に白いふちを足して、ビルの窓の上でも読めるようにする。
        d = ImageDraw.Draw(tile)
        for stroke, edge in [(size//7, "#570e16"), (size//13, "white")]:
            d.text(xy, text, font=font, fill="#ed1521", anchor="mm", stroke_width=stroke, stroke_fill=edge)
    else:
        GC.fill_text(tile, xy, text, font, color, 0, stroke=max(7, size//11))
    return tile


def title(g, text, size, y, color="white", x=540):
    tile = lettering(text, size, color)
    g.alpha_composite(tile, (x-540, y-tile.height//2))


def cutin(g, t, a, b, text, color):
    # 顔と見出しの間に帯を通す。
    offset = int(1250*(max(0, 1-(t-a)/0.15)**2 - max(0, 1-(b-t)/0.15)**2))
    y = 1203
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
                title(g, e[3], 150, 1530-int(46*math.exp(-9*t)*math.cos(30*t)), "scarlet")


def teaser_draw(g, s, i):
    title(g, "課長が", int(143+23*math.exp(-i/3)), 207)
    title(g, "寿司皿で帰宅…!?", 126, 382, "scarlet")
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
        title(g, "◀◀ 5分前", 132, 1510)


# コマは1から数え、終わりを含まない。横位置はしっぽの先、縦位置はせりふの中心。
LINES = {
    "s03_plates": [(113, 171, "部長、金の皿だ…", 690, 612, 198)],
    "s04_diet": [(24, 61, "特別な お皿です", 531, 611, 125),
                 (99, 148, "ずるい！", 333, 820, 163)],
    "s07_home": [(39, 116, "あっ お父さん 取りそこねた", 206, 612, 230),
                 (121, 177, "もう一周ね", 153, 627, 214)],
}


@lru_cache(None)
def speech(line, x):
    font = rf(86, "ExtraBold")
    while font.getlength(line)>878:
        font = rf(font.size-2, "ExtraBold")
    half = round(font.getlength(line)/2)+54
    cx = max(half+47, min(1033-half, x))
    tail = max(cx-half+102, min(cx+half-102, x))
    tile = Image.new("RGBA", (1080, 264))
    d = ImageDraw.Draw(tile)
    ink = (45, 15, 22)
    d.rounded_rectangle((cx-half, 8, cx+half, 185), 86, fill="white", outline=ink, width=9)
    triangle = [(tail-39, 176), (x, 245), (tail+37, 176)]
    d.polygon(triangle, "white")
    d.line(triangle, fill=ink, width=9, joint="curve")
    d.text((cx, 94), line, font=font, fill=ink, anchor="mm")
    return tile


def wind(g, frame):
    """目と口は空けて、左右の端を風が抜ける。チラ見せも元コマと同じ位置。"""
    r = np.random.default_rng(57)
    lay = Image.new("RGBA", SIZE)
    d = ImageDraw.Draw(lay)
    for j in range(56):
        y = int(r.uniform(398, 1570))
        length = int(r.uniform(97, 405))
        x = int((r.uniform(0, 1640)-frame*r.uniform(116, 221))%1640)-460
        if 542<y<1310 and x<790 and x+length>295:
            continue
        h = int(r.uniform(2, 8))
        dy = int(length*0.11)
        d.polygon([(x, y), (x+length, y+dy-h), (x+length, y+dy+h)], (240, 251, 255, 104+(j%4)*26))
    g.alpha_composite(lay)


def draw(s, i, base):
    g = PC.look(base, s)
    name = s["name"]
    sec = i/FPS+s.get("t0", 0)
    if s.get("src", name) == "s02_city":
        wind(g, s.get("src_from", 1)+i)
    fx(g, s, sec)
    if s.get("kind") == "teaser":
        teaser_draw(g, s, i)
        return g
    opening = s.get("kind") == "open"
    if opening and sec<TL.T_RULE:
        title(g, "もしも定時になると", 100, 166)
        title(g, "回転寿司のレーンで帰宅したら？", 90, 303, "scarlet")
        # 時計の寄りでは時刻の札を残す。
        y = 1690 if i<29 else 1566
        title(g, "定時まで", 60, y-126)
        title(g, f"{TL.T_RULE-sec:.2f}秒", 131, y, "gold")
        return g
    Y.title_small(g, PC.WORD, PC.PRE, PC.POST)
    elapsed, speed = (sec-TL.T_RULE, 1) if opening else TL.e_of(s, i)
    loc = "東京・会社（夕方6時）" if opening else s.get("loc")
    Y.elapsed(g, PC.LABEL, CC.fmt_speed(speed), CC.fmt_elapsed(elapsed, speed), loc)
    for a, b, line, x, y, _ in LINES.get(name, ()):
        if a<=i+1<b:
            tile = speech(line, x)
            dt = i+1-a
            if dt<4:
                k = (0.61, 0.86, 1.04, 1.02)[dt]
                tile = tile.resize((round(1080*k), round(264*k)), Image.LANCZOS)
            g.alpha_composite(tile, (540-tile.width//2, y-round(0.36*tile.height)))
    # 皿の正面の値札を残す。
    headline_y = 1530 if name=="s03_plates" else 1450
    for a, b, head, sub in s.get("captions", []):
        Y.headline(g, head, [line for line in sub if line], CC.fade(sec, a, b), y=headline_y, size=PC.HS)
    if s.get("note"):
        Y.note(g, s["note"], CC.fade(sec, 0.3, s["frames"]/FPS+1, k=0.3))
    if s.get("card"):
        Y.card(g, s["card"], CC.fade(sec, 0, 0.67, k=0.12))
    return g


def mix(buf, sound, sec, volume=1):
    start = round(sec*SR)
    lo, hi = max(start, 0), min(len(buf), start+len(sound))
    if hi>lo:
        buf[lo:hi] += sound[lo-start:hi-start]*volume


def rollers(duration, period, seed):
    """継ぎ目のゴトゴト。低い木の音を強弱一組にして、余韻を短くする。"""
    out = np.zeros(round(duration*SR))
    t = np.arange(int(SR*0.17))/SR
    for i, at in enumerate(np.arange(0, duration-0.12, period)):
        knock = mallet(127+17*(i%3), 0.17)+CC.lp(CC.noise(0.17, seed+i), 520)
        mix(out, knock*np.exp(-21*t), at, 0.45 if i%2==0 else 0.29)
    return out


def slide(duration, seed, passing=False):
    """皿がすべる空気の音。通り過ぎるときだけ、音の高さをすっと落とす。"""
    t = np.arange(int(SR*duration))/SR
    u = t/duration
    freq = 330-153*np.tanh(7*(u-0.48)) if passing else 612+72*u
    tone = np.sin(math.tau*np.cumsum(freq)/SR)
    air = CC.lp(CC.noise(duration, seed), 920 if passing else 1850)
    return ((0.17 if passing else 0.046)*tone+0.86*air)*np.sin(np.pi*u)**(2.8 if passing else 1.3)


def doorbell():
    out = np.zeros(round(SR*1.56))
    mix(out, chime([831], 1.02), 0, 0.94)
    mix(out, chime([659], 1.18), 0.38)
    return out


def clink():
    """厚いジョッキが触れる短い音。二つの響きを少しずらし、高い音は早く消す。"""
    t = np.arange(int(SR*0.56))/SR
    ring = chime([1250, 1330], 0.56)*np.exp(-7*t)
    tap = chime([2530], 0.56)*np.exp(-45*t)
    return CC.lp(ring+0.43*tap, 3100)



# ---------- ザーザー（雑音）をなくす ----------
# 雑音（noise）で作っていた音を、すべて「音程のあるやわらかい音」に置きかえる。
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
    out = CC.lp(out, 1100) * np.minimum(1, tt / 0.4) * np.clip((dur - tt) / 0.4, 0, 1)
    return out * 0.22


def _soft_whoosh(dur=0.8, seed=2):
    """場面の切りかえ：高い音からすっと下がる、やわらかい音。"""
    tt = np.arange(int(dur * SR)) / SR
    f = 880 - 520 * (tt / dur)
    return 0.12 * np.sin(math.tau * np.cumsum(f) / SR) * np.sin(np.pi * tt / dur) ** 2


CC.ambience = _quiet
SC.murmur = _soft_crowd
CC.whoosh = _soft_whoosh


def rollers(duration, period, seed):
    """継ぎ目のゴトゴト（木の音だけ。雑音はまぜない）。"""
    out = np.zeros(round(duration*SR))
    t = np.arange(int(SR*0.17))/SR
    for i, at in enumerate(np.arange(0, duration-0.12, period)):
        knock = mallet(127+17*(i%3), 0.17)
        mix(out, knock*np.exp(-21*t), at, 0.45 if i%2==0 else 0.29)
    return out


def slide(duration, seed, passing=False):
    """皿がすべる・通りすぎる音（やわらかい音程だけ。雑音はまぜない）。"""
    t = np.arange(int(SR*duration))/SR
    u = t/duration
    freq = 330-153*np.tanh(7*(u-0.48)) if passing else 612+72*u
    tone = np.sin(math.tau*np.cumsum(freq)/SR)
    return (0.22 if passing else 0.06)*tone*np.sin(np.pi*u)**(2.8 if passing else 1.3)

def _build_main(total):
    main = CC.ambience(total)
    origin = TL.start_of("s00_open")

    def put(sound, sec, gain=1):
        mix(main, sound, offset+sec, gain)

    def pass_by(frame, gain, duration=0.49):
        put(slide(duration, frame, True), (frame-1)/FPS-duration/2, gain)

    for j, shot in enumerate(TL.SHOTS):
        if shot.get("kind")=="teaser":
            continue
        name, length = shot["name"], shot["frames"]/FPS
        offset = TL.start_of(name)-origin
        if shot.get("card"):
            put(CC.whoosh(0.59, j), -0.13, 0.42)
        for start, *_ in shot.get("captions", []):
            put(soft_pop(690), start, 0.41)
        for kind, start, *_ in shot.get("fx", []):
            if kind in ("cutin", "big"):
                put(slide(0.31, 79+j), start-0.06, 0.52)
                put(soft_pop(817), start+0.07, 0.46)
        if name in ("s00_open", "s01_rule", "s02_city", "s03_plates", "s04_diet", "s05_jam"):
            put(SC.murmur(length, 202+j), 0, 0.66)
        for a, b, _, _, _, pitch in LINES.get(name, ()):
            t = (a-1)/FPS
            put(soft_pop(pitch*4), t, 0.53)
            put(CC.lp(UC.mumble(min(1.54, (b-a)/FPS-0.16), a, pitch), 1840), t+0.09, 0.63)
        if name=="s00_open":
            put(chime([523, 659, 784]), 0, 0.44)
            put(GC.arpeggio([523, 659, 784, 659, 587, 698, 880, 698, 784, 988, 1047], 0.25), 0, 0.72)
            for k in range(3):
                put(mallet(395+45*k, 0.23), k, 0.35)
            put(doorbell(), TL.T_RULE, 0.84)
            put(slide(0.31, 23), TL.T_RULE, 0.67)
            put(rollers(2, 0.14, 33), TL.T_RULE, 0.69)
            for f in (122, 133, 144):
                pass_by(f, 0.66)
        elif name=="s01_rule":
            put(rollers(length, 0.18, 20), 0, 0.51)
            for k, pitch in enumerate((523, 659, 784, 988, 1047, 784)):
                put(mallet(pitch), 0.26+k*0.74, 0.43)
                put(slide(0.73, k), k*0.74, 0.41)
        elif name=="s02_city":
            put(rollers(length, 0.105, 36), 0, 0.5)
            for f in (6, 20, 33, 45, 60, 79, 94, 107, 128, 141, 156, 172):
                pass_by(f, 0.72 if f<61 or f>105 else 0.42)
            put(slide(1.7, 104), 1.91, 0.25)
        elif name=="s03_plates":
            put(slide(0.96, 14), 0, 0.56)
            put(CC.sparkle(35), 1.02, 0.47)
            put(chime([659, 988, 1319]), 1.06, 0.51)
            put(GC.arpeggio([523, 392, 330], 0.21), 62/FPS, 0.72)
            put(SC.murmur(2.3, 285), 3.63, 0.95)
            put(slide(0.91, 25), 4.97, 0.41)
        elif name=="s04_diet":
            put(rollers(length, 0.22, 52), 0, 0.55)
            put(chime([659, 784, 988]), 0.77, 0.49)
            for f in range(69, 149, 13):
                pass_by(f, 0.66)
        elif name=="s05_jam":
            put(rollers(length, 0.19, 7), 0, 0.52)
            for k in range(1, 28):
                t = (18+5*k)/FPS
                put(mallet(310+21*k, 0.28), t, 0.41)
                put(soft_pop(450+12*k), t, 0.33)
            put(GC.arpeggio([784, 698, 784, 659], 0.17), 5.16, 0.73)
        elif name=="s05b_izakaya":
            put(rollers(length, 0.16, 88), 0, 0.51)
            room = SC.murmur(length, 518)
            t = np.arange(len(room))/SR
            put(room*np.interp(t, [0, 2.2, 5.8, length], [0.52, 1.12, 1.12, 0.19]), 0)
            # のれんを抜けると、大将が「へい、らっしゃい」。乾杯には二人の返事を重ねる。
            for at, dur, pitch, gain in [(1.89, 0.24, 164, 0.73), (2.17, 0.63, 140, 0.81),
                                         (4.94, 0.51, 183, 0.44), (5.02, 0.46, 237, 0.37)]:
                put(CC.lp(UC.mumble(dur, pitch, pitch), 1840), at, gain)
            for f in (78, 108, 138):
                put(slide(0.26, f), (f-1)/FPS-0.09, 0.34)
            for f, gain in [(161, 0.7), (221, 0.49)]:
                put(clink(), (f-1)/FPS, gain)
            pass_by(244, 0.43, 0.71)
        elif name=="s06_space":
            put(UC.drone(length), 0, 0.55)
            put(GC.arpeggio([262, 330, 392, 523, 659, 784, 1047], 0.31), 0.14, 0.72)
            put(slide(2.8, 36), 0, 0.37)
            put(chime([659, 784, 988, 1319]), 3.5, 0.55)
            for f in (117, 139, 158, 175, 190, 203):
                pass_by(f, 0.44, 0.66)
        elif name=="s07_home":
            put(doorbell(), 0.04)
            put(rollers(3.83, 0.173, 42), 0.1, 0.49)
            pass_by(32, 0.63, 0.77)
            put(GC.arpeggio([523, 440, 392], 0.24), 1.34, 0.73)
            put(slide(2.46, 21), 2.06, 0.23)
            put(mallet(330), 5.49, 0.48)
        elif name=="s99_end":
            put(chime([392, 523, 659, 784], 2.3), 0.18, 0.65)
    return main


def build_audio(total):
    duration = TEASER["frames"]/FPS
    pre = np.zeros(round(duration*SR))
    mix(pre, GC.arpeggio([523, 659, 784, 1047], 0.075), 0, 0.71)
    mix(pre, rollers(duration, 0.11, 16), 0, 0.56)
    mix(pre, SC.murmur(duration, 48), 0, 0.61)
    for f in (62, 79, 94):
        mix(pre, slide(0.51, f, True), (f-TEASER["src_from"])/FPS-0.21, 0.71)
    mix(pre, GC.rise(10/FPS, 1590, 240, 0.24), duration-10/FPS)
    mix(pre, CC.whoosh(0.36, 71)[::-1], duration-0.36, 0.71)
    fade = np.linspace(0, 1, SR//50)
    pre[-len(fade):] *= fade[::-1]
    audio = np.concatenate([pre, _build_main(total-duration)])
    audio[:len(fade)] *= fade
    audio[-len(fade):] *= fade[::-1]
    return audio*(0.8/max(1e-6, np.abs(audio).max()))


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
