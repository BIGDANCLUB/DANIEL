"""DM-023 の音：森の神社の環境音（風・小鳥）、自作の効果音、声。BGM なし。"""
import json, subprocess, wave
from pathlib import Path
import numpy as np
R = 24000; P = Path(".work"); tau = 2 * np.pi
shots = json.loads(Path("shots.json").read_text()); lines = json.loads(Path("timing.json").read_text()); V = np.load(P / "voices.npz")
D = shots[-1]["end"]; N = round(D * R); t = np.arange(N) / R; rng = np.random.default_rng(808)
speech = np.zeros((N, 2)); fx = np.zeros((N, 2))
LV = {"kanamori": .112, "priest": .110, "mikoa": .108, "mikob": .108}; UP = {"28": 1.08}
PAN = {"kanamori": 0, "priest": 0, "mikoa": -.08, "mikob": .08}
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
def chirp(x, lv=.010, pan=0):      # 小鳥
    for k in range(3): u = T_(.09); add(x + .13 * k, np.sin(tau * (3300 * u + 9000 * u * u - 52000 * u ** 3)) * np.sin(np.pi * u / .09) ** 2, lv, pan)
for k, x in enumerate(np.arange(1.1, D - 2, 3.7)):
    if not 35 < x < 38: chirp(x + rng.uniform(0, 1), .007, .6 * (-1) ** k)
def flap(x, lv=.030): 
    for k in range(9): u = T_(.05); add(x + .055 * k, noise(.05, 6) * np.sin(np.pi * u / .05) ** 2, lv * .9 ** k, -.4 + .05 * k)
def wheels(x, d, lv=.018): u = T_(d); add(x, noise(d, 10) * (.6 + .4 * np.sign(np.sin(tau * 9 * u))) * np.minimum(1, u * 20) * np.minimum(1, (d - u) * 10), lv, .2)
wheels(at("4def bell(x, lv=.030):      # 大きな鈴：がらん、がらん
    for k, d in enumerate((0, .24, .47)): 
        for h in range(7): u = T_(.16); add(x + d + .022 * h, (np.sin(tau * (1180 + 70 * (h % 3)) * u) + .6 * np.sin(tau * (1960 + 90 * (h % 2)) * u) + .3 * noise(.16, 3)) * np.exp(-u * 24), lv * .84 ** k * (1 - .1 * h), .1)
def clap(x, lv=.075): u = T_(.09); add(x, noise(.09, 3) * np.exp(-u * 60), lv)
def chain(x, lv=.030):
    for k in range(6): u = T_(.10); add(x + .045 * k, (np.sin(tau * (2600 + 340 * (k % 3)) * u) + .6 * np.sin(tau * 4100 * u) + .3 * noise(.10, 2)) * np.exp(-u * 45), lv * (1 - .1 * k), 0)
bell(.06); clap(st("1") + .78, .050) if 0 else None
def steps(a, b, gap, lv, pan=0):
    for q in np.arange(a, b, gap): step(q, lv)
wheels(at("5", "kLeave") + .15, en("5") - at("5", "kLeave"), .016); steps(at("5", "kLeave") + .3, en("5"), .47, .022); steps(at("9", "kBags") + .1, st("10") + .35, .49, .024)
steps(st("13") - .75, st("13") + .3, .27, .026); steps(st("15") - 1.0, st("15") + .1, .29, .020); knock(st("12") + 1.0, .045); chain(at("19", "lock") + .02, .036); knock(at("28", "kYell") + .42, .060)
# 数は1話で15回くらいまで。話の節目だけ
se("pikon", st("2") + .06, .036, .6); se("sparkle_kirakira_01", at("6", "manju"), .032, .8); se("hyoshigi_01", at("7", "lotEmpty"), .042, .6); se("xylophone_transition", at("9", "kBags"), .036, .9)
se("shock_piano", st("11") + .02, .048, .9); se("whoosh_shu", st("13") - .02, .030, .5); se("jan", at("17", "signBig"), .036, .8); se("shakiin_01", at("19", "lock") + .06, .034, .7)
se("quiz_den", st("21") + .04, .034, .5); se("mokugyo_pokupoku", at("23", "trip"), .038, .8); se("tear_drop", st("25") + .05, .032, .5); se("pinpoon_correct", at("27", "station"), .032, .7)
se("explosion_chudoon", at("28", "kYell") + .02, .046, .9); se("chin_bell_failure_sad_ending", en("28") - .02, .060, 1.6)
 sum(used.values()), "回", len(used), "種類")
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
