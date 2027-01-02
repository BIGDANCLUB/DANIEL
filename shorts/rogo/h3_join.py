# H3 の動画（epXX/h3/<ID>_<番号>.mp4）を場面ごとにつなぎ、1920x1080・30fps にして epXX/clips/<ID>.mp4 に置く。python3 h3_join.py ep11 [ID …]
# 前の動き（astra_motion.py）の動画は epXX/clips_astra/ に残す。つなぎめは同じ絵なので、重なる1コマだけ落とす。
import json, os, subprocess, sys, shutil
from concurrent.futures import ThreadPoolExecutor
ep = sys.argv[1]; shots = json.load(open(f"{ep}/h3_shots.json")); ids = sys.argv[2:] or list(shots); os.makedirs(f"{ep}/clips_astra", exist_ok=True)
def go(i):
    f = [f"{ep}/h3/{i}_{k}.mp4" for k in range(len(shots[i]))]; lack = [x for x in f if not os.path.exists(x)]
    if lack: return f"{i} 足りない {len(lack)}"
    out, keep = f"{ep}/clips/{i}.mp4", f"{ep}/clips_astra/{i}.mp4"
    if os.path.exists(out) and not os.path.exists(keep): shutil.copy(out, keep)
    fc = "".join(f"[{k}:v]{'trim=start_frame=1,' if k else ''}setpts=PTS-STARTPTS[v{k}];" for k in range(len(f)))
    fc += "".join(f"[v{k}]" for k in range(len(f))) + f"concat=n={len(f)}:v=1:a=0,scale=1920:1098:flags=lanczos,crop=1920:1080,unsharp=5:5:0.5:5:5:0,fps=30[o]"
    a = ["ffmpeg", "-v", "error", "-y"] + [x for p in f for x in ("-i", p)] + ["-filter_complex", fc, "-map", "[o]", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p", out]
    r = subprocess.run(a, capture_output=True, text=True); return f"{i} {'できた' if r.returncode == 0 else r.stderr[-300:]}"
with ThreadPoolExecutor(2) as e: print("\n".join(e.map(go, ids)))
