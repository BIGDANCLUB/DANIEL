"""DM-008 の音：住宅地の環境音、自作の効果音、声、#8 から続く泣き声。BGM なし。"""
import json, subprocess, wave
from pathlib import Path
import numpy as np
R = 24000; P = Path(".work"); tau = 2 * np.pi
shots = json.loads(Path("shots.json").read_text()); lines = json.loads(Path("timing.json").read_text()); V = np.load(P / "voices.npz")
D = shots[-1]["end"]; N = round(D * R); t = np.arange(N) / R; rng = np.random.default_rng(808)
speech = np.zeros((N, 2)); cry = np.zeros((N, 2)); fx = np.zeros((N, 2))
LV = {"kirara": .120, "police": .108, "minase": .110}; UP = {"01": 1.06, "05": 1.10, "07": 1.06, "09": 1.05, "12": 1.10, "14a": 1.12, "14b": .90, "11": 1.28, "15": 1.22, "17": 1.05, "19": 1.14, "21": 1.12, "22": 1.40, "23": 1.14, "25": 1.12, "26": 1.22, "27": 1.42, "28": 1.14}
PAN = {"kirara": -.10, "police": .10, "minase": 0}
def level(x):
    e = (x[:len(x) // 240 * 240].reshape(-1, 240) ** 2).mean(1); return np.sqrt(e[e > np.percentile(e, 93) * .027].mean())
for l in lines:
    if l["who"] == "child": continue
    x = V[l["n"]]; g = LV[l["who"]] * UP.get(l["n"].zfill(2), 1) / level(x); a = round(l["start"] * R); p = PAN[l["who"]]
    speech[a:a + len(x)] += x[:, None] * g * [1 - p, 1 + p]
# 泣き声：続く音を下に敷き、セリフの間は小さく、#8・#18・#24 で前に出す
def raw(f): return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", f, "-ar", str(R), "-ac", "1", "-f", "s16le", "-"]), "<i2") / 32768.
peaks = [l for l in lines if l["who"] == "child"]; a0 = peaks[0]["start"]; bed = raw("../audio/cry/bed.wav"); bed = bed / level(bed)
n = N - round(a0 * R); print("bed", round(len(bed) / R, 1), "need", round(n / R, 1)); assert len(bed) >= n - R, "bed too short"
env = np.sqrt(np.convolve(bed * bed, np.hanning(9601) / 4800, "same")) + .03; bed = bed / env ** .75; bed /= level(bed)  # 息つぎの間も途切れないように、小さい所を持ち上げる
bed = np.pad(bed, (0, max(0, n - len(bed))))[:n]; tb = t[-n:]
pw = np.sqrt((np.pad(speech[:, 0], (0, -N % 240)).reshape(-1, 240) ** 2).mean(1)); act = np.clip(np.convolve(np.minimum(1, pw / .03), np.hanning(91) / 45, "same"), 0, 1)
duck = np.interp(tb * 100, np.arange(len(act)), act); inside = np.zeros(n); mute = np.ones(n)
for s in shots:
    if s["name"].startswith("driver"): inside += np.clip((tb - s["start"]) / .05, 0, 1) - np.clip((tb - s["end"]) / .05, 0, 1)
for l in peaks: mute -= np.clip((tb - l["start"] + .04) / .08, 0, 1) - np.clip((tb - l["end"] + .42) / .4, 0, 1)
low = np.convolve(bed, np.hanning(17) / 8, "same")
b = (bed * (1 - .8 * inside) + low * .8 * inside) * (.058 - .018 * duck) * np.clip(mute, 0, 1) * (1 - .5 * inside)
quiet = np.zeros(n)          # つぶやきの間は、泣き声をもう一段下げる
for l in lines:
    if l["n"].lstrip("0") in ("11", "15", "22", "25", "27"): quiet += np.clip((tb - l["start"] + .10) / .12, 0, 1) - np.clip((tb - l["end"] - .02) / .15, 0, 1)
b = b * (1 - .55 * np.clip(quiet, 0, 1))
cry[-n:] += b[:, None] * [1.05, .95]
for l in peaks:
    x = raw("../audio/" + l["file"]); lo, hi = l["trim10ms"]; x = x[lo * 240:hi * 240].copy(); k = 240; x[:k] *= np.linspace(0, 1, k); r = round(.42 * R); x[-r:] *= np.linspace(1, .12, r)
    a = round(l["start"] * R); x = .6 * x + .4 * np.convolve(x, np.hanning(9)[1:-1] / 4, "same"); cry[a:a + len(x)] += (x / level(x) * .063)[:, None]  # 高い音を少しやわらげる
# 環境音
def air(rate): c = int(rate * D) + 3; return np.interp(t * rate, np.arange(c), rng.normal(size=c))
amb = np.stack([.0135 * air(260) + .0085 * air(1100) + .0034 * air(4200) for _ in range(2)], 1)
ph = tau * np.cumsum(27 + .5 * np.sin(1.3 * t)) / R; idle = np.sin(2 * ph) + .5 * np.sin(4 * ph) + .25 * np.sin(6 * ph + 1)
ins = np.zeros(N)
for s in shots:
    if s["name"].startswith("driver") or s["name"] == "pov": ins += np.clip((t - s["start"]) / .05, 0, 1) - np.clip((t - s["end"]) / .05, 0, 1)
amb = amb * (1 - .5 * ins)[:, None] + (idle * (.0022 + .0042 * ins))[:, None]
def add(at, y, lv, pan=0):
    a = round(at * R); y = y[:max(0, N - a)]; k = min(48, len(y)); y = y.copy(); y[-k:] *= np.linspace(1, 0, k); fx[a:a + len(y)] += lv * y[:, None] * [1 - pan, 1 + pan]
T_ = lambda d: np.arange(round(d * R)) / R
def noise(d, w=1): x = rng.normal(size=round(d * R)); return np.convolve(x, np.ones(w) / np.sqrt(w), "same")
def bird(at, f, pan):
    for k in range(3): u = T_(.085); add(at + k * .125, np.sin(tau * (f * u + 1900 * u * u * (1 - 2 * (k % 2)))) * np.sin(np.pi * u / .085) ** 2, .0085, pan)
for k, at in enumerate(np.arange(.9, D - .6, 3.7)): bird(at + rng.uniform(0, 1.2), 3100 + 260 * (k % 3), .5 * (-1) ** k)
S = {}
for s in shots: S.setdefault((s["n"], s["name"]), s)
at = lambda n, name, f=0.: S[n, name]["start"] + f * (S[n, name]["end"] - S[n, name]["start"])
def tick(x, p=1., lv=.030): u = T_(.06); add(x, (np.sin(tau * 1250 * p * u) + .6 * np.sin(tau * 2100 * p * u) + .4 * noise(.06)) * np.exp(-u * 95), lv)
def shutter(x): add(x, noise(.03, 2) * np.exp(-T_(.03) * 120), .075); add(x + .07, noise(.05, 3) * np.exp(-T_(.05) * 90), .060)
def step(x, lv=.045): u = T_(.09); add(x, (noise(.09, 9) * .8 + np.sin(tau * 170 * u)) * np.exp(-u * 48), lv, -.2)
def paper(x, lv=.022): u = T_(.22); add(x, noise(.22, 2) * np.sin(np.pi * u / .22) ** 2 * (.5 + .5 * np.sin(tau * 23 * u) ** 2), lv, .1)
def hit(x, lv=.07): u = T_(.34); add(x, (np.sin(tau * (150 * u - 95 * u * u)) + .35 * noise(.34, 14)) * np.exp(-u * 11), lv)
def pop(x, lv=.035): u = T_(.10); add(x, np.sin(tau * (620 * u + 2600 * u * u)) * np.exp(-u * 30), lv)
u = T_(1.0); add(0, (noise(1.0, 40) * .5 + np.sin(tau * (70 * u - 14 * u * u))) * np.exp(-u * 2.2), .020)
for q in np.arange(at("2", "sign") + .05, at("3", "check") - .05, .36): tick(q, 1.0 if round((q - at("2", "sign")) / .36) % 2 else .82)
hit(at("2", "sign"), .055); shutter(at("4", "photo", .30)); shutter(at("4", "photo", .72)); paper(at("4", "mark", .1)); pop(at("4", "mark", .02), .02)
for k in range(5): step(at("5", "entry", .08) + k * .27)
paper(at("6a", "overP", .1), .014)
for n_, nm in (("9", "finger"), ("23", "finger")): hit(at(n_, nm), .085)
for n_, nm in (("7", "angry"), ("12", "angry"), ("19", "angry"), ("21", "angry"), ("26", "angry")): hit(at(n_, nm), .045)
pop(at("17", "site") + .05); pop(at("22", "copNear"), .03); paper(at("13", "writing", .2)); paper(at("14b", "pair", .3), .014)
u = T_(1.3); add(at("28", "pair"), noise(1.3, 30) * np.sin(np.pi * u / 1.3) ** 1.5, .018); hit(at("28", "pair"), .075)
u = T_(.34); add(at("28", "end", .35), (np.sin(tau * 392 * u) + .7 * np.sin(tau * 494 * u) + .3 * np.sin(tau * 988 * u)) * np.minimum(1, u * 90) * np.minimum(1, (.34 - u) * 30), .016)
e_ = 10 * np.log10((cry[-n:, 0][:n // 6000 * 6000].reshape(-1, 6000) ** 2).mean(1) + 1e-9); print("cry per 0.25s: p5", np.percentile(e_, 5).round(1), "median", np.median(e_).round(1), "p95", np.percentile(e_, 95).round(1))
knee = .30; mag = np.abs(speech); speech = np.sign(speech) * np.where(mag > knee, knee + (1 - np.exp(-(mag - knee) / .22)) * .22, mag)   # 怒鳴り声の山をまるめる
x = amb + fx + speech + cry; x = .89 * np.tanh(x / .89)
with wave.open(str(P / "stereo.wav"), "wb") as w: w.setparams((2, 2, R, 0, "NONE", "")); w.writeframes((x * 32767).astype("<i2").tobytes())
db = lambda y: round(float(10 * np.log10((y * y).mean() + 1e-12)), 1); print("speech", db(speech), "cry", db(cry[-n:]), "amb", db(amb), "fx", db(fx))
def norm(f, out):
    g = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-y", "-i", str(P / "stereo.wav"), "-af", f, "-ar", "48000", *out], stderr=subprocess.PIPE, text=True, check=True).stderr; return json.loads(g[g.rfind("{"):])
F = "loudnorm=I=-14:TP=-2.8:LRA=11:print_format=json"; a = norm(F, ["-f", "null", "-"])
b = norm(F + ":" + ":".join(f"measured_{k}={a['input_' + k]}" for k in ("i", "lra", "tp", "thresh")) + ":offset=" + a["target_offset"] + ":linear=true,alimiter=limit=0.7:attack=1:release=50:level=false:latency=1", ["-c:a", "pcm_s24le", str(P / "mix.wav")])
print(b["output_i"], b["output_tp"])
