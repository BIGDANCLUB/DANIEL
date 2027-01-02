"""DM-026 の音：町の道の環境音、自作の効果音、声。BGM なし。"""
import json, subprocess, wave
from pathlib import Path
import numpy as np
R = 24000; P = Path(".work"); tau = 2 * np.pi
shots = json.loads(Path("shots.json").read_text()); lines = json.loads(Path("timing.json").read_text()); V = np.load(P / "voices.npz")
D = shots[-1]["end"]; N = round(D * R); t = np.arange(N) / R; rng = np.random.default_rng(808)
speech = np.zeros((N, 2)); fx = np.zeros((N, 2))
LV = {"kanamori": .112, "minase": .112, "otoko": .108, "onna": .108, "taiko": .108, "police": .110, "clerk": .110, "trucker": .108, "staff": .108}; UP = {"22": .90, "23": .84}
PAN = {"kanamori": 0, "minase": .05, "otoko": .10, "onna": .10, "taiko": -.10, "police": -.05, "clerk": -.05, "trucker": .10, "staff": .05}
def level(x):
    e = (x[:len(x) // 240 * 240].reshape(-1, 240) ** 2).mean(1); return np.sqrt(e[e > np.percentile(e, 93) * .027].mean())
for l in lines:
    x = V[l["n"]].copy(); nx = [k for k in lines if k["start"] > l["start"] and k["start"] < l["end"] - .02]
    if nx:   # かぶせ：後から話す人が聞こえるように、前の声をその瞬間から下げる
        q = np.arange(len(x)) / R + l["start"]; x *= 1 - .62 * np.clip((q - nx[0]["start"] + .05) / .06, 0, 1)
    if l["who"] == "hoso":   # 放送室の画では生の声、外の画では、スピーカーから聞こえる声（高い音と低い音を切り、園の建物に反射させる）
        F = np.fft.rfft(x, len(x) + R // 2); f = np.fft.rfftfreq(len(x) + R // 2, 1 / R); y = np.fft.irfft(F * np.clip((f - 320) / 220, 0, 1) * np.clip((4600 - f) / 1200, 0, 1))[:len(x)]; y /= np.abs(y).max(); y = np.tanh(y * 2.0) / 2.0
        for d, q in ((.075, .20), (.17, .11)): y[int(d * R):] += q * y[:-int(d * R)]
        y *= level(x) / level(y); q = np.arange(len(x)) / R + l["start"]; out = np.zeros(len(x))
        for s in shots:
            if s["n"] == l["n"] and not s["name"].startswith("room"): out += np.clip((q - s["start"]) / .02, 0, 1) - np.clip((q - s["end"]) / .02, 0, 1)
        out = np.clip(out, 0, 1); x = x * (1 - out) + y * out
    g = LV[l["who"]] * UP.get(l["n"], 1) / level(x); a = round(l["start"] * R); p = PAN[l["who"]]
    speech[a:a + len(x)] += x[:, None] * g * [1 - p, 1 + p]
# 環境音
def air(rate): c = int(rate * D) + 3; return np.interp(t * rate, np.arange(c), rng.normal(size=c))
amb = np.stack([.021 * air(260) + .012 * air(1100) + .0046 * air(4200) for _ in range(2)], 1)
def add(at, y, lv, pan=0):
    a = round(at * R); y = y[:max(0, N - a)]; k = min(48, len(y)); y = y.copy(); y[-k:] *= np.linspace(1, 0, k); fx[a:a + len(y)] += lv * y[:, None] * [1 - pan, 1 + pan]
T_ = lambda d: np.arange(round(d * R)) / R
def noise(d, w=1): x = rng.normal(size=round(d * R)); return np.convolve(x, np.ones(w) / np.sqrt(w), "same")
def pas(at, d, lv, pan=0):   # 十字路を車が通りすぎる
    u = T_(d); f = tau * (92 * u - 16 * u * u / d); add(at, (noise(d, 24) * .75 + noise(d, 4) * .16 + .45 * np.sin(f) + .2 * np.sin(2 * f)) * np.sin(np.pi * u / d) ** 2, lv, pan)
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
# 効果音：猫ミーム動画の音（ユーザーから。../../se/ と README）。ゲーム・テレビ・アニメから取った音は使わない
SE = Path("../../se"); used = {}
def se(name, x, lv=.10, sec=None, pan=0, skip=0.):      # lv＝いちばん大きい所の強さ。sec＝切る長さ
    f = next(SE.glob(name + ".*")); y = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(f), "-ar", str(R), "-ac", "1", "-f", "s16le", "-"]), "<i2") / 32768.
    e = np.sqrt((np.pad(y, (0, -len(y) % 240)).reshape(-1, 240) ** 2).mean(1)); a = int(np.flatnonzero(e > e.max() * .05)[0]) * 240; y = y[a + int(skip * R):].copy()
    if sec: y = y[:int(sec * R)]
    k = min(len(y) // 2, int(.10 * R)); y[-k:] *= np.linspace(1, 0, k); e = np.sqrt(np.convolve(y * y, np.ones(1200) / 1200, "same")); add(max(0, x), y / e.max(), lv, pan); used[f.name] = used.get(f.name, 0) + 1
V0 = {l["n"]: l for l in lines}; st = lambda n: V0[n]["start"]; en = lambda n: V0[n]["end"]
def clang(x, lv=.05):      # 空き缶がころがる
    for k, d in enumerate((0, .13, .23, .30, .36)): u = T_(.22); add(x + d, (np.sin(tau * 2310 * u) + .7 * np.sin(tau * 3480 * u) + .5 * np.sin(tau * 5170 * u)) * np.exp(-u * 26), lv * .72 ** k, .1)
def knock(x, lv=.07): u = T_(.12); add(x, (np.sin(tau * 310 * u) + .5 * noise(.12, 8)) * np.exp(-u * 45), lv, .2)
def screech(x, d, lv=.030, pan=0): u = T_(d); f = 1180 - 260 * u / d + 26 * np.sin(tau * 37 * u); add(x, (np.sin(tau * np.cumsum(f) / R) * (.6 + .4 * rng.random(len(u))) + .5 * np.sin(tau * np.cumsum(f * 1.51) / R) + .5 * noise(d, 3)) * np.minimum(1, u * 60) * np.minimum(1, (d - u) * 9), lv, pan)
# 模型の車を「ぽん」と置く音（1台ずつ、小さく。声の頭 0.35 秒は鳴らさない）
def tok(x, lv=.016, p=1., pan=0): u = T_(.09); add(x, (np.sin(tau * (300 * p * u - 700 * u * u)) + .5 * np.sin(tau * 940 * p * u) * np.exp(-u * 60) + .25 * noise(.09, 5)) * np.exp(-u * 55), lv, pan)
def engine(x, d, lv=.03, f0=38, f1=26): u = T_(d); f = tau * np.cumsum(f0 + f1 * np.minimum(1, u / .7)) / R; add(x, (np.sin(f) + .6 * np.sin(2 * f) + .3 * np.sin(3 * f) + .25 * noise(d, 20)) * np.minimum(1, u * 9) * np.minimum(1, (d - u) * 5), lv)
def motor(x, d, lv=.016): u = T_(d); add(x, (np.sin(tau * 210 * u) + .5 * np.sin(tau * 423 * u) + .2 * noise(d, 6)) * np.minimum(1, u * 20) * np.minimum(1, (d - u) * 14), lv, .1)
def beep(x, f=1320, d=.12, lv=.022): u = T_(d); add(x, np.sin(tau * f * u) * np.minimum(1, u * 200) * np.minimum(1, (d - u) * 60), lv, -.1)


# 場面の音
engine(0, 1.9, .016, 44, -12); knock(st("2") + .55, .050); knock(st("2") + 1.0, .045); knock(st("2") + 1.45, .040)        # 車をポンポンたたく
engine(st("4") - .05, 2.9, .034, 30, -8); add(en("4") - .25, noise(.55, 2) * np.exp(-T_(.55) * 7), .030)                 # トラックが来て、プシューと止まる
add(st("5") + .35, noise(.75, 3) * np.sin(np.pi * T_(.75) / .75), .018); tick(at("5", "rest") + .05, .7, .020)          # カーテンと札
for z in np.arange(at("11", "dial"), at("11", "dial") + .9, .45): tick(z, .8, .012)
for n, name in (("13", "bed"), ("16", "bed")): u = T_(1.0); add(at(n, name), noise(1.0, 26) * (.55 + .45 * np.sin(tau * 27 * u)) * np.sin(np.pi * u) ** 2, .012)   # 寝息
engine(st("18") - .05, 1.2, .016, 46, -10)
for z in (st("7") + .2, st("10") + .4, st("19") + .3): pas(z, 1.9, .014, .3)
# 数は1話で15回くらいまで。話の節目だけ
se("short_start_chirin", .02, .030, .9); se("question_hatena_maou", st("2") - .02, .026, .5); se("pikon", st("5") + 1.25, .024, .6); se("doon_heavy", at("6", "sFront") - .03, .050, .9); se("whoosh_shu", st("7") - .05, .032, .6)
se("shock_piano", at("10", "kTime") - .02, .042, .9); se("mokugyo_pokupoku", at("11", "count") + .05, .024, 1.0); se("chiin_01", st("12") + .05, .040, 1.3); se("sparkle_kirakira_01", st("13") + .05, .026, 1.0)
se("boing_fail", at("15", "cones") + .02, .030, .6); se("tsukkomi_bishi", st("17") + .05, .034, .4); se("hatena_mono_tilt", st("18") + .05, .026, .6); se("pinpoon_correct", at("20", "sign2") + .05, .020, .7); se("whoosh_shu", at("23", "end") - .05, .036, .6); se("doon_heavy", at("23", "end") + .55, .050, 1.1)
print("効果音", sum(used.values()), "回", len(used), "種類")
q = np.sqrt((np.pad(speech[:, 0], (0, -N % 240)).reshape(-1, 240) ** 2).mean(1)); act = np.clip(np.convolve(np.minimum(1, q / .05), np.hanning(25) / 12, "same"), 0, 1)
fx *= (1 - .40 * np.interp(t * 100, np.arange(len(act)), act))[:, None]        # セリフの間は効果音を下げる
knee = .30; mag = np.abs(speech); speech = np.sign(speech) * np.where(mag > knee, knee + (1 - np.exp(-(mag - knee) / .22)) * .22, mag)   # 怒鳴り声の山をまるめる
x = amb + fx + speech; x = .89 * np.tanh(x / .89)
with wave.open(str(P / "stereo.wav"), "wb") as w: w.setparams((2, 2, R, 0, "NONE", "")); w.writeframes((x * 32767).astype("<i2").tobytes())
db = lambda y: round(float(10 * np.log10((y * y).mean() + 1e-12)), 1); print("speech", db(speech), "amb", db(amb), "fx", db(fx))
def norm(f, out):
    g = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-y", "-i", str(P / "stereo.wav"), "-af", f, "-ar", "48000", *out], stderr=subprocess.PIPE, text=True, check=True).stderr; return json.loads(g[g.rfind("{"):])
F = "loudnorm=I=-14:TP=-2.8:LRA=11:print_format=json"; a = norm(F, ["-f", "null", "-"])
b = norm(F + ":" + ":".join(f"measured_{k}={a['input_' + k]}" for k in ("i", "lra", "tp", "thresh")) + ":offset=" + a["target_offset"] + ":linear=true,alimiter=limit=0.7:attack=1:release=50:level=false:latency=1", ["-c:a", "pcm_s24le", str(P / "mix.wav")])
print(b["output_i"], b["output_tp"])
