"""もしも天下りが本当に空から降ってきたら？　字幕・演出・音の合成。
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
PC.WORD, PC.PRE, PC.POST = "天下り", "もしも", "が本当に空から降ってきたら？"
PC.EXPO = {"a07_space": 1.17, "a08_return": 1.12}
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
    # 帯は見出しより上。国会は演壇の札を下に残す。
    offset = int(1250*(max(0, 1-(t-a)/0.15)**2 - max(0, 1-(b-t)/0.15)**2))
    y = 700 if color == "gold" else 965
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
                if e[4] == "gray":
                    title(g, e[3], 135, 582+int(37*min(1, 2*t)), e[4], 389)
                else:
                    title(g, e[3], 150, 1515-int(46*math.exp(-9*t)*math.cos(30*t)), e[4])


def teaser_draw(g, s, i):
    size = int(151+24*math.exp(-i/3))
    title(g, "天下りが", size, 317)
    title(g, "本当に降ってきた…!?", 115, 488, "gold")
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
        title(g, "◀◀ 1時間前", 124, 990)


def draw(s, i, base):
    g = PC.look(base, s)
    sec = i/FPS + s.get("t0", 0)
    fx(g, s, sec)
    if s.get("kind") == "teaser":
        teaser_draw(g, s, i)
        return g
    opening = s.get("kind") == "open"
    if opening and sec < TL.T_RULE:
        title(g, "もしも天下りが", 120, 308)
        title(g, "本当に空から降ってきたら？", 92, 453, "gold")
        PC.O.shadow_text(g, (540, 569), "月曜の朝、いつもの会社", rf(44, "ExtraBold"), anchor="mm", blur=4, alpha=170)
        UC.open_countdown(g, "天下りまで", TL.T_RULE-sec)
        Y.headline(g, "[天下り]って？", ["役所をやめた官僚が", "会社や団体の「顧問」などになること"],
                   CC.fade(sec, 0.04, TL.T_RULE), y=1400, size=80)
        return g
    Y.title_small(g, PC.WORD, PC.PRE, PC.POST)
    elapsed, speed = (sec-TL.T_RULE, 1) if opening else TL.e_of(s, i)
    Y.elapsed(g, PC.LABEL, CC.fmt_speed(speed), CC.fmt_elapsed(elapsed, speed), s.get("loc"))
    for a, b, head, sub in s.get("captions", []):
        Y.headline(g, head, [line for line in sub if line], CC.fade(sec, a, b), y=1430, size=PC.HS)
    if s.get("note"):
        Y.note(g, s["note"], CC.fade(sec, 0.3, s["frames"]/FPS+1, k=0.3))
    if s.get("card"):
        Y.card(g, s["card"], CC.fade(sec, 0, 1.16, k=0.13))
    return g


# ---------- 音。音の位置は本編の先頭から数え、最後にチラ見せを前につなぐ。 ----------
def whistle(dur, start=980, end=235):
    t = np.arange(int(SR*dur))/SR
    u = t/dur
    freq = start+(end-start)*u**1.4 + 9*np.sin(27*t)
    tone = np.sin(2*np.pi*np.cumsum(freq)/SR)
    return (0.23*tone + 0.15*CC.lp(CC.noise(dur, 22), 1500))*np.sin(np.pi*u)**0.7


def thud(seed):
    """低い音に木の響きと短い空気の音を足して、角を丸める。"""
    t = np.arange(int(SR*0.65))/SR
    phase = 2*np.pi*(77*t + 4.2*(1-np.exp(-20*t)))
    low = np.sin(phase)*np.exp(-10*t)
    puff = CC.lp(CC.noise(0.65, seed), 580)*np.exp(-13*t)
    return (0.76*low + 1.3*puff + 0.34*mallet(173, 0.65))*np.minimum(1, t/0.009)


def mix(buf, sound, sec, volume=1):
    start = round(sec*SR)
    lo, hi = max(start, 0), min(len(buf), start+len(sound))
    if hi > lo:
        buf[lo:hi] += sound[lo-start:hi-start]*volume


def _build_main(total):
    main = CC.ambience(total)
    origin = TL.start_of("a00_open")
    def put(x, sec, gain=1):
        mix(main, x, offset+sec, gain)

    def landing(f, gain=1, dur=0.65):
        sec = (f-1)/FPS
        put(whistle(dur), sec-dur, gain)
        put(thud(f), sec, gain)
        put(mallet(203, 0.32), sec+0.11, gain*0.32)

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
        if name in ("a00_open", "a03_city", "a05_diet", "a06_anger", "a08_return", "a09_tanaka"):
            put(SC.murmur(length, 200+index), 0, 0.7)
        if name == "a00_open":
            put(chime([523, 659, 784]), 0, 0.49)
            for i, note in enumerate([523, 659, 784, 659, 587, 698, 880, 698, 784, 988]):
                put(mallet(note), 0.25*i, 0.49 if i%4==0 else 0.35)
            landing(round(TL.T_RULE*FPS)+1, 1, 0.73)
            put(CC.sparkle(22), TL.T_RULE, 0.58)
            put(chime([659, 784, 1047, 1319]), TL.T_RULE+0.18, 0.52)
        elif name == "a01_rule":
            for i, fq in enumerate((1047, 880, 784, 659, 523, 392)):
                put(mallet(fq), 0.33+0.65*i, 0.45)
                put(whistle(1.1, fq, fq/2), 0.45+0.65*i, 0.34)
        elif name == "a02_office":
            talk(45, 123)
            for t in (1.15, 3.4, 4.41):
                put(CC.whoosh(0.33, 81), t, 0.33)
        elif name == "a03_city":
            for i in range(22):
                put(SC.step(i, hard=False), 0.23+i*0.24, 0.55)
            for f in (73, 87, 101, 135, 160):
                landing(f, 0.71 if f<=101 else 0.32)
            talk(111, 137, 1.29)
        elif name == "a04_home":
            landing(49, 0.98)
            put(CC.sparkle(27), 1.63, 0.33)
            talk(65, 123, 1.4)
        elif name == "a05_diet":
            talk(40, 155)
            put(chime([523, 784, 1047]), 2.02, 0.54)
            for f in (123, 137, 151, 165):
                landing(f, 0.48)
        elif name == "a06_anger":
            for i in range(9):
                put(UC.mumble(0.48, 30+i, 155+18*(i%3)), 0.45+0.6*i, 0.54)
                put(thud(i), 0.64+0.6*i, 0.23)
                if i%2:
                    put(whistle(0.73), 0.58+0.6*i, 0.35)
        elif name == "a07_space":
            put(UC.drone(length), 0, 0.65)
            put(CC.whoosh(3.5), 0, 0.5)
            put(GC.arpeggio([262, 330, 392, 523, 659, 784, 1047], 0.25), 0.23, 0.63)
            put(chime([784, 1047, 1319]), 3.5, 0.56)
            put(CC.sparkle(35, 2.1), 5, 0.46)
        elif name == "a08_return":
            for f in (41, 105, 151):
                t = (f-1)/FPS
                put(whistle(1.36, 1240, 195), t-0.68, 0.91)
                put(CC.whoosh(1.83, f), t-0.74, 0.59)
        elif name == "a09_tanaka":
            for i in range(17):
                put(SC.step(i+50), 0.15+i*0.127, 0.47)
            put(whistle(0.81, 260, 740), 1.49, 0.76)
            landing(79, 0.77, 0.24)
            talk(92, 156, 0.32)
            put(GC.arpeggio([392, 349, 294], 0.21), 3.66, 0.7)
        elif name == "a10_home":
            talk(31, 231, 1.59)
            talk(96, 138, 1.68)
            for i, note in enumerate((784, 659, 523)):
                put(mallet(note), 5.15+0.19*i, 0.38)
        elif name == "s99_end":
            put(chime([392, 523, 659, 784], 2.3), 0.18, 0.64)
    return main


def build_audio(total):
    duration = TEASER["frames"]/FPS
    pre = np.zeros(round(duration*SR))
    mix(pre, GC.arpeggio([523, 659, 784, 1047], 0.07), 0, 0.65)
    mix(pre, SC.murmur(duration, 19), 0, 0.78)
    for f in (73, 87, 101):
        t = (f-TEASER["src_from"])/FPS
        mix(pre, whistle(0.43), t-0.43, 0.74)
        mix(pre, thud(f), t, 0.63)
    mix(pre, whistle(10/FPS, 310, 1520), duration-10/FPS)
    mix(pre, CC.whoosh(0.36, 71)[::-1], duration-0.36, 0.8)
    audio = np.concatenate([pre, _build_main(total-duration)])
    fade = np.linspace(0, 1, SR//50)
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
