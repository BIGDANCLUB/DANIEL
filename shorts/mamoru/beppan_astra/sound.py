"""ナレーションと紙芝居の音。声を基準にし、台詞の下では足音と低音を控える。"""
import json
import os
from pathlib import Path
import subprocess
import sys
import wave

import numpy as np

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[2] / "_work"
os.environ["TMPDIR"] = str(WORK)
sys.path.extend([str(HERE.parent), str(HERE.parents[1]/"howto")])
import hcompose as HC
import make_bgm2

SR = HC.SR
FPS = 30
SCENES = json.loads((HERE.parent / "paper/ba/timing.json").read_text())
TOTAL_FRAMES = SCENES["close"]["frame"] + SCENES["close"]["nf"]
TOTAL = TOTAL_FRAMES / FPS
PAUSE = .67


def at(name, cue=None):
    s = SCENES[name]
    return s["frame"]/FPS + (s["caps"][cue][0] if cue is not None else 0)


def write(path, audio):
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, SR, 0, "NONE", ""))
        w.writeframes(np.int16(np.clip(audio, -1, 1) * 32767).tobytes())


def tape_rewind(duration):
    # 3・4話の巻き戻し。上を丸めて問いの声を残す。
    t = np.arange(int(duration*SR))/SR
    hz = 700 + 300*np.sin(2*np.pi*5*t) + 150*np.sin(2*np.pi*11*t)
    x = np.sin(2*np.pi*np.cumsum(hz)/SR)*(.6 + .4*np.sin(2*np.pi*7*t))
    x += HC.lp_fast(HC.hp_fast(HC.noise(duration, 5), 600), 2200)*.15
    return HC.lp_fast(x, 1800)*np.minimum(1, t/.12)*np.minimum(1, (duration-t)/.2)


def note(hz, dur=.32):
    t = np.arange(int(dur*SR))/SR
    return np.sin(2*np.pi*hz*t)*np.exp(-5*t/dur)*np.minimum(1, t/.009)


def effects(n):
    fx = np.zeros(n)

    def put(x, when, gain):
        i = round(when*SR)
        fx[i:i+len(x)] += gain*x[:n-i]

    def steps(t0, end, gain, offset=0, pitch=124):
        for k, t in enumerate(np.arange(t0+offset, end, .43)):
            foot = .55*HC.clack(k+pitch) + .45*HC.thud(k+100, pitch, .12)
            put(HC.lp_fast(foot, 2000), t, gain*(1-.14*(k % 2)))

    steps(.08, at("passby", 1), .112)
    steps(.08, at("relief")-.24, .085, .2, 81)
    put(HC.swish(.42, 4), at("passby", 1)-.20, .11)
    for s, delay in [("relay", .23), ("second", .84), ("match", 2.28)]:
        put(HC.swish(.34, 29), at(s), .08)
        put(HC.thud(45, 116, .26), at(s)+delay, .115)
    steps(at("second", 2), at("home"), .092, .09, 85)
    for i in range(2):
        for delay, gain in [(0, .13), (.17, .08)]:
            put(HC.thud(i, 65, .19), at("home")+.23+i*.81+delay, gain)

    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", HERE.parent/"sfx/hatena_maou.mp3",
                                   "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
    question = np.frombuffer(raw, np.float32)
    put(question/np.max(np.abs(question)), at("rewind")+.03, .132)
    put(tape_rewind(at("glass")-at("rewind")-PAUSE), at("rewind")+PAUSE, .033)
    for t in [at("station", 3), at("glass", 3), at("match")+.38, at("match", 1)+.15, at("close", 2)]:
        put(HC.swish(.22, 10), t, .095)
    # 入店時のドアベル、売り場の奥へ向かう靴音。
    put(note(698, .48), at("door", 3)-.08, .052)
    put(note(523, .62), at("door", 3)+.17, .052)
    steps(at("shelter")+.67, at("shelter")+2.17, .075)
    for i, hz in enumerate([697, 697, 941]):
        put(note(hz, .11), at("call", 1)-.38+i*.16, .047)
    for i in range(2, 5):
        put(note(310+73*i, .19), at("detail", i), .044)
    steps(at("exit"), at("safe"), .088)
    put(note(523, .45), at("safe", 1), .057)
    put(note(784, .62), at("safe", 1)+.12, .043)
    put(HC.swish(.28, 12), at("close", 1)-.14, .09)
    return HC.lp_fast(fx, 3150)


def mix(path):
    n = TOTAL_FRAMES * (SR//FPS)
    voice = np.zeros(n)
    timing = json.loads((WORK/"voice/timing.json").read_text())
    for line in timing["lines"]:
        x = HC.read_wav(str(WORK/"voice"/Path(line["wav"]).name))
        a = round(line["start"]*SR)
        # 短い台詞（特に「すぐ110番」）の音量差を抑える。
        voice[a:a+len(x)] = x * np.clip(.061 / np.sqrt(np.mean(x*x)), .85, 1.25)
    music = make_bgm2.make(TOTAL, hits=[at("relay"), at("home"), at("wait")])[:n]
    t = np.arange(n)/SR
    level = np.interp(t, [0, at("relief"), at("relay"), at("exit"), at("safe"), TOTAL],
                      [.106, .061, .144, .093, .042, .085])
    audio = voice + effects(n) + music*level
    audio *= np.clip(np.minimum(t/.03, (TOTAL-t)/.065), 0, 1)
    write(path, HC.loudness_to(HC.limiter(audio), -13.7))


if __name__ == "__main__":
    mix(WORK/"out/main.wav")
