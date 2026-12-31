"""Finished cuts kept from version 1 must have exactly the frames the new timeline needs."""
from script import *
import math, subprocess

for n, (a, b) in SHOTS.items():
    if n in FRESH:
        continue
    k = math.ceil(b * 24 - 1e-6) - math.ceil(a * 24 - 1e-6)
    d = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(W / f"production/{n}.mp4")], capture_output=True, text=True).stdout.strip().strip(",")
    if int(d) != k:
        print("MISMATCH", n, d, k, a * 24, b * 24)
print(sum(math.ceil(SHOTS[n][1] * 24) - math.ceil(SHOTS[n][0] * 24) for n in FRESH), "fresh frames")
