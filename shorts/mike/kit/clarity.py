"""Is the narrator still clear? Speech band level of the voice against everything else, word by word.
clarity.py MIX.wav [SECONDS]  (inside an episode folder)"""
import sys, os
sys.path.insert(0, os.getcwd())
from script import *
import numpy as np
import subprocess


def load_(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", "16000", "-af", "highpass=300,highpass=300,lowpass=3800,lowpass=3800", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, "<f4").astype("d")


m, v = load_(sys.argv[1]), load_(W / "voice.wav")
end = float(sys.argv[2]) if len(sys.argv) > 2 else 6
out = []
for row in ROWS:
    for w, a, b, *_ in row:
        if a < end:
            i, j = int(a * 16000), int(b * 16000)
            x, y = v[i:j], m[i:j]
            g = float(x @ y / (x @ x + 1e-12))
            out.append((w, round(10 * np.log10((g * g * (x @ x) + 1e-12) / (np.sum((y - g * x) ** 2) + 1e-12)), 1)))
print(" ".join(f"{w}:{d}" for w, d in out))
print("median", round(float(np.median([d for _, d in out])), 1), "min", min(d for _, d in out))
