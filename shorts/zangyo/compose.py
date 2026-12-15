"""もしも定時を過ぎたら、残業代が1分ごとに倍になったら？　字幕、演出、効果音の合成。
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
PC.WORD, PC.PRE, PC.POST = "残業代", "もしも", "が1分ごとに倍になったら？"
PC.LABEL = "定時を過ぎてから"
PC.EXPO = {"z03_toilet": 1.09, "z07_home": 1.08}
PC.FC.GRADE.update(lo=0.064, hi=0.92, gam=1.08, sat=0.97, vib=0.53)
TEASER = TL.shot("t00_teaser")


def fx(g, s, sec):
    for e in s.get("fx", []):
        kind = e[0]
        if kind == "frame" and s.get("kind") == "teaser":
            # 最初のコマから虹色。終わりだけ薄くする。
            GC.rainbow_frame(g, sec, min(1, (e[2] - sec) / 0.2))
        elif kind in ("frame", "flash"):
            GC.fx(g, {"fx": [e]}, sec)
        elif e[1] <= sec < e[2]:
            if kind == "cutin":
                if e[4] == "rainbow":
                    strip = Image.new("RGBA", g.size)
                    GC.cutin(strip, sec, *e[1:])
                    g.alpha_composite(strip, (0, 246))
                else:
                    cutin(g, sec, *e[1:])
            elif kind == "big":
                t = sec - e[1]
                y = {"z00_open": 1715, "z04_tsunami": 1330, "z06_earth": 1330, "z07_home": 1260}[s["name"]]
                title(g, e[3], 151, y - round(42 * math.exp(-9 * t) * math.cos(30 * t)), e[4])


def teaser_draw(g, s, i):
    title(g, "残業代が", round(133 + 17 * math.exp(-i / 3)), 140, "gold")
    title(g, "津波に…!?", 158, 313, "gold")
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
        title(g, "◀◀ 47分前", 128, 1550)


# 1始まり、終了は含めない。しっぽの先と声の高さをせりふごとに指定。
LINES = {
    "z00_open": [(44, 91, "ちょっと 残れる？", 787, 569, 151)],
    "z07_home": [(133, 223, "私の家事、もう30年\n残業してるんだけど", 781, 696, 274)],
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
    dialogue(g, name, i + 1)
    opening = s.get("kind") == "open"
    if opening and sec < TL.T_RULE:
        title(g, "もしも定時を過ぎたら", 94, 143)
        title(g, "残業代が1分ごとに倍になったら？", 85, 277, "gold")
        title(g, "夕方6時の定時まで", 58, 1490)
        title(g, f"{TL.T_RULE - sec:.2f}秒", 126, 1629, "gold")
        return g

    # 最後の逆さまの顔、長い請求書の見出しを隠さない。
    home = name == "z07_home"
    if not (home and sec >= 4.4):
        top = Image.new("RGBA", (Y.W, 540))
        Y.title_small(top, PC.WORD, PC.PRE, PC.POST)
        elapsed, speed = (sec - TL.T_RULE, 1) if opening else TL.e_of(s, i)
        # 街の寄りでは位置と時計を右へ寄せ、左の田中さんにかぶせない。
        if name == "z04_tsunami" and 69 <= i + 1 <= 145:
            clock = Image.new("RGBA", top.size)
            Y.elapsed(clock, PC.LABEL, CC.fmt_speed(speed), CC.fmt_elapsed(elapsed, speed), s.get("loc"))
            top.alpha_composite(clock, (471, 0))
        else:
            Y.elapsed(top, PC.LABEL, CC.fmt_speed(speed), CC.fmt_elapsed(elapsed, speed), s.get("loc"))
        g.alpha_composite(top, (0, -87))
    for a, b, head, sub in s.get("captions", []):
        if home and b == s["frames"] / FPS:
            b += 0.2
        Y.headline(g, head, [t for t in sub if t], CC.fade(sec, a, b), y=1600 if home else 1510, size=PC.HS)
    if s.get("card"):
        alpha = CC.fade(sec, 0, 0.69, k=0.12)
        if alpha:
            layer = Image.new("RGBA", g.size)
            Y.card(layer, s["card"], alpha)
            g.alpha_composite(layer, (0, 387))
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
    origin = TL.start_of("z00_open")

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
        if name in ("z00_open", "z01_20min", "z02_boss", "z05_diet"):
            put(SC.murmur(length, index + 10), 0, 0.49)
        if name == "z00_open":
            for j, fq in enumerate([523, 659, 784]):
                put(mallet(fq), j, 0.76)
                put(mallet(fq * 1.5, 0.21), j + 0.47, 0.31)
            for j in range(13):
                put(SC.step(j), j * 0.19, 0.42)
            put(GC.rise(0.53, 310, 950, 0.18), TL.T_RULE - 0.53)
            put(chime([659, 831, 988], 1.4), TL.T_RULE, 0.57)
            for j in range(4):
                put(coin(), TL.T_RULE + j * 8 / FPS, 0.51)
            happy(TL.T_RULE + 28 / FPS)
        elif name == "z01_20min":
            happy(0.14)
            for j in range(23):
                put(SC.step(j), 0.62 + j * 0.133, 0.53)
            for j in range(4):
                put(CC.whoosh(0.41), 1.4 + j / 3, 0.7)
            happy(3.72)
            happy(5.18)
        elif name == "z02_boss":
            for t in (0, 3):
                put(CC.lp(UC.mumble(1.79, 27, 143), 1500), t + 0.21, 0.57)
                put(UC.boing(dur=0.49), t + 0.69, 0.53)
                put(soft_pop(355), t + 1.51, 0.67)
                for j in range(6):
                    put(SC.step(j), t + 1.58 + j * 0.22, 0.72)
        elif name == "z03_toilet":
            for j in range(5):
                put(mallet(440 + 55 * j, 0.38), j * 0.47, 0.48)
            put(GC.rise(0.74, 233, 1080, 0.16), 1.86)
            put(OC.taiko(27), 2.6, 0.59)
            put(CC.whoosh(0.39), 2.62, 0.69)
            happy(3.84)
            put(UC.boing(dur=0.41), 4.62, 0.51)
        elif name == "z04_tsunami":
            for j in range(4):
                put(CC.sparkle(47 + j, 1.9), 1.58 * j, 0.47)
            happy(2.28)
            put(CC.lp(UC.mumble(1.49, 48, 167), 1700), 3.91, 0.41)
            happy(5.38)
        elif name == "z05_diet":
            for j in range(5):
                put(UC.drop(dur=0.62), 0.27 + 1.16 * j, 0.41)
            put(CC.lp(UC.mumble(2.09, 65, 170), 1450), 2.3, 0.6)
            put(GC.arpeggio([784, 659, 523, 392, 262], 0.21), 4.75, 0.66)
        elif name == "z06_earth":
            put(UC.drone(length), 0, 0.55)
            put(chime([392, 523, 659, 784], 3.3), 0.1, 0.48)
            put(CC.sparkle(6, 2.7), 0.51, 0.59)
            put(GC.rise(0.82, 260, 1220, 0.16), 1.58, 0.72)
            happy(3.55)
            put(chime([784, 988, 1175], 1.38), 4.72, 0.45)
        elif name == "z07_home":
            put(chime([659, 523], 1.24), 0.09, 0.5)
            for j in range(13):
                put(SC.step(j), 0.15 + j * 0.254, 0.63)
            happy(1.24)
            put(CC.sparkle(88, 1.62), 2.16, 0.46)
            put(soft_pop(380), 3.71, 0.53)
            for j in range(15):
                put(mallet(463 + 44 * j, 0.18), 4.66 + 0.151 * j, 0.28)
            put(GC.arpeggio([523, 392, 294, 196], 0.15), 6.79, 0.66)
            put(UC.drop(dur=0.97), 7.48, 0.75)
            put(OC.taiko(9), 8.62, 0.85)
            put(soft_pop(301), 9.11, 0.67)
            put(coin(), 9.32, 0.64)
        if name in ("z01_20min", "z03_toilet", "z04_tsunami", "z05_diet", "z07_home"):
            start = {"z03_toilet": 2.62, "z07_home": 7.86}.get(name, 0)
            for j, t in enumerate(np.arange(start, length - 0.21, 0.137)):
                put(mallet([1319, 1976, 1568, 2349, 1760][j % 5], 0.21), t, 0.24)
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
