"""語尾が上がるセリフの代わりを、録音ずみの takes から探す。 tail_find.py dm015 02 08 …  （語尾の動き・秒・前の採点）"""
import sys, glob, json, numpy as np, parselmouth
d = f"/home/user/DANIEL/shorts/drive_manner/{sys.argv[1]}/audio"; S = {}
for f in glob.glob(d + "/sel2*.json"):
    try:
        for n, L in json.load(open(f)).items():
            for r in L: S[(n.lstrip("0"), r[0])] = r
    except Exception: pass
def tail(f):
    s = parselmouth.Sound(f); p = s.to_pitch(.005, 75, 700); F = p.selected_array["frequency"]; t = p.xs(); v = F > 0; F, t = F[v], t[v]
    if len(F) < 30: return 99, s.duration
    e = t[-1]; st = 12 * np.log2(F / np.median(F)); return float(np.median(st[t > e - .10]) - np.median(st[(t > e - .38) & (t < e - .18)])), s.duration
if __name__ == "__main__":
    for n in sys.argv[2:]:
        R = []
        for f in glob.glob(f"{d}/takes/{n}_*.wav"):
            k = f.split("_")[-1][:-4]; a, b = tail(f); s = S.get((n.lstrip("0"), k)); R.append((round(a, 1), k, round(b, 2), s and [s[1], s[5].get("acc"), s[5].get("clear"), s[5].get("nat"), s[5].get("kana"), s[5].get("bad", "")[:40]]))
        print("==", n); [print("  ", *r) for r in sorted(R) if r[0] < 1.5][:0]; [print("  ", *r) for r in sorted(R)[:9]]
