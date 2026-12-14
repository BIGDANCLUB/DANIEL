"""水無瀬の声：アニメに近い高めの声を何パターンか。同じ3セリフで聞きくらべる。"""
import json, os, sys, wave, urllib.request, urllib.parse
import numpy as np
sys.path.insert(0, "/home/user/DANIEL/shorts")
import tts_gemini as TG
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_samples import read_wav, resample, join, vv

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "minase")
os.makedirs(OUT, exist_ok=True)
LINES = [("あの、そこ2台分ですよ！", "相手の非をはっきり注意する。少しむっとして、まっすぐ"),
         ("ここ、5分で板が上がりますよ？", "冷静に、少しあきれて"),
         ("いただきまーす♪", "とてもうれしそうに、明るく")]
PROFILE = ("19歳の日本人女子大生。アニメのヒロインを演じる声優のような、高めで澄んだ、かわいい声。"
           "地声より少し高く、語尾まではっきり。感情をはっきり出す。")
GEM = ["Leda", "Zephyr", "Laomedeia", "Autonoe", "Aoede", "Callirrhoe"]
VV = {"vv_metan_amaama": 0, "vv_tsumugi": 8, "vv_himari": 14, "vv_whitecul": 23}
for v in GEM:
    parts = []
    for i, (text, tone) in enumerate(LINES):
        p = os.path.join(OUT, f"{v}_{i}.wav")
        if not os.path.exists(p):
            tc = {**TG.DEFAULTS, "voice": v,
                  "style": f"# AUDIO PROFILE\n{PROFILE}\n## THE SCENE\n縦型ショートの寸劇（ドライブマナー）。コインパーキングでのやり取り。\n### DIRECTOR'S NOTES\nアニメのように、高めの声で、テンポよく、感情をはっきり。"}
            TG.synthesize(tc, text, p, tone=tone)
        x, sr = read_wav(p); parts.append(resample(x, sr))
    join(parts, os.path.join(OUT, f"gemini_{v}.wav")); print("done", v, flush=True)
for name, spk in VV.items():
    parts = []
    for i, (text, tone) in enumerate(LINES):
        p = os.path.join(OUT, f"{name}_{i}.wav"); vv(text, spk, p)
        x, sr = read_wav(p); parts.append(resample(x, sr))
    join(parts, os.path.join(OUT, f"{name}.wav")); print("done", name, flush=True)
