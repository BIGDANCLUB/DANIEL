"""Join the cold open to the finished BUS-001 cuts, with foley for the new pictures.

python bus_join.py COLDOPEN.mp4 PRODUCTION_FOLDER OUT.mp4
"""

import sys, json, subprocess, math
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "bus"))
import sound
from sound import hit, metal, put, axis, noise, osc, env, creak
import numpy as np
from production import TIMELINE, FPS, check

opening, root, target = map(Path, sys.argv[1:4])
work = opening.parent
usual = sound.events


def cough(at, level):
    t = axis(0.27)
    a = noise(t, 380, 1769) * 0.71 + np.tanh(osc(t, 164 - 82 * t) * 3)
    put(at, a * env(t, 0.02, 0.15) * np.exp(-4 * t), level)


def events():
    usual()
    # Frame numbers of the blows in bus_open.py. Kept below the narration.
    for k in (3, 8):
        metal(k / 24, 1.1)
    t = axis(0.42)
    put(14 / 24, noise(t, 133, 1030) * env(t, 0.24, 0.16), 0.1)
    hit(22 / 24, 0.62)
    for i, k in enumerate((32, 36, 40, 43)):
        t = axis(0.13)
        put(k / 24, noise(t, 106, 700) * np.exp(-34 * t), 0.12, (-1) ** i * 0.3)
    for k in (52, 57, 62):
        t = axis(0.3)
        put(k / 24, (osc(t, 356) + 0.5 * osc(t, 677)) * env(t, 0.001) * np.exp(-15 * t), 0.045, 0.15)
    cough(66 / 24, 0.075)
    cough(71 / 24, 0.085)
    hit(83 / 24, 0.6)
    creak(84 / 24, 0.4)


sound.events = events
sound.master(work)
(work / "mix3.f32").unlink()
total = sum(map(len, TIMELINE.values()))
assert len(TIMELINE["hook"]) + len(TIMELINE["button"]) == 96
clips = [(opening.resolve(), 96)]
clips += [((root / f"{n}.mp4").resolve(), len(v)) for n, v in TIMELINE.items() if n not in ("hook", "button")]
playlist = work / "order.ffconcat"
playlist.write_text(
    "ffconcat version 1.0\n" + "".join(f"file '{p}'\nduration {c/FPS:.9f}\n" for p, c in clips)
)
gain = 0.0
part = target.with_suffix(".partial.mp4")
for _ in range(3):
    cmd = f"ffmpeg -v error -y -f concat -safe 0 -i {playlist} -i {work/'mix3.wav'} -map 0:v -map 1:a -c:v copy"
    cmd += f" -af apad,atrim=end_sample={total*2000},volume={gain:.2f}dB,alimiter=limit=0.69:level=false:latency=true"
    cmd += f" -ar 48000 -c:a aac -b:a 256k -movflags +faststart {part}"
    subprocess.run(cmd.split(), check=True)
    log = subprocess.run(
        f"ffmpeg -hide_banner -nostats -i {part} -vn -af loudnorm=I=-14:TP=-1:LRA=9:print_format=json -f null -".split(),
        capture_output=True, check=True,
    ).stderr.decode()
    report = json.loads(log[log.rindex("{") :])
    diff = -14 - float(report["input_i"])
    print(report["input_i"], report["input_tp"])
    if abs(diff) <= 0.5 and float(report["input_tp"]) <= -1:
        break
    gain += diff
else:
    raise SystemExit("Loudness check failed")
check(part, range(total))
part.replace(target)
print("DONE", target)
