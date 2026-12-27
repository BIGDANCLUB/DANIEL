"""本番：文字のない映像（.work/final/*.jpg）に、見出し・字幕・札を重ねて v.mp4 にする。文字だけの直しは、これと finish.py だけで済む。"""
import json, subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
S = json.loads((Path(__file__).parent / "safe.json").read_text()); D = Path(".work/final"); ART = {}; CARDS = []
def load():
    global CARDS
    CARDS = json.loads(Path("captions.json").read_text())
    for a in ["title", *[c["art"] for c in CARDS]]: ART[a] = Image.open(f".work/art/{a}.png").convert("RGBA")
def one(i):
    if not ART: load()
    t = i / 30; im = Image.open(D / f"{i:04}.jpg").convert("RGB"); assert im.size == (1080, 1920); im.paste(ART["title"].convert("RGB"), (0, 0))
    for c in CARDS:
        if c["start"] <= t < c["end"]:
            a = ART[c["art"]]; cap = not c["art"].startswith("note") and c["art"] != "result"
            im.paste(a, (round((S["cx"] if cap else 540) - a.width / 2), S["result"] if c["art"] == "result" else (S["up"] if c.get("up") else S["cap"]) if cap else S["note"]), a)
    return im.tobytes()
def video(n, out):
    p = subprocess.Popen(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-maxrate", "14M", "-bufsize", "28M", str(out)], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(3) as ex:
        for k in range(0, n, 60):
            for b in ex.map(one, range(k, min(n, k + 60)), chunksize=5): p.stdin.write(b)
    p.stdin.close(); assert p.wait() == 0
