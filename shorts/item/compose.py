"""もしも街中にアイテムボックスがあったら？　字幕、演出、効果音の合成。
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
PC.WORD, PC.PRE, PC.POST = "アイテムボックス", "もしも街中に", "があったら？"
PC.LABEL = "箱が出てから"
PC.EXPO = {"i05_diet": 1.08, "i07_home": 1.06}
PC.FC.GRADE.update(lo=0.058, hi=0.923, gam=1.04, sat=1.04, vib=0.57)
TEASER = TL.shot("t00_teaser")


def blue_cutin(g, sec, a, b, text):
    off = round(1220 * (max(0, 1 - (sec - a) / 0.15) ** 2 - max(0, 1 - (b - sec) / 0.15) ** 2))
    y = 1282
    strip = Image.new("RGBA", g.size)
    draw = ImageDraw.Draw(strip)
    points = [(off - 61, y - 52), (off + 1141, y - 157), (off + 1141, y + 52), (off - 61, y + 157)]
    draw.polygon(points, fill=(12, 90, 183, 235))
    for i in (0, 2):
        draw.line(points[i : i + 2], fill="white", width=9)
    title(strip, text, 145, y, "white", 540 + off)
    g.alpha_composite(strip)


def fx(g, s, sec):
    for e in s.get("fx", ()):
        kind = e[0]
        if kind == "frame" and s.get("kind") == "teaser":
            GC.rainbow_frame(g, sec, min(1, (e[2] - sec) / 0.2))
        elif kind in ("frame", "flash"):
            GC.fx(g, {"fx": [e]}, sec)
        elif e[1] <= sec < e[2]:
            if kind == "cutin":
                if e[4] == "blue":
                    blue_cutin(g, sec, *e[1:4])
                else:
                    cutin(g, sec, *e[1:])
            elif kind == "big":
                t = sec - e[1]
                y = {"i00_open": 1726, "i03_bed": 1350, "i04_sky": 1322, "i06_moon": 1342, "i07_home": 1325}[
                    s["name"]
                ]
                title(g, e[3], 151, y - round(42 * math.exp(-9 * t) * math.cos(30 * t)), e[4])


def teaser_draw(g, s, i):
    title(g, "朝の空が", round(133 + 17 * math.exp(-i / 3)), 140, "gold")
    title(g, "大渋滞…!?", 158, 313, "gold")
    left = s["frames"] - i
    if left <= 10:
        u = 1 - left / 10
        rng = np.random.default_rng(i)
        layer = Image.new("RGBA", g.size, (255, 255, 255, int(153 * u * u)))
        d = ImageDraw.Draw(layer)
        for _ in range(int(10 + 30 * u)):
            y = int(rng.uniform(0, Y.H))
            d.rectangle((0, y, Y.W, y + int(rng.uniform(2, 9))), fill=(255, 255, 255, 127))
        g.alpha_composite(layer)
        title(g, "◀◀ 1週間前", 128, 1550)


# 1始まり、終了は含めない。しっぽの先と声の高さをせりふごとに指定。
LINES = {
    "i01_buchou": [(6, 41, "７時半からいるぞ", 405, 694, 133)],
    "i07_home": [
        (29, 82, "遅く帰ったから\n大当たりだ！", 372, 668, 163),
        (160, 301, "今 何時だと\n思ってるの？", 746, 548, 274),
    ],
}


@lru_cache(None)
def speech(line):
    lines = line.splitlines()
    font = rf(72, "ExtraBold")
    w = round(max(font.getlength(s) for s in lines)) + 93
    h = 55 + 81 * len(lines)
    body = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(body)
    d.rounded_rectangle((3, 3, w - 4, h - 4), 56, fill="white", outline=(43, 21, 28), width=8)
    for j, text in enumerate(lines):
        d.text((w // 2, 66 + 81 * j), text, fill=(43, 21, 28), font=font, anchor="mm")
    return body


def dialogue(g, name, f):
    for a, b, line, x, y, _ in LINES.get(name, ()):
        if not a <= f < b:
            continue
        k = (0.68, 0.91, 1.03, 1)[min(3, f - a)]
        body = speech(line)
        if k != 1:
            body = body.resize((round(k * body.width), round(k * body.height)), Image.LANCZOS)
        left = max(47, min(1033 - body.width, x - body.width // 2))
        top = y - 49 - body.height
        g.alpha_composite(body, (left, top))
        d = ImageDraw.Draw(g)
        tail = max(left + 79, min(left + body.width - 79, x))
        points = [(tail - 27, y - 63), (x, y), (tail + 27, y - 63)]
        d.polygon(points, fill="white")
        d.line(points, fill=(43, 21, 28), width=8, joint="curve")


def draw(s, i, base):
    g = PC.look(base, s)
    sec = i / FPS + s.get("t0", 0)
    name = s["name"]
    fx(g, s, sec)
    if s.get("kind") == "teaser":
        teaser_draw(g, s, i)
        return g
    opening = s.get("kind") == "open"
    if opening and sec < TL.T_RULE:
        title(g, "もしも街中に", 100, 143)
        title(g, "アイテムボックスがあったら？", 91, 277, "gold")
        title(g, "月曜の朝８時５０分まで", 60, 1510)
        title(g, f"{TL.T_RULE-sec:.2f}秒", 124, 1640, "gold")
        return g
    home = name == "i07_home"
    if not (home and sec >= 4.4):
        top = Image.new("RGBA", (Y.W, 540))
        Y.title_small(top, PC.WORD, PC.PRE, PC.POST)
        elapsed, speed = (sec - TL.T_RULE, 1) if opening else TL.e_of(s, i)
        Y.elapsed(top, PC.LABEL, CC.fmt_speed(speed), CC.fmt_elapsed(elapsed, speed), s.get("loc"))
        g.alpha_composite(top, (0, -87))
    dialogue(g, name, i + 1)
    for a, b, head, sub in s.get("captions", ()):
        if home and b == s["frames"] / FPS:
            b += 0.2
        Y.headline(g, head, [t for t in sub if t], CC.fade(sec, a, b), y=1618 if home else 1517, size=PC.HS)
    if s.get("card"):
        alpha = CC.fade(sec, 0, 0.69, k=0.12)
        if alpha:
            layer = Image.new("RGBA", g.size)
            Y.card(layer, s["card"], alpha)
            g.alpha_composite(layer, (0, 391))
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
    origin = TL.start_of("i00_open")

    def put(sound, sec, volume=1):
        mix(main, sound, offset + sec, volume)

    def happy(sec):
        put(level_up(), sec, 0.69)
        put(CC.sparkle(index, 1), sec + 0.1, 0.42)

    for index, shot in enumerate(TL.SHOTS):
        if shot.get("kind") == "teaser":
            continue
        name, length = shot["name"], shot["frames"] / FPS
        offset = TL.start_of(name) - origin
        if shot.get("card"):
            put(CC.whoosh(0.64, index), -0.15, 0.46)
        for start, *_ in shot.get("captions", []):
            put(coin(), start, 0.55)
        for kind, start, *_ in shot.get("fx", []):
            if kind == "big":
                put(dopa_hit(), start - 0.03, 0.95)
            elif kind == "cutin":
                put(GC.rise(0.35, 500, 1500, 0.2), start - 0.2, 0.7)
                put(dopa_hit(0.6), start + 0.1, 0.7)
            elif kind == "flash":
                put(GC.kiran(1), start, 0.5)
        for a, b, line, _, _, pitch in LINES.get(name, ()):
            t = (a - 1) / FPS
            dur = min(1.78, 0.13 * len(line) + 0.09, (b - a) / FPS - 0.12)
            put(soft_pop(pitch * 4), t, 0.52)
            put(CC.lp(UC.mumble(dur, a, pitch), 1800), t + 0.08, 0.62)
        if index <= 3 or name in ("i04_sky", "i05_diet"):
            put(SC.murmur(length, index + 10), 0, 0.43)
        # 絵が変わる3コマごとの音と、止まる瞬間。
        spins = {
            "i00_open": [(101, 114)],
            "i01_buchou": [(42, 67)],
            "i02_late": [(34, 49), (49, 64), (62, 77), (75, 90), (86, 101)],
            "i03_bed": [(62, 83)],
            "i05_diet": [(25, 49)],
            "i07_home": [(86, 133)],
        }
        for a, b in spins.get(name, ()):
            for j, f in enumerate(range(a, b, 3)):
                put(mallet(587 + 63 * j, 0.157), (f - 1) / FPS, 0.33)
            put(soft_pop(1160), (b - 1) / FPS, 0.41)
        if name == "i00_open":
            for j, fq in enumerate((523, 659, 784)):
                put(mallet(fq), j, 0.76)
                put(mallet(fq * 1.5, 0.21), j + 0.47, 0.31)
            for j in range(20):
                put(SC.step(j), j * 5 / FPS, 0.53)
            put(GC.rise(0.53, 310, 950, 0.18), TL.T_RULE - 0.53)
            put(chime([659, 831, 988], 1.4), TL.T_RULE, 0.57)
            for j in range(4):
                put(coin(), TL.T_RULE + j * 0.09, 0.41)
            happy(3.78)
            put(CC.whoosh(0.78), 3.98, 0.74)
        elif name == "i01_buchou":
            put(CC.sparkle(19, 1.1), 0.14, 0.37)
            put(UC.drop(dur=0.57), 2.64, 0.67)
            put(mallet(177), 3.31, 0.42)
            put(GC.rise(0.47, 380, 1080, 0.24), 3.86, 0.67)
            put(CC.whoosh(0.71), 4.21, 0.91)
            happy(4.6)
        elif name == "i02_late":
            for j in range(13):
                put(SC.step(j), j * 0.11, 0.52)
            for j, f in enumerate([49, 64, 77, 90, 101]):
                t = (f - 1) / FPS
                put(CC.whoosh(0.42), t, 0.7)
                if j % 2 == 0:
                    happy(t)
            put(CC.sparkle(18, 2.05), 3.83, 0.56)
            put(chime([659, 988, 1319], 1.33), 4.46, 0.36)
        elif name == "i03_bed":
            for j in range(7):
                put(mallet((988, 1319)[j % 2], 0.14), j * 0.106, 0.56)
            put(UC.boing(dur=0.49), 0.86, 0.7)
            put(coin(), 1.33, 0.59)
            happy(2.8)
            put(CC.whoosh(0.72), 3.42, 0.81)
            put(chime([659, 784, 988], 1.42), 3.77, 0.45)
            put(GC.rise(0.64, 350, 1460, 0.17), 4.54)
            happy(5.27)
        elif name == "i04_sky":
            for j in range(10):
                put(CC.whoosh(0.48 + 0.05 * (j % 3)), j * 0.67, 0.77)
            for j in range(4):
                put(CC.sparkle(j + 22, 1.84), j * 1.69, 0.48)
            for t in (0.34, 2.13, 4.38, 5.94):
                put(GC.arpeggio([494, 659, 784, 988], 0.081), t, 0.42)
            happy(3.05)
        elif name == "i05_diet":
            put(UC.drop(dur=0.63), 0.32, 0.49)
            happy(1.61)
            put(GC.rise(0.92, 175, 862, 0.18), 1.84)
            put(chime([523, 659, 784, 1047], 2.07), 2.68, 0.65)
            put(CC.sparkle(62, 2.37), 3.34, 0.55)
            put(UC.drop(dur=0.71), 4.19, 0.56)
            put(OC.taiko(29), 5.13, 0.59)
        elif name == "i06_moon":
            put(UC.drone(length), 0, 0.47)
            put(chime([523, 659, 784], 1.72), 0.03, 0.43)
            put(CC.sparkle(6, 2.34), 0.77, 0.59)
            put(GC.rise(0.72, 215, 1260, 0.21), 1.68)
            happy(2.45)
            for j in range(4):
                put(CC.whoosh(0.7), 2.97 + j * 0.68, 0.64)
            put(chime([784, 988, 1175], 1.6), 4.37, 0.59)
            put(CC.sparkle(58, 1.37), 4.61, 0.45)
        elif name == "i07_home":
            for j in range(8):
                put(SC.step(j), 0.13 + j * 0.26, 0.61)
            put(chime([659, 523], 1.1), 0.09, 0.46)
            put(CC.sparkle(88, 1.78), 1.09, 0.45)
            happy(2.75)
            put(UC.boing(dur=0.53), 4.41, 0.67)
            put(OC.taiko(9), 5.24, 0.58)
            put(GC.arpeggio([523, 392, 294, 196], 0.146), 6.57, 0.54)
            put(UC.drop(dur=0.51), 7.22, 0.82)
            put(OC.taiko(4), 7.69, 0.88)
            put(soft_pop(277), 8.08, 0.55)
            put(mallet(196, 0.71), 8.92, 0.62)
            put(mallet(131, 0.62), 9.35, 0.72)
    return main


def _soundtrack(total):
    duration = TEASER["frames"] / FPS
    pre = np.zeros(round(duration * SR))
    mix(pre, dopa_hit(0.7), 0, 0.83)
    mix(pre, coin(), 0.54, 0.46)
    mix(pre, GC.rise(10 / FPS, 1590, 240, 0.24), duration - 10 / FPS)
    mix(pre, CC.whoosh(0.36, 71)[::-1], duration - 0.36, 0.71)
    fade = np.linspace(0, 1, SR // 50)
    pre[-len(fade) :] *= fade[::-1]
    audio = np.concatenate([pre, _build_main(total - duration)])
    audio[: len(fade)] *= fade
    audio[-len(fade) :] *= fade[::-1]
    return audio * (0.8 / max(1e-6, np.abs(audio).max()))


def build_audio(total):
    """チラ見せを含む全区間で雑音の呼び出しを数える。別名で参照する旧作も対象。"""
    original = CC.noise
    calls = 0

    def counted(*args, **kwargs):
        nonlocal calls
        calls += 1
        return original(*args, **kwargs)

    modules = [m for m in (CC, SC, GC, UC, OC, PC, PC.FC, UC.BC) if getattr(m, "noise", None) is original]
    try:
        for m in modules:
            m.noise = counted
        audio = _soundtrack(total)
    finally:
        for m in modules:
            m.noise = original
    print("CC.noise", calls, "回", flush=True)
    if calls:
        raise RuntimeError("効果音に雑音が入っています")
    return audio


def pictures(root):
    for shot in TL.SHOTS:
        for i, img in enumerate(frames(root, shot)):
            yield draw(shot, i, img)
        print("合成", shot["name"], flush=True)


def encode(root, out, bgm=None):
    total = TL.total_frames() / FPS
    # 音は先に作っておき、映像は1コマずつ ffmpeg へ渡す。
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "効果音.wav")
        with wave.open(wav, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((build_audio(total) * 32767).astype("<i2").tobytes())
        cmd = [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{Y.W}x{Y.H}",
            "-r",
            str(FPS),
            "-i",
            "-",
            "-i",
            wav,
        ]
        audio = "[1:a]"
        if bgm:
            cmd += ["-stream_loop", "-1", "-i", bgm]
            volume = float(os.environ.get("BGM_VOL", "0.3"))
            audio = (
                f"[2:a]volume={volume},atrim=0:{total},afade=t=out:st={max(0, total - 2.5)}:d=2.5[b];"
                "[1:a][b]amix=inputs=2:duration=first:normalize=0[m];[m]"
            )
        cmd += [
            "-filter_complex",
            audio + "loudnorm=I=-14:TP=-1.5[a]",
            "-map",
            "0:v",
            "-map",
            "[a]",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "20",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-t",
            str(total),
            "-movflags",
            "+faststart",
            out,
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
            for g in pictures(root):
                enc.stdin.write(g.convert("RGB").tobytes())
            enc.stdin.close()
            if enc.wait():
                raise subprocess.CalledProcessError(enc.returncode, cmd)
    print("完成", out, f"{total:.2f}秒")


if __name__ == "__main__":
    encode(*sys.argv[1:])
