"""警察官の声の候補（Gemini TTS）。同じ3セリフで聞きくらべる。"""
import os, sys
sys.path.insert(0, "/home/user/DANIEL/shorts")
sys.path.insert(0, "/home/user/DANIEL/shorts/drive_manner/voice_test")
import tts_gemini as TG
from make_samples import read_wav, resample, join
HERE = os.path.dirname(os.path.abspath(__file__))
LINES = [("おけがは？", "落ち着いて、相手を気づかう"),
         ("路肩を走っていましたね", "ていねいだが、きっぱり"),
         ("その前から、見てましたよ", "冷静に、言いのがれを許さない")]
PROFILE = "40代後半の日本人男性の警察官（高速道路交通警察隊）。落ち着いた低めの声で、ていねい・きっぱり。威圧的すぎない。"
for v in ["Charon", "Orus", "Iapetus", "Schedar", "Rasalgethi", "Sadaltager"]:
    parts = []
    for i, (t, tone) in enumerate(LINES):
        p = os.path.join(HERE, f"{v}_{i}.wav")
        if not os.path.exists(p):
            tc = {**TG.DEFAULTS, "voice": v,
                  "style": f"# AUDIO PROFILE\n{PROFILE}\n## THE SCENE\n縦型ショートの寸劇。高速道路の路肩、ガードレールの外。\n### DIRECTOR'S NOTES\nテンポよく、前後に間をあけない。"}
            TG.synthesize(tc, t, p, tone=tone)
        x, sr = read_wav(p); parts.append(resample(x, sr))
    join(parts, os.path.join(HERE, f"police_{v}.wav")); print("done", v, flush=True)
