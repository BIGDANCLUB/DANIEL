"""もしも1日だけ、会社の役職の偉い順が反対になったら？　字幕・演出・音の合成。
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
PC.WORD, PC.PRE, PC.POST = "会社の偉い順", "もしも", "が反対になったら？"
PC.EXPO = {"g05_overtime": 1.13, "g07_midnight": 1.09}
PC.FC.GRADE.update(lo=0.095, hi=0.87, gam=1.17, vib=0.64)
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
    GC.fill_text(tile, (540, tile.height//2), text, font, color, 0, stroke=max(7, size//11))
    return tile


def title(g, text, size, y, color="white", x=540):
    tile = lettering(text, size, color)
    g.alpha_composite(tile, (x-540, y-tile.height//2))


def cutin(g, t, a, b, text, color):
    # 顔と見出しの間に帯を通す。
    offset = int(1250*(max(0, 1-(t-a)/0.15)**2 - max(0, 1-(b-t)/0.15)**2))
    y = 1242 if color == "gold" else 1195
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
                if s["name"] == "g08_home":
                    x, y = 540, 1607
                else:
                    x, y = (540, 1570) if e[4]=="rainbow" else (355, 1195)
                title(g, e[3], 158, y-int(46*math.exp(-9*t)*math.cos(30*t)), e[4], x)


def teaser_draw(g, s, i):
    title(g, "社長が", int(124+22*math.exp(-i/3)), 146)
    title(g, "お茶くみ…!?", 141, 298, "gold")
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
        title(g, "◀◀ 1時間前", 124, 1570)


# 開始と終了（終了コマは含めない）、せりふ、しっぽの横位置、文字の高さ、声の高さ。
LINES = {
    "g02_tea": [(89, 134, "ぬるい！", 161, 673, 161), (138, 183, "おかわり！", 930, 680, 209)],
    "g04_copy": [(55, 124, "これ 今日中にね", 810, 646, 143)],
    "g07_midnight": [(154, 211, "…下っぱ 楽しかった", 524, 640, 120)],
    "g08_home": [(133, 176, "何時だと思ってるの！", 700, 568, 265),
                 (176, 219, "靴下 脱ぎっぱなし！", 700, 568, 288),
                 (219, 254, "ゴミ出しは？", 674, 568, 311),
                 (256, 301, "…はい", 296, 933, 135)],
}


@lru_cache(None)
def speech(line, x):
    font = rf(66 if len(line)<=5 else 86, "ExtraBold")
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


def draw(s, i, base):
    g = PC.look(base, s)
    name = s["name"]
    sec = i/FPS + s.get("t0", 0)
    fx(g, s, sec)
    if s.get("kind") == "teaser":
        teaser_draw(g, s, i)
        return g
    opening = s.get("kind") == "open"
    if opening and sec < TL.T_RULE:
        title(g, "もしも1日だけ、会社の役職の", 83, 192)
        title(g, "偉い順が反対になったら？", 92, 321, "gold")
        title(g, "月曜の朝9時まで", 56, 1519)
        title(g, f"{TL.T_RULE-sec:.2f}秒", 128, 1648, "gold")
        return g
    Y.title_small(g, PC.WORD, PC.PRE, PC.POST)
    elapsed, speed = (sec-TL.T_RULE, 1) if opening else TL.e_of(s, i)
    Y.elapsed(g, PC.LABEL, CC.fmt_speed(speed), CC.fmt_elapsed(elapsed, speed), s.get("loc"))
    if opening:
        title(g, "夜12時まで", 61, 1713)
    for a, b, line, x, y, _ in LINES.get(name, ()):
        if a<=i+1<b:
            tile = speech(line, x)
            dt = i+1-a
            k = (0.61, 0.86, 1.04, 1.02)[dt] if dt<4 else 1
            if name == "g08_home":
                k *= 0.72 if line=="…はい" else 0.78
            if k != 1:
                tile = tile.resize((round(1080*k), round(264*k)), Image.LANCZOS)
            left = round(x*(1-k)) if name=="g08_home" else 540-tile.width//2
            g.alpha_composite(tile, (left, y-round(0.36*tile.height)))
    for a, b, head, sub in s.get("captions", []):
        # オチは床の王冠と大文字の下。最後のコマまで残す。
        y = 1460
        if name == "g08_home" and b == s["frames"]/FPS:
            b += 0.2
            u = max(0, min(1, (sec-6.4)/0.35))
            y = round(1750-98*u*u*(3-2*u))
        Y.headline(g, head, [line for line in sub if line], CC.fade(sec, a, b), y=y, size=PC.HS)
    if s.get("card"):
        alpha = CC.fade(sec, 0, 0.67, k=0.12)
        if name == "g08_home" and alpha > 0:
            # 入ってくる田中さんの笑顔を隠さない。
            card = Image.new("RGBA", SIZE)
            Y.card(card, s["card"], alpha)
            g.alpha_composite(card, (0, 380))
        else:
            Y.card(g, s["card"], alpha)
    return g


def mix(buf, sound, sec, volume=1):
    start = round(sec*SR)
    lo, hi = max(start, 0), min(len(buf), start+len(sound))
    if hi > lo:
        buf[lo:hi] += sound[lo-start:hi-start]*volume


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


def _build_main(total):
    main = CC.ambience(total)
    origin = TL.start_of("g00_open")

    def put(sound, sec, gain=1):
        mix(main, sound, offset+sec, gain)

    def happy(sec):
        put(level_up(), sec, 0.68)
        put(CC.sparkle(index, 1), sec+0.1, 0.4)

    for index, shot in enumerate(TL.SHOTS):
        if shot.get("kind") == "teaser":
            continue
        name, length = shot["name"], shot["frames"]/FPS
        offset = TL.start_of(name)-origin
        if shot.get("card"):
            put(CC.whoosh(0.64, index), -0.15, 0.46)
        home = name == "g08_home"
        if not home:
            for start, *_ in shot.get("captions", []):
                put(coin(), start, 0.55)
        for kind, start, *_ in shot.get("fx", []):
            if kind == "big" and not home:
                put(dopa_hit(), start-0.03, 0.95)
            elif kind == "cutin":
                put(GC.rise(0.35, 500, 1500, 0.2), start-0.2, 0.7)
                put(dopa_hit(0.6), start+0.1, 0.7)
            elif kind == "flash":
                put(GC.kiran(1), start, 0.5)
        for a, b, line, _, _, pitch in LINES.get(name, ()):
            t = (a-1)/FPS
            dur = min(1.56, (b-a)/FPS-0.16)
            if home and line == "…はい":
                put(CC.lp(UC.mumble(0.33, a, pitch), 1300), t+0.08, 0.43)
            elif home:
                # 長めの声を1.45倍速で読ませる。音程は再生後に指定の高さになる。
                speed = 1.45
                voice = UC.mumble(dur*speed, a, pitch/speed)
                fast = np.interp(np.arange(int(dur*SR))*speed, np.arange(len(voice)), voice)
                put(CC.lp(fast, 1800), t+0.065, 0.62)
            else:
                put(soft_pop(pitch*4), t, 0.53)
                put(CC.lp(UC.mumble(dur, a, pitch), 1900), t+0.09, 0.63)
        if name in ("g00_open", "g01_pyramid", "g02_tea", "g03_meeting", "g06_diet"):
            put(SC.murmur(length, index+50), 0, 0.62)
        if name == "g00_open":
            put(chime([523, 659, 784]), 0, 0.43)
            put(GC.arpeggio([523, 659, 784, 659, 587, 698, 880, 698, 784, 988], 0.25), 0, 0.69)
            put(GC.rise(0.53, 310, 950, 0.18), TL.T_RULE-0.53)
            for j in range(2):
                put(soft_pop(570+210*j), TL.T_RULE+(5*j+4)/FPS, 0.61)
            happy(TL.T_RULE+0.46)
        elif name == "g01_pyramid":
            put(GC.arpeggio([1047, 784, 659, 523, 392, 330, 262], 0.41), 0.67, 0.66)
            for i in range(13):
                put(mallet(169+23*(i%2), 0.18), 3.84+i*0.14, 0.49)
        elif name == "g02_tea":
            for i in range(29):
                put(SC.step(i), (7*i+3)/FPS, 0.53)
                if i%3==0:
                    put(chime([1300, 1710], 0.32), (7*i+6)/FPS, 0.29)
            put(GC.arpeggio([784, 523, 392], 0.19), 6.04, 0.57)
        elif name == "g03_meeting":
            for i in range(3):
                put(soft_pop(560+100*i), (67+5*i)/FPS, 0.61)
            happy(3.45)
            put(GC.arpeggio([523, 392, 262], 0.22), 4.4, 0.58)
        elif name == "g04_copy":
            for i in range(20):
                put(mallet(286, 0.18), i/3, 0.41)
                put(mallet(445, 0.12), i/3+0.08, 0.24)
            for i in range(12):
                put(soft_pop(510+32*i), (19+i*15)/FPS, 0.38)
        elif name == "g05_overtime":
            put(SC.murmur(2.79, 61), 0, 0.69)
            happy(0.64)
            for i in range(15):
                put(SC.step(i), 0.56+i*0.15, 0.54)
            # 熱気が引いてからは、あかりのスイッチと小さな時計の音。
            put(GC.clunk(), 3, 0.55)
            for i in range(5):
                put(mallet(490-85*(i%2), 0.14), 3.43+0.5*i, 0.28)
        elif name == "g06_diet":
            put(GC.arpeggio([392, 523, 659, 784], 0.18), 0.75, 0.62)
            put(chime([1230, 1750], 0.64), 2.35, 0.47)
            for j in range(12):
                put(soft_pop(622+22*j), 3.1+0.1*j, 0.29)
            happy(4.79)
        elif name == "g07_midnight":
            for j in range(4):
                put(mallet(509-85*(j%2), 0.16), j, 0.45)
            put(chime([330, 494, 659, 988], 2.48), 4, 0.86)
            put(CC.sparkle(22, 1.38), 4, 0.64)
            put(soft_pop(784), 4.19, 0.49)
        elif name == "g08_home":
            put(chime([523, 659, 784], 1.28), 0.17, 0.35)
            for j in range(1, 10):
                put(SC.step(j), 8*j/FPS, 0.4)
            put(mallet(988), 2.4, 0.32)
            # 王冠が床で跳ねてコロン。縮むたび、しゅるると音が下がる。
            put(mallet(1047), 156/FPS, 0.56)
            put(mallet(659), 164/FPS, 0.48)
            for start, dur in [(4.51, 0.64), (5.87, 0.67), (7.29, 0.72)]:
                put(CC.whoosh(dur), start, 1.05)
            put(mallet(247, 0.32), 194/FPS, 0.37)
    return main


def build_audio(total):
    duration = TEASER["frames"]/FPS
    pre = np.zeros(round(duration*SR))
    mix(pre, dopa_hit(0.68), 0, 0.78)
    mix(pre, SC.murmur(duration, 19), 0, 0.61)
    for i in range(3):
        mix(pre, chime([1200, 1710], 0.3), 0.31+i*0.28, 0.46)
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
        for i, img in enumerate(frames(root, shot)):
            yield draw(shot, i, img)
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
