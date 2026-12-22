# -*- coding: utf-8 -*-
"""MAP 版の音：読み上げ＋効果音＋BGM。時刻は out/timeline.json。
出力: out/mix.wav, out/stems/{voice,bgm,sfx}.wav, out/cues_used.json"""
import json, os, subprocess, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT.parent / "video/tools"))
import audio_mix as am
SR, OUT = am.SR, ROOT / "out"
sys.stdout.reconfigure(encoding="utf-8")
BGM_DIR = Path(os.environ.get("TOKAIDO_BGM_DIR", "bgm"))
SONG = "著作権フリー BGM ジャズ 「Purple」（ピアノ、アップテンポ）.mp3"
BGM_LUFS, END_FADE = -31.0, 2.5

def dec(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True)
    if r.returncode: sys.exit(f"読み込めません: {p}")
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()

def trim(a):
    i = np.nonzero(np.abs(a).max(axis=1) > am.db(-50.0))[0]
    return a[i[0]: i[-1] + 1]

def loudness(a):
    p, k = OUT / "_tmp.wav", min(1.0, 0.98 / np.abs(a).max())
    am.write_wav(p, a * k); i, _ = am.lufs(p); p.unlink()
    return i - 20 * np.log10(k)

def se(fn, peak, a=0.0, dur=None, fade=0.08):
    x = trim(dec(ROOT / "se" / fn)) if a == 0 else dec(ROOT / "se" / fn)[int(a * SR):]
    if dur: x = x[: int(dur * SR)].copy()
    f = min(len(x), int(fade * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None]
    f = int(0.004 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]
    return x * am.db(peak) / np.abs(x).max()

def place(buf, t, x):
    i = int(round(t * SR)); m = min(len(x), len(buf) - i); buf[i:i + m] += x[:m]

def main():
    tl = json.loads((OUT / "timeline.json").read_text(encoding="utf-8"))
    src = (ROOT / "graphics/mapdata.js").read_text(encoding="utf-8")
    M = {x["name"]: x for x in json.loads(src[src.index("{"): src.rindex("}") + 1])["stations"]}
    n = int(round(tl["duration"] * SR))
    # 声：東海道線の本編と同じ大きさ（ステレオで約 -13.5 LUFS）
    v = np.zeros((n, 1), np.float32)
    for sc in tl["scenes"]:
        for l in sc["lines"]: place(v, l["start"], am.read_wav(OUT / "voice" / (l["id"] + ".wav"))[:, :1])
    v = am.compress(v[:, 0]); v *= am.db(-16.5 - loudness(v[:, None]))
    vs = am.limit(np.stack([v, v], axis=1))
    S = dict(
        travel=se("whoosh_shu.wav", -16, dur=1.0), open=se("doon_movie.mp3", -13, dur=2.6, fade=1.2),
        roll=se("drumroll.mp3", -21, a=3.31 - 1.30, dur=2.0, fade=0.7),   # ロールの締め（3.31 秒）が数字の確定に来る
        big=se("jan.mp3", -17), fix=se("pikoon_retro.wav", -17),
        up=se("button_22.mp3", -18), down=se("kote.mp3", -18, dur=1.5, fade=0.5),
        ev0=se("button_13.mp3", -17), ev1=se("shine_kira_01.mp3", -18, dur=1.6, fade=0.6), ev2=se("button_03.mp3", -17),
        head=se("xylophone_transition.mp3", -15), top=se("pikon.mp3", -16), win=se("pinpoon_correct.wav", -15, dur=2.2, fade=0.6),
        list=se("sparkle_kirakira_01.mp3", -17, dur=3.0, fade=1.0))
    cues = []
    for sc in tl["scenes"]:
        t = sc["start"]
        if sc["kind"] == "opening":
            cues += [(t, "open"), (t + .9, "travel"), (t + 4.6, "top")]
        elif sc["kind"] == "station":
            d = M[sc["station"]]
            cues += [(t, "travel"), (t + 0.50, "roll"), (t + 1.80, "big" if d["value"] >= 200000 else "fix"),
                     (t + 2.60, "up" if d["pct"] > 0 else "down")]
            cues += [(t + x, f"ev{i % 3}") for i, x in enumerate(sc["reveal"])]
        else:
            cues += [(t, "travel"), (t + 0.6, "head"), (t + 1.2, "top"), (t + 2.4, "ev0"), (t + 3.6, "win")]
            cues += [(t + 5.0 + 1.2 * i, f"ev{(i + 1) % 3}") for i in range(5)] + [(t + sc["list"], "list")]
    last = {}
    for t, k in sorted(cues):
        assert t - last.get(k, -9) > 1.5, (k, t); last[k] = t
    fx = np.zeros((n, 2), np.float32)
    for t, k in cues: place(fx, t, S[k])
    # BGM：西に浸る →（駅の変わり目で）Purple を最後まで
    end = tl["duration"]
    a, b = (trim(dec(BGM_DIR / f)) for f in ("西に浸る.mp3", SONG))
    a *= am.db(BGM_LUFS - loudness(a)); b *= am.db(BGM_LUFS - loudness(b))
    turn = next(s["start"] for s in tl["scenes"] if s["start"] >= end - len(b) / SR)
    bed = np.zeros((n, 2), np.float32)
    a = a[: int((turn + .3) * SR)].copy()
    assert len(a) / SR > turn, "西に浸るが足りない"
    f = int(3.0 * SR); a[-f:] *= (np.cos(np.linspace(0, np.pi / 2, f)) ** 2)[:, None]
    f = int(.4 * SR); a[:f] *= np.linspace(0, 1, f)[:, None] ** 2
    place(bed, 0, a); place(bed, turn, b)
    f = int(END_FADE * SR); bed[-f:] *= (np.cos(np.linspace(0, np.pi / 2, f)) ** 2)[:, None]
    mix = am.limit(vs + fx + bed, -1.0)
    (OUT / "stems").mkdir(exist_ok=True)
    for p, x in (("stems/voice.wav", vs), ("stems/bgm.wav", bed), ("stems/sfx.wav", fx), ("mix.wav", mix)):
        am.write_wav(OUT / p, np.clip(x, -1, 1)); print(p, am.lufs(OUT / p))
    (OUT / "cues_used.json").write_text(json.dumps([dict(t=round(t, 3), type=k) for t, k in sorted(cues)]), encoding="utf-8")
    print(f"Purple は {turn:.1f} 秒から / 効果音 {len(cues)} 個")
    e = np.sqrt((mix[: n // 4800 * 4800].reshape(-1, 4800, 2) ** 2).mean(axis=(1, 2)))
    print("無音に近い 0.1 秒の区間:", [float(round(i * .1, 1)) for i in np.nonzero(20 * np.log10(e + 1e-9) < -50)[0]])
if __name__ == "__main__":
    main()
