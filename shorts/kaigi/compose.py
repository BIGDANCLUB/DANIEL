"""もしも会議でしゃべる人が、聞く人に1秒10円払ったら？　字幕・演出・音の合成。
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
PC.WORD, PC.PRE, PC.POST = "1秒10円", "もしも会議でしゃべると", "払ったら？"
PC.EXPO = {"k04_nomikai": 1.12, "k07_home": 1.13}
PC.FC.GRADE.update(lo=0.07, hi=0.9, gam=1.1, sat=0.91, vib=0.56)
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
                y = {"k00_open": 1530, "k05_diet": 1230, "k07_home": 1445}[s["name"]]
                title(g, e[3], 158, y-int(46*math.exp(-9*t)*math.cos(30*t)), e[4])


def teaser_draw(g, s, i):
    title(g, "社長の口から", int(122+22*math.exp(-i/3)), 133)
    title(g, "金貨…!?", 148, 286, "gold")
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
        title(g, "◀◀ 1日前", 124, 1570)


# 開始、終了（終了コマは含まない）、せりふ、しっぽの横位置、中心の高さ、声の高さ。
LINES = {
    "k00_open": [(51, 91, "えー、それでは…", 545, 459, 151)],
    "k01_short": [(11, 33, "以上！", 345, 613, 172)],
    "k04_nomikai": [(48, 121, "その話 もう一回！", 785, 622, 208)],
    "k07_home": [(133, 200, "お父さん、昔の自慢話\nもっと聞かせて！", 827, 618, 294)],
}


@lru_cache(None)
def speech(line, x):
    lines = line.splitlines()
    font = rf(71 if len(lines)>1 else 83, "ExtraBold")
    half = round(max(font.getlength(t) for t in lines)/2)+53
    cx = max(half+44, min(1036-half, x))
    if line == "以上！":
        cx = 242
    tail = max(cx-half+78, min(cx+half-78, x))
    h = 90+len(lines)*78
    tile = Image.new("RGBA", (1080, h+68))
    d = ImageDraw.Draw(tile)
    ink = (45, 15, 22)
    d.rounded_rectangle((cx-half, 5, cx+half, h-5), 76, fill="white", outline=ink, width=9)
    tri = [(tail-41, h-15), (x, h+54), (tail+38, h-15)]
    d.polygon(tri, "white")
    d.line(tri, fill=ink, width=9, joint="curve")
    for j, text in enumerate(lines):
        d.text((cx, h//2+80*(j-(len(lines)-1)/2)-4), text, font=font, fill=ink, anchor="mm")
    return tile


def draw(s, i, base):
    g = PC.look(base, s)
    sec = i/FPS+s.get("t0", 0)
    name = s["name"]
    fx(g, s, sec)
    if s.get("kind") == "teaser":
        teaser_draw(g, s, i)
        return g
    for a, b, line, x, y, _ in LINES.get(name, ()):
        if a<=i+1<b:
            tile = speech(line, x)
            dt = i+1-a
            k = (0.66, 0.87, 1.03, 1.01)[dt] if dt<4 else 1
            if k != 1:
                tile = tile.resize((round(1080*k), round(tile.height*k)), Image.LANCZOS)
            g.alpha_composite(tile, (round(x*(1-k)), y-round((tile.height-68*k)/2)))
    opening = s.get("kind") == "open"
    if opening and sec < TL.T_RULE:
        title(g, "もしも会議でしゃべる人が", 88, 155)
        title(g, "聞く人に1秒10円払ったら？", 90, 286, "gold")
        title(g, "月曜の朝9時まで", 57, 1478)
        title(g, f"{TL.T_RULE-sec:.2f}秒", 131, 1610, "gold")
        return g
    # 部長に寄る場面ではホワイトボードの字の上に時計を収める。
    top = Image.new("RGBA", (Y.W, 520)) if name=="k01_short" else g
    Y.title_small(top, PC.WORD, PC.PRE, PC.POST)
    elapsed, speed = (sec-TL.T_RULE, 1) if opening else TL.e_of(s, i)
    Y.elapsed(top, PC.LABEL, CC.fmt_speed(speed), CC.fmt_elapsed(elapsed, speed), s.get("loc"))
    if top is not g:
        g.alpha_composite(top, (0, -117))
    if opening:
        title(g, "聞く人 1人につき", 63, 1360)
    for a, b, head, sub in s.get("captions", []):
        y = 1570 if name=="k03_sleep" else 1470
        if name=="k07_home" and b==s["frames"]/FPS:
            y = round(1630-123*max(0, min(1, (sec-6.4)/0.42)))
            b += 0.2
        Y.headline(g, head, [line for line in sub if line], CC.fade(sec, a, b), y=y, size=PC.HS)
    if s.get("card"):
        # 章の札は顔より下に置く。
        alpha = CC.fade(sec, 0, 0.67, k=0.12)
        if alpha:
            layer = Image.new("RGBA", SIZE)
            Y.card(layer, s["card"], alpha)
            g.alpha_composite(layer, (0, 468))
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
    origin = TL.start_of("k00_open")

    def put(sound, sec, gain=1):
        mix(main, sound, offset+sec, gain)

    def happy(t):
        put(level_up(), t, 0.69)
        put(CC.sparkle(index, 1), t+0.1, 0.42)

    def shower(start, stop, gap):
        # 硬貨同士の当たる二拍。高い音と低い音を交互に鳴らす。
        for i, t in enumerate(np.arange(start, stop, gap)):
            fq = (1319, 1976, 1568, 2349, 1760)[i%5]
            put(mallet(fq, 0.19), t, 0.27)
            put(mallet(fq*1.5, 0.13), t+0.044, 0.14)

    for index, shot in enumerate(TL.SHOTS):
        if shot.get("kind") == "teaser":
            continue
        name, length = shot["name"], shot["frames"]/FPS
        offset = TL.start_of(name)-origin
        if shot.get("card"):
            put(CC.whoosh(0.64, index), -0.15, 0.46)
        for start, *_ in shot.get("captions", []):
            put(coin(), start, 0.55)
        for kind, start, *_ in shot.get("fx", []):
            if kind == "big":
                put(dopa_hit(), start-0.03, 0.95)
            elif kind == "cutin":
                put(GC.rise(0.35, 500, 1500, 0.2), start-0.2, 0.7)
                put(dopa_hit(0.6), start+0.1, 0.7)
            elif kind == "flash":
                put(GC.kiran(1), start, 0.5)
        for a, b, _, _, _, pitch in LINES.get(name, ()):
            t = (a-1)/FPS
            dur = min(1.46, (b-a)/FPS-0.2)
            put(soft_pop(pitch*4), t, 0.53)
            put(CC.lp(UC.mumble(dur, a, pitch), 1900), t+0.09, 0.61)
        if name in ("k02_ceo", "k04_nomikai", "k05_diet"):
            put(SC.murmur(length, index+50), 0, 0.62)
            put(CC.lp(UC.mumble(length-0.4, index, 133), 1600), 0.11, 0.33)
        if name=="k00_open":
            put(chime([523, 659, 784]), 0, 0.43)
            for i, fq in enumerate((523, 659, 784)):
                put(mallet(fq), i, 0.72)
            put(GC.rise(0.53, 310, 950, 0.18), TL.T_RULE-0.53)
            shower(TL.T_RULE, 4.79, 0.11)
            happy(3.85)
        elif name=="k01_short":
            shower(0.4, 1.15, 0.16)
            put(soft_pop(354), 1.06)
            for i in range(16):
                put(SC.step(i), 1.38+i*0.15, 0.61-0.029*i)
            happy(2.67)
        elif name=="k02_ceo":
            shower(0.15, 6.93, 0.112)
            happy(4.58)
            put(GC.arpeggio([523, 392, 262], 0.21), 5.88, 0.55)
        elif name=="k03_sleep":
            put(CC.lp(UC.mumble(2.16, 51, 139), 1400), 0.16, 0.33)
            for i in range(3):
                put(CC.whoosh(1.1), 0.57+1.77*i, 0.66)
                put(soft_pop(460), 1.7+1.77*i, 0.51)
            shower(0.81, 5.84, 0.2)
            happy(4.64)
        elif name=="k04_nomikai":
            put(chime([1320, 1760], 0.71), 0.29, 0.57)
            shower(0.15, 5.73, 0.22)
            happy(2.76)
            put(GC.arpeggio([494, 392, 262], 0.14), 4.27, 0.63)
        elif name=="k05_diet":
            shower(0.26, 6.9, 0.104)
            put(CC.sparkle(31, 1.61), 3.62, 0.43)
            put(GC.arpeggio([523, 392, 262], 0.18), 5.26, 0.63)
        elif name=="k06_space":
            put(UC.drone(length), 0, 0.44)
            put(chime([392, 523, 659, 784], 3.3), 0.42, 0.55)
            put(CC.sparkle(6, 2.7), 1.76, 0.57)
            happy(4.21)
        elif name=="k07_home":
            put(chime([523, 659], 1.34), 0.12, 0.4)
            for t in (0.55, 2.17, 3.8):
                put(mallet(594, 0.18), t, 0.32)
            put(CC.lp(UC.mumble(2.54, 75, 159), 1700), 5.46, 0.51)
            happy(5.47)
            shower(5.48, 8.7, 0.102)
            put(soft_pop(263), 8.2, 0.81)
            put(coin(), 8.71, 0.73)
            happy(8.92)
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
