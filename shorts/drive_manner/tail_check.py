"""本番の声で、質問でないのに語尾が上がるセリフを探す。 tail_check.py dm016"""
import json, sys, subprocess
from concurrent.futures import ThreadPoolExecutor
E = sys.argv[1]; sys.argv = ["x", E]; sys.path.insert(0, "/home/user/DANIEL/shorts/drive_manner"); from tail_find import tail
d = f"/home/user/DANIEL/shorts/drive_manner/{E}/audio/"; S = "/tmp/claude-0/s/472038201879/scratchpad/judge9.py"; Q = "セリフ「%s」です。質問ではなく、言い切り・呼びかけ・叫びです。語尾が、質問のように不自然に上がって聞こえますか。「不自然に上がる／問題なし｜自然さ10点｜ひとこと」だけ1行で。"
C = []
for m in json.load(open(d + "lines.json")):
    a, b = tail(d + m["file"])
    if a > 1.5 and not m["text"].rstrip().endswith("？"): C.append((m["n"], m["who"], m["text"], d + m["file"], round(a, 1)))
def j(o): return o, [subprocess.run(["python3", S, o[3], Q % o[2]], capture_output=True, text=True).stdout.strip().split("\n")[-1][:46] for _ in range(3)]
with ThreadPoolExecutor(9) as ex:
    for o, r in ex.map(j, C): b = sum(x.startswith("不自然") for x in r); print("✕" if b > 1 else "△" if b else "○", o[0], o[1], o[2], o[4], r if b else "")
