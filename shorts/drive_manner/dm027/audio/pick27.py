"""録音を、お金のかからない測定だけでくらべる：アクセント・高さ・つぶれ・長さ"""
import glob, json
from concurrent.futures import ProcessPoolExecutor as P
from rank3 import f0
from scan import one
if __name__ == "__main__":
    F = sorted(glob.glob("takes/*.wav"))
    with P(4) as e: A = list(e.map(f0, F, chunksize=4)); B = list(e.map(one, F, chunksize=4))
    G = {a[0]: (a[1], a[2], a[3], b[1], b[2]) for a, b in zip(A, B)}; json.dump(G, open("pick27.json", "w"))
    for m in json.load(open("lines.json")):
        K = [f for f in F if f[6:8] == m["n"]]; sc = lambda f: G[f][3] + .5 * G[f][4] - (2.2 * max(0, G[f][2] - .05) + max(0, 200 - G[f][1][1]) / 150 if m["who"] == "kanamori" else 0) - .3 * max(0, G[f][0] - 2.6); K.sort(key=sc, reverse=True)
        print(m["n"], m["text"], " ".join(f"{f.split('_')[-1][:-4]}[{G[f][3]}/{G[f][4]} 高{G[f][1][1]} 低{G[f][2]} {G[f][0]}s]" for f in K))
