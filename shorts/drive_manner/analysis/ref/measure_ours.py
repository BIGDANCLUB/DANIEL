"""うちの動画を、参考動画と同じ物差しで測る（Gemini は使わない）： python3 measure_ours.py 010 006 027"""
import json, subprocess, sys
import numpy as np
from concurrent.futures import ProcessPoolExecutor as E
R = "/home/user/DANIEL/shorts/"; small = str.maketrans("", "", "ゃゅょャュョァィゥェォ、。！？!?…・「」 　'/")
def one(n):
    d = f"{R}drive_manner/dm{n}/"; sh = json.load(open(d + "film/shots.json")); T = json.load(open(d + "film/timing.json")); dur = sh[-1]["end"]
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f"{R}release/drive_manner/DM-{n}.mp4", "-vf", "fps=30,scale=90:160", "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    P = np.frombuffer(raw, np.uint8).reshape(-1, 160, 90, 3)[:, 46:].astype(np.float32); q = np.abs(np.diff(P, axis=0)).mean((1, 2, 3))
    mot = [float(np.mean(q[round(s["start"] * 30) + 1:max(round(s["start"] * 30) + 2, round(s["end"] * 30) - 2)])) for s in sh]; L = [s["end"] - s["start"] for s in sh]
    try: K = json.load(open(d + "audio/accent_kana.json"))
    except FileNotFoundError: K = {}
    key = {k.lstrip("0"): v for k, v in K.items()}; M = [(len(key[t["n"].lstrip("0")].translate(small)), t["end"] - t["start"]) for t in T if t["n"].lstrip("0") in key]
    g = [b["start"] - a["end"] for a, b in zip(T, T[1:])]; talk = sum(t["end"] - t["start"] for t in T)
    return dict(n=n, sec=round(dur, 1), cuts=len(sh), cut_mean=round(float(np.mean(L)), 2), cut_max=round(max(L), 2), line_count=len(T), talk_share=round(talk / dur, 2), rate=round(sum(a for a, _ in M) / max(.1, sum(b for _, b in M)), 1), gap_mean=round(float(np.mean(g)), 2), gap_max=round(max(g), 2), over06=sum(x >= .6 for x in g), motion=round(float(np.average(mot, weights=L)), 1), motion_top=[round(x, 1) for x in sorted(mot)[-5:]], people=len({t["who"] for t in T}))
if __name__ == "__main__":
    with E(3) as e:
        for r in e.map(one, sys.argv[1:]): print(r)
