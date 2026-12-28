"""コマと音を1本にして、音の大きさ・字幕・長さを測る。 finish.py preview|final"""
import json, re, subprocess, sys
from pathlib import Path
m = sys.argv[1]; fps = 15 if m == "preview" else 30; d = Path(".work") / m; shots = json.loads(Path("shots.json").read_text()); T = shots[-1]["end"]; n = round(T * fps)
out = Path("/home/user/out/drive_manner") / f"dm017_{'preview' if m == 'preview' else 'draft1'}.mp4"; out.parent.mkdir(parents=True, exist_ok=True)
miss = [i for i in range(n) if not (d / f"{i:04}.jpg").exists()]; assert not miss, (len(miss), miss[:5])
def mux(g): subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", *(["-i", str(d / "v.mp4")]), "-i", ".work/mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"volume={g:.2f}dB", "-c:a", "aac", "-b:a", "192k", "-t", str(T), "-movflags", "+faststart", str(out)], check=True)
if m == "final": sys.path.insert(0, "../.."); import compose; compose.video(n, d / "v.mp4")
else: subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", str(d / "%04d.jpg"), "-frames:v", str(n), "-vf", "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p", "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-maxrate", "14M", "-bufsize", "28M", str(d / "v.mp4")], check=True)
g = 0.
for _ in range(5):
    mux(g); L = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(out), "-vn", "-af", "silencedetect=noise=-45dB:d=0.25,ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; S = L.split("Summary:")[-1]
    I = float(re.search(r"I:\s+([-0-9.]+) LUFS", S)[1]); pk = float(re.search(r"Peak:\s+([-0-9.]+) dBFS", S)[1])
    if abs(I + 14) < .06: break
    g += (-14 - I) * .9
C = json.loads(Path("captions.json").read_text()); v = json.loads(Path("timing.json").read_text()); e = 0; gap = 0
for c in sorted(C, key=lambda c: c["start"]): gap = max(gap, c["start"] - e); e = max(e, c["end"])
r = dict(file=str(out), seconds=T, cuts=len(shots), meanCut=round(T / len(shots), 3), longestCut=round(max(s["end"] - s["start"] for s in shots), 2), firstVoice=v[0]["start"], maxCaptionGap=round(gap, 2), longestCaption=round(max(c["end"] - c["start"] for c in C), 2), tail=round(T - v[-1]["end"], 2), lufs=I, peak=pk, silences=L.count("silence_start"), MB=round(out.stat().st_size / 1e6, 1))
Path(m + "_checks.json").write_text(json.dumps(r, indent=1) + "\n"); print(r)
