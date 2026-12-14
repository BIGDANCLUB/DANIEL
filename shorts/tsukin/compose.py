"""もしも通勤手当が1メートル1円だったら？　字幕、演出、効果音の合成。
python3 compose.py frames_root out.mp4 [bgm.wav]
"""
import importlib.util
import math
import os
import subprocess
import sys
import tempfile
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import timeline as TL

sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("cheer_compose", HERE.parent / "ouendan" / "compose.py")
OC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(OC)
GC = OC.GC
UC, PC, CC, SC, Y = GC.UC, GC.PC, GC.CC, GC.SC, GC.Y
FPS, SR = TL.FPS, GC.SR
rf, title, cutin, frames = OC.rf, OC.title, OC.cutin, OC.frames
mix, mallet, chime, soft_pop = OC.mix, OC.mallet, OC.chime, OC.soft_pop
PC.WORD, PC.PRE, PC.POST = "通勤手当", "もしも", "が1メートル1円だったら？"
PC.EXPO = {}
PC.FC.GRADE.update(lo=0.082, hi=0.91, gam=1.1, vib=0.59)
TEASER = TL.shot("t00_teaser")


def fx(g, s, sec):
    for e in s.get("fx", []):
        if e[0] in ("frame", "flash"):
            GC.fx(g, {"fx": [e]}, sec)
        elif e[1] <= sec < e[2]:
            if e[0] == "cutin":
                cutin(g, sec, *e[1:])
            elif e[0] == "big":
                t = sec-e[1]
                y = {"t00_open": 1560, "t05_moon": 1270, "t07_home": 1390}[s["name"]]
                title(g, e[3], 153, y-round(44*math.exp(-9*t)*math.cos(30*t)), e[4])


def teaser_draw(g, s, i):
    title(g, "月から", round(124+24*math.exp(-i/3)), 156, "gold")
    title(g, "出勤…!?", 162, 329, "gold")
    left = s["frames"]-i
    if left <= 10:
        u = 1-left/10
        rng = np.random.default_rng(i)
        layer = Image.new("RGBA", g.size, (255, 255, 255, int(153*u*u)))
        d = ImageDraw.Draw(layer)
        for _ in range(int(10+30*u)):
            y = int(rng.uniform(0, Y.H))
            d.rectangle((0, y, Y.W, y+int(rng.uniform(2, 9))), fill=(255, 255, 255, 127))
        g.alpha_composite(layer)
        title(g, "◀◀ 1年前", 128, 1540)


# 開始・終了コマ（1から。終了は含まない）、せりふ、しっぽの先、声の高さ
LINES = {
    "t00_open": [(98, 134, "えっ!?", 524, 924, 189)],
    "t07_home": [(21, 75, "あなた、火星に\nいい物件 あったわよ", 783, 775, 275),
                 (75, 94, "え…", 302, 739, 148),
                 (94, 133, "家族で 引っ越すの？", 300, 729, 171),
                 (133, 301, "行くのは あなただけ", 802, 707, 302)]
}


@lru_cache(None)
def speech(line):
    lines = line.splitlines()
    font = rf(72, "ExtraBold")
    w = round(max(font.getlength(s) for s in lines))+93
    h = 55+81*len(lines)
    body = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(body)
    d.rounded_rectangle((3, 3, w-4, h-4), 56, fill="white", outline=(43, 21, 28), width=8)
    for j, text in enumerate(lines):
        d.text((w//2, 66+81*j), text, fill=(43, 21, 28), font=font, anchor="mm")
    return body


def dialogue(g, name, f):
    for a, b, line, x, y, _ in LINES.get(name, ()):
        if not a <= f < b:
            continue
        k = (0.68, 0.91, 1.03, 1)[min(3, f-a)]
        body = speech(line)
        if k != 1:
            body = body.resize((round(k*body.width), round(k*body.height)), Image.LANCZOS)
        left = max(47, min(1033-body.width, x-body.width//2))
        top = y-49-body.height
        g.alpha_composite(body, (left, top))
        d = ImageDraw.Draw(g)
        tail = max(left+79, min(left+body.width-79, x))
        points = [(tail-27, y-63), (x, y), (tail+27, y-63)]
        d.polygon(points, fill="white")
        d.line(points, fill=(43, 21, 28), width=8, joint="curve")


def draw(s, i, base):
    name, sec = s["name"], i/FPS+s.get("t0", 0)
    g = PC.look(base, s)
    fx(g, s, sec)
    if s.get("kind") == "teaser":
        teaser_draw(g, s, i)
        return g
    opening = s.get("kind") == "open"
    if opening and sec < TL.T_RULE:
        title(g, "もしも通勤手当が", 109, 179)
        title(g, "1メートル1円だったら？", 99, 324, "gold")
        title(g, "月曜の朝8時まで", 56, 1503)
        title(g, f"{TL.T_RULE-sec:.2f}秒", 127, 1629, "gold")
        return g
    Y.title_small(g, PC.WORD, PC.PRE, PC.POST)
    elapsed, speed = (sec-TL.T_RULE, 1) if opening else TL.e_of(s, i)
    Y.elapsed(g, PC.LABEL, CC.fmt_speed(speed), CC.fmt_elapsed(elapsed, speed), s.get("loc"))
    if opening:
        title(g, "家から会社まで", 61, 1416)
    dialogue(g, name, i+1)
    home = name=="t07_home"
    for a, b, head, sub in s.get("captions", []):
        if home and b == s["frames"]/FPS:
            b += 0.2
        Y.headline(g, head, [t for t in sub if t], CC.fade(sec, a, b), y=1600 if home else 1460, size=PC.HS)
    if s.get("card"):
        alpha = CC.fade(sec, 0, 0.65, k=0.12)
        if home and alpha:
            layer = Image.new("RGBA", g.size)
            Y.card(layer, s["card"], alpha)
            g.alpha_composite(layer, (0, 530))
        else:
            Y.card(g, s["card"], alpha)
    return g


# 応援団版の最後の差し替えを共有。風、足音、ざわめきにも雑音を使わない。
_quiet, _soft_crowd = OC._quiet, OC._soft_crowd
_soft_whoosh, _soft_step = OC._soft_whoosh, OC._soft_step
CC.ambience = _quiet
SC.murmur = _soft_crowd
CC.whoosh = _soft_whoosh
SC.step = _soft_step
dopa_hit, coin, level_up = OC.dopa_hit, OC.coin, OC.level_up


def _build_main(total):
    main = CC.ambience(total)
    origin = TL.start_of("t00_open")

    def put(sound, sec, volume=1):
        mix(main, sound, offset+sec, volume)

    def happy(sec):
        put(level_up(), sec, 0.69)
        put(CC.sparkle(index, 1), sec+0.1, 0.42)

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
        for a, b, line, _, _, pitch in LINES.get(name, ()):
            t = (a-1)/FPS
            dur = min(1.78, 0.13*len(line)+0.09, (b-a)/FPS-0.12)
            put(soft_pop(pitch*4), t, 0.52)
            put(CC.lp(UC.mumble(dur, a, pitch), 1800), t+0.08, 0.68)
        if name in ("t00_open", "t01_far", "t04_hawaii"):
            put(SC.murmur(length, index+10), 0, 0.49)
        if name == "t00_open":
            put(chime([523, 659, 784]), 0, 0.4)
            for j in range(3):
                put(GC.arpeggio([523, 659, 784, 988][j:j+2], 0.22), j, 0.72)
            put(GC.rise(0.5, 310, 950, 0.18), TL.T_RULE-0.5)
            happy(TL.T_RULE+0.54)
            for j in range(11):
                put(mallet([1319, 1760, 2093][j%3], 0.3), TL.T_RULE+j*0.15, 0.28)
        elif name == "t01_far":
            put(chime([659, 988], 0.91), 0.05, 0.49)
            put(CC.whoosh(0.51), 1.1, 0.8)
            for j in range(5):
                put(coin(), (58+25*j)/FPS, 0.47)
            happy(3.46)
        elif name == "t02_loop":
            for j in range(15):
                put(mallet(196, 0.21), j*0.39, 0.37)
                put(mallet(293, 0.2), j*0.39+0.107, 0.29)
            for t in (0.74, 2.35, 3.85, 5.32):
                put(CC.whoosh(0.8), t-0.35, 0.75)
                put(coin(), t, 0.4)
            happy(2.73)
        elif name == "t03_house":
            put(GC.arpeggio([784, 659, 523, 392, 262], 0.22), 1.21, 0.69)
            for j in range(24):
                put(SC.step(j), (j*7+1)/FPS, 0.48)
            put(mallet(196, 0.69), 4.86, 0.65)
        elif name == "t04_hawaii":
            put(GC.arpeggio([659, 784, 988, 1175, 988], 0.15), 0.07, 0.64)
            for j in range(24):
                put(SC.step(j), (j*7+2)/FPS, 0.41)
            happy(3.02)
            put(chime([659, 988, 1319]), 4.77, 0.48)
        elif name in ("t05_moon", "t06_mars"):
            put(UC.drone(length), 0, 0.47)
            moon = name == "t05_moon"
            for j, f in enumerate((42, 70, 117) if moon else (5, 37, 82, 111)):
                t = (f-1)/FPS
                put(GC.rise(0.76, 172, 768, 0.156), t, 0.74)
                put(CC.sparkle(37+j, 1.36), t+0.21, 0.46)
                put(coin(), t+0.42, 0.46)
            happy(5.49 if moon else 4.71)
        elif name == "t07_home":
            put(chime([523, 659, 784], 1.2), 0.1, 0.34)
            put(mallet(392), 2.55, 0.51)
            put(GC.arpeggio([659, 523, 392, 294, 196], 0.159), 5.74, 0.72)
            put(mallet(131, 0.84), 6.51, 0.53)
            put(GC.arpeggio([392, 294, 196], 0.33), 8.56, 0.62)
    return main


def build_audio(total):
    duration = TEASER["frames"]/FPS
    pre = np.zeros(round(duration*SR))
    mix(pre, dopa_hit(0.7), 0, 0.83)
    mix(pre, coin(), 0.54, 0.46)
    mix(pre, GC.rise(10/FPS, 1590, 240, 0.24), duration-10/FPS)
    mix(pre, CC.whoosh(0.36, 71)[::-1], duration-0.36, 0.71)
    fade = np.linspace(0, 1, SR//50)
    pre[-len(fade):] *= fade[::-1]
    audio = np.concatenate([pre, _build_main(total-duration)])
    audio[:len(fade)] *= fade
    audio[-len(fade):] *= fade[::-1]
    return audio*(0.8/max(1e-6, np.abs(audio).max()))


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
