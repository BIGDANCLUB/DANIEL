"""DM-010 の音：サービスエリアの環境音、自作の効果音、声。BGM なし。"""
import json, subprocess, wave
from pathlib import Path
import numpy as np
R = 24000; P = Path(".work"); tau = 2 * np.pi
shots = json.loads(Path("shots.json").read_text()); lines = json.loads(Path("timing.json").read_text()); V = np.load(P / "voices.npz")
D = shots[-1]["end"]; N = round(D * R); t = np.arange(N) / R; rng = np.random.default_rng(808)
speech = np.zeros((N, 2)); fx = np.zeros((N, 2))
LV = {"kanamori": .114, "evman": .112}; UP = {"1": .95, "3": .92, "4": .92, "5": .92, "15": .85, "18": .95, "19": .95, "23": 1.08, "25": 1.12, "26": 1.18}
PAN = {"kanamori": .10, "evman": -.10}
def level(x):
    e = (x[:len(x) // 240 * 240].reshape(-1, 240) ** 2).mean(1); return np.sqrt(e[e > np.percentile(e, 93) * .027].mean())
for l in lines:
    x = V[l["n"]].copy(); nx = [k for k in lines if k["start"] > l["start"] and k["start"] < l["end"] - .02]
    if nx:   # かぶせ：後から話す人が聞こえるように、前の声をその瞬間から下げる
        q = np.arange(len(x)) / R + l["start"]; x *= 1 - .62 * np.clip((q - nx[0]["start"] + .05) / .06, 0, 1)
    g = LV[l["who"]] * UP.get(l["n"], 1) / level(x); a = round(l["start"] * R); p = PAN[l["who"]]
    speech[a:a + len(x)] += x[:, None] * g * [1 - p, 1 + p]
# 環境音
def air(rate): c = int(rate * D) + 3; return np.interp(t * rate, np.arange(c), rng.normal(size=c))
amb = np.stack([.021 * air(260) + .012 * air(1100) + .0046 * air(4200) for _ in range(2)], 1)
ph = tau * np.cumsum(27 + .5 * np.sin(1.3 * t)) / R; idle = np.sin(2 * ph) + .5 * np.sin(4 * ph) + .25 * np.sin(6 * ph + 1)
ins = np.zeros(N)
for s in shots:
    if s["name"] in ("kWin", "kFront", "kIn", "kRage", "kClose", "kLean", "eWin", "eFront"): ins += np.clip((t - s["start"]) / .05, 0, 1) - np.clip((t - s["end"]) / .05, 0, 1)
amb = amb * (1 - .5 * ins)[:, None] + (idle * (.0050 + .0085 * ins))[:, None]
def add(at, y, lv, pan=0):
    a = round(at * R); y = y[:max(0, N - a)]; k = min(48, len(y)); y = y.copy(); y[-k:] *= np.linspace(1, 0, k); fx[a:a + len(y)] += lv * y[:, None] * [1 - pan, 1 + pan]
T_ = lambda d: np.arange(round(d * R)) / R
def noise(d, w=1): x = rng.normal(size=round(d * R)); return np.convolve(x, np.ones(w) / np.sqrt(w), "same")
def pas(at, d, lv, pan=0):   # 十字路を車が通りすぎる
    u = T_(d); f = tau * (92 * u - 16 * u * u / d); add(at, (noise(d, 24) * .75 + noise(d, 4) * .16 + .45 * np.sin(f) + .2 * np.sin(2 * f)) * np.sin(np.pi * u / d) ** 2, lv, pan)
for k, at in enumerate(np.arange(.4, D - 1.4, 1.9)): pas(at + rng.uniform(0, .5), rng.uniform(1.6, 2.4), .0070, .5 * (-1) ** k)
S = {}
for s in shots: S.setdefault((s["n"], s["name"]), s)
at = lambda n, name, f=0.: S[n, name]["start"] + f * (S[n, name]["end"] - S[n, name]["start"])
def tick(x, p=1., lv=.030): u = T_(.06); add(x, (np.sin(tau * 1250 * p * u) + .6 * np.sin(tau * 2100 * p * u) + .4 * noise(.06)) * np.exp(-u * 95), lv)
def shutter(x): add(x, noise(.03, 2) * np.exp(-T_(.03) * 120), .075); add(x + .07, noise(.05, 3) * np.exp(-T_(.05) * 90), .060)
def step(x, lv=.045): u = T_(.09); add(x, (noise(.09, 9) * .8 + np.sin(tau * 170 * u)) * np.exp(-u * 48), lv, -.2)
def paper(x, lv=.022): u = T_(.22); add(x, noise(.22, 2) * np.sin(np.pi * u / .22) ** 2 * (.5 + .5 * np.sin(tau * 23 * u) ** 2), lv, .1)
def hit(x, lv=.07): u = T_(.34); add(x, (np.sin(tau * (150 * u - 95 * u * u)) + .35 * noise(.34, 14)) * np.exp(-u * 11), lv)
def pop(x, lv=.035): u = T_(.10); add(x, np.sin(tau * (620 * u + 2600 * u * u)) * np.exp(-u * 30), lv)
def horn(x, d, p=1., lv=.05, pan=0): u = T_(d); add(x, (np.sin(tau * 392 * p * u) + .75 * np.sin(tau * 494 * p * u) + .35 * np.sin(tau * 784 * p * u) + .25 * np.sin(tau * 988 * p * u)) * np.minimum(1, u * 90) * np.minimum(1, (d - u) * 30), lv, pan)
def tone(x, seq, lv=.05, d=.16):
    for k, f in enumerate(seq): u = T_(d * 2.2); add(x + k * d, (np.sin(tau * f * u) + .35 * np.sin(tau * 2 * f * u) + .12 * np.sin(tau * 3 * f * u)) * np.exp(-u * 9) * np.minimum(1, u * 200), lv)
def beep(x, n=5): [add(x + k * .24, np.sin(tau * 1046 * T_(.11)) * np.minimum(1, (.11 - T_(.11)) * 60), .012, .1) for k in range(n)]
beep(.05, 4); pop(at("2", "sign"), .03); hit(at("2", "bay"), .05); [step(at("2", "leave") + .08 + k * .17, .030) for k in range(3)]
u = T_(1.0); add(at("3", "evArrive"), np.sin(tau * (430 * u - 60 * u * u)) * np.sin(np.pi * u) ** 2, .010, .2)        # EVの静かな走る音
tone(at("4", "meter"), [740, 740], .030, .14); hit(at("5", "evBlock") + .1, .045); tick(at("5", "port", .30), .7, .06); tick(at("5", "port", .30) + .07, .5, .07); tone(at("6", "screen") + .05, [784, 988, 1319], .045, .13)
hit(at("7", "sStop") + .02, .07); pop(at("8", "block"), .03); hit(at("8", "sRage"), .05); hit(at("9", "sLook"), .05); hit(at("10", "peek"), .045); tone(at("11", "screen") + .02, [988, 988], .025, .10); [tick(at("11", "sMid") + .15 + k * .13, 1.2, .02) for k in range(6)]; pop(at("13", "paint"), .035); hit(at("17b", "kRage"), .06)
[step(at("14", "eWalk") + .25 + k * .24, .028) for k in range(3)]; q = at("15", "screen"); w = at("15", "screen", 1) - q; [tick(q + w * k / 12, 1.5, .020) for k in range(12)]
tone(at("16", "screen") + .03, [1047, 1319, 1568, 2093], .045, .11); hit(at("17", "kFront"), .05); pop(at("18", "eSoft"), .03); pop(at("19", "eGift"), .03); hit(at("20", "kLean"), .055)
[tick(at("21", "kFront") + .1 + k * .25, 1, .03) for k in range(5)]; hit(at("22", "kRage"), .06); hit(at("23", "sPoint"), .055); pop(at("23", "irony"), .04); pop(at("24", "crowd"), .03); hit(at("25", "sFist"), .06); hit(at("26", "sSky"), .07)
def crow(x, lv=.035):   # カラス
    for k in range(2): u = T_(.34); f = 560 + 90 * np.sin(np.pi * u / .34); y = np.sign(np.sin(tau * np.cumsum(f) / R)) * .5 + .5 * np.sin(tau * np.cumsum(f * 1.5) / R) + .5 * noise(.34, 3); add(x + k * .46, y * np.sin(np.pi * u / .34) ** 1.2, lv, .4 - .2 * k)
crow(D - 1.05, .020)
knee = .30; mag = np.abs(speech); speech = np.sign(speech) * np.where(mag > knee, knee + (1 - np.exp(-(mag - knee) / .22)) * .22, mag)   # 怒鳴り声の山をまるめる
x = amb + fx + speech; x = .89 * np.tanh(x / .89)
with wave.open(str(P / "stereo.wav"), "wb") as w: w.setparams((2, 2, R, 0, "NONE", "")); w.writeframes((x * 32767).astype("<i2").tobytes())
db = lambda y: round(float(10 * np.log10((y * y).mean() + 1e-12)), 1); print("speech", db(speech), "amb", db(amb), "fx", db(fx))
def norm(f, out):
    g = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-y", "-i", str(P / "stereo.wav"), "-af", f, "-ar", "48000", *out], stderr=subprocess.PIPE, text=True, check=True).stderr; return json.loads(g[g.rfind("{"):])
F = "loudnorm=I=-14:TP=-2.8:LRA=11:print_format=json"; a = norm(F, ["-f", "null", "-"])
b = norm(F + ":" + ":".join(f"measured_{k}={a['input_' + k]}" for k in ("i", "lra", "tp", "thresh")) + ":offset=" + a["target_offset"] + ":linear=true,alimiter=limit=0.7:attack=1:release=50:level=false:latency=1", ["-c:a", "pcm_s24le", str(P / "mix.wav")])
print(b["output_i"], b["output_tp"])
