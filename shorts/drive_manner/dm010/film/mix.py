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
# 効果音：猫ミーム動画の音（ユーザーから。../../se/ と README）。ゲーム・テレビ・アニメから取った音は使わない
SE = Path("../../se"); used = {}
def se(name, x, lv=.10, sec=None, pan=0, skip=0.):      # lv＝いちばん大きい所の強さ。sec＝切る長さ
    f = next(SE.glob(name + ".*")); y = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(f), "-ar", str(R), "-ac", "1", "-f", "s16le", "-"]), "<i2") / 32768.
    e = np.sqrt((np.pad(y, (0, -len(y) % 240)).reshape(-1, 240) ** 2).mean(1)); a = int(np.flatnonzero(e > e.max() * .05)[0]) * 240; y = y[a + int(skip * R):].copy()
    if sec: y = y[:int(sec * R)]
    k = min(len(y) // 2, int(.10 * R)); y[-k:] *= np.linspace(1, 0, k); e = np.sqrt(np.convolve(y * y, np.ones(1200) / 1200, "same")); add(max(0, x), y / e.max(), lv, pan); used[f.name] = used.get(f.name, 0) + 1
V0 = {l["n"]: l for l in lines}; st = lambda n: V0[n]["start"]; en = lambda n: V0[n]["end"]
[step(at("2", "leave") + .10 + k * .47, .020) for k in range(2)]; [step(at("14", "eWalk") + .12 + k * .47, .020) for k in range(2)]
se("short_start_chirin", 0, .070, 1.0); se("car_brake", at("1", "arrive") + .25, .035, .7)
se("pikon", at("2", "sign"), .090); se("shine_kiraan_maou", at("2", "kFront"), .070); se("sit_cute_chokon", at("2", "leave") + .05, .080)
se("question_hatena_maou", at("3", "eWin") - .05, .090); se("pc_warning", at("4", "meter"), .070, .6); se("deflate_hyororo", at("4", "bay"), .040, .7)
se("whoosh_shu", at("5", "evBlock") + .10, .080); se("spo", at("5", "port", .30) - .02, .085); se("power_up", at("6", "screen"), .080, 1.0)
se("sparkle_kirakira_01", at("14", "eClose"), .045, .9)
se("explosion_chudoon", at("7", "sStop"), .100, 1.35); se("doon_heavy", at("8", "block"), .085, 1.1); se("shock_piano", at("8", "sRage"), .034, 1.0)
se("jan", at("9", "sLook"), .070, .9); se("hatena_mono_tilt", at("10", "peek"), .070, .8); se("chiin_01", at("10", "evEmpty"), .080, 1.0)
se("quiz_den", at("11", "screen"), .100, .7); se("mokugyo_pokupoku", at("11", "sMid"), .060, 1.0)
se("pikon", at("13", "paint"), .090); se("boing_fail", at("13", "sMid"), .075, .8)
se("thinking_time", st("15"), .055, en("15") - st("15"))
se("pinpoon_correct", at("16", "screen"), .070, .8)
se("cuckoo_pappo", at("17", "shopView"), .070); se("question_mark_pop_confused_huh", at("17", "kFront"), .070); se("rumble_gogogo", at("17b", "kRage"), .050, 1.2)
se("sparkle_kirakira_01", at("18", "eSoft"), .060, 1.6); se("spring_byoin", at("18", "eSoftClose"), .050); se("xylophone_transition", at("19", "eGift"), .080); se("sit_cute_chokon", at("19", "eGiftClose"), .080)
se("cuckoo_clock", at("20", "kLean"), .075); se("chiin_01", at("20", "evEmpty"), .070, .9); se("taiko_don", at("20b", "kLean"), .075, .8); se("chiin_01", at("20b", "shopView") + .25, .055, .9)
se("tear_drop", at("21", "kFront"), .080); se("shock_piano", at("21", "kClose"), .050, .9); se("taiko_dodon_01", at("22", "kRage"), .060, .6)
se("shakiin_01", at("23", "sPoint"), .090, 1.0); se("hyoshigi_01", at("24", "sNod"), .090); se("shine_kiraan_maou", at("24", "sSmug"), .070)
se("taiko_don", at("25", "sFist"), .085, .8); se("explosion_bokaan", at("26", "sSky"), .055, 1.0)
c26 = [c for c in json.loads(Path("captions.json").read_text()) if c["art"] == "result"][0]["start"]; se("tsukkomi_bishi", c26, .110); se("chin_bell_failure_sad_ending", en("26") + .02, .080, .92)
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
