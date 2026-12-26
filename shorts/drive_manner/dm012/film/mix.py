"""DM-012 の音：スーパーの駐車場の環境音、自作の効果音、声。BGM なし。"""
import json, subprocess, wave
from pathlib import Path
import numpy as np
R = 24000; P = Path(".work"); tau = 2 * np.pi
shots = json.loads(Path("shots.json").read_text()); lines = json.loads(Path("timing.json").read_text()); V = np.load(P / "voices.npz")
D = shots[-1]["end"]; N = round(D * R); t = np.arange(N) / R; rng = np.random.default_rng(808)
speech = np.zeros((N, 2)); fx = np.zeros((N, 2))
LV = {"tokuda": .112, "clerk": .108, "manager": .110, "guest": .106, "machine": .100}; UP = {"27": 1.08, "29": .95}
PAN = {"tokuda": .05, "clerk": -.12, "manager": -.06, "guest": .12, "machine": .15}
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
    if s["name"] in ("carT", "carTside", "gFront"): ins += np.clip((t - s["start"]) / .05, 0, 1) - np.clip((t - s["end"]) / .05, 0, 1)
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
# 効果音：猫ミーム動画の音（ユーザーから。../../se/ と README）。ゲーム・テレビ・アニメから取った音は使わない
SE = Path("../../se"); used = {}
def se(name, x, lv=.10, sec=None, pan=0, skip=0.):      # lv＝いちばん大きい所の強さ。sec＝切る長さ
    f = next(SE.glob(name + ".*")); y = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(f), "-ar", str(R), "-ac", "1", "-f", "s16le", "-"]), "<i2") / 32768.
    e = np.sqrt((np.pad(y, (0, -len(y) % 240)).reshape(-1, 240) ** 2).mean(1)); a = int(np.flatnonzero(e > e.max() * .05)[0]) * 240; y = y[a + int(skip * R):].copy()
    if sec: y = y[:int(sec * R)]
    k = min(len(y) // 2, int(.10 * R)); y[-k:] *= np.linspace(1, 0, k); e = np.sqrt(np.convolve(y * y, np.ones(1200) / 1200, "same")); add(max(0, x), y / e.max(), lv, pan); used[f.name] = used.get(f.name, 0) + 1
V0 = {l["n"]: l for l in lines}; st = lambda n: V0[n]["start"]; en = lambda n: V0[n]["end"]
[step(at("3", "pass") + .12 + k * .50, .020) for k in range(2)]
def keys(a, b, lv=.012):      # 猛烈な入力の音
    x = a
    while x < b: tick(x, 1.5 + rng.uniform(-.2, .2), lv); x += rng.uniform(.055, .085)
for n in ("16", "18", "20"): keys(st(n), en(n))
# 数は1話で15回くらいまで。話の節目だけ
se("pinpoon_correct", st("2") + .02, .055, .8); se("sparkle_kirakira_01", at("4", "tTill"), .050, 1.2); se("cuckoo_pappo", at("8", "theCar"), .055)
se("quiz_den", at("10", "sign"), .070, .7); se("whoosh_shu", st("12"), .070, .5); se("boing_fail", st("13") + .1, .060, .8); se("shakiin_01", st("15") + .42 * (en("15") - st("15")), .080, .9)
se("tsukkomi_bishi", at("21", "theCar"), .080, .6); se("spo", at("24", "carT", .5), .060); se("pc_warning", at("25", "machine"), .040, .7); se("explosion_chudoon", at("26", "machine"), .085, 1.2)
se("explosion_bokaan", at("27", "carTside", .1), .045, .9); se("chin_bell_failure_sad_ending", en("29") + .02, .080, .92)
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
