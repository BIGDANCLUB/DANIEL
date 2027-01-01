"""書き出したコマをつなぎ、字幕・章見出し・読み上げを重ねる。
   python3 tools/finish.py            全編 → out/final.mp4
   python3 tools/finish.py --until 28  冒頭だけの確認用 → out/test.mp4
"""
import argparse, json, subprocess, sys, types, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent; O = R / "out"
sys.path.insert(0, str(R / "blender")); sys.modules.setdefault("bpy", types.ModuleType("bpy"))
from shots import SHOTS
ap = argparse.ArgumentParser(); ap.add_argument("--until", type=float); ap.add_argument("--bgm"); a = ap.parse_args()
T = json.load(open(O / "timeline.json")); END = a.until or T["duration"]; FPS = 12
# 1) コマの一覧（欠けたコマがあれば止める）
lst = []; n = 0
for s in SHOTS:
    for i in range(s.frames(FPS)):
        if n / FPS >= END: break
        f = O / "frames" / s.id / f"{i+1:04}.png"
        if not f.exists(): sys.exit(f"コマがありません: {f}")
        lst.append(f"file '{f}'\nduration {1/FPS}"); n += 1
(O / "frames.txt").write_text("\n".join(lst) + "\n")
# 2) 字幕と章見出し（ASS）
def ts(t): return "%d:%02d:%05.2f" % (t // 3600, t % 3600 // 60, t % 60)
head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Noto Sans JP,58,&H00FFFFFF,&H00FFFFFF,&H64000000,&H96000000,0,0,0,0,100,100,1,0,1,1.2,2.5,2,120,120,64,1
Style: Chap,Noto Sans JP Light,36,&H00FFFFFF,&H00FFFFFF,&H64000000,&H96000000,0,0,0,0,100,100,3,0,1,0.8,2,7,70,70,56,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
def split(t):  # 長い行は読点で 2 枚に分ける
    if len(t) <= 27: return [t]
    c = [m.end() for m in re.finditer("[、。]", t[:-1])]
    if not c: return [t]
    k = min(c, key=lambda x: abs(x - len(t) / 2)); return [t[:k], t[k:]]
for s in T["sections"]:
    if s["start"] >= END: break
    ti = re.sub(r"^\d+\.\s*", "", s["title"]); m = re.match(r"必要なもの(.)\s*(.+)", ti)
    txt = (r"{\c&H4DB4FF&}必要なもの " + str("①②③④⑤⑥".index(m[1]) + 1) + r"{\c&HFFFFFF&}　" + m[2]) if m else ti
    if not ti.startswith("つかみ"):
        ev.append(f"Dialogue: 0,{ts(s['start']+0.6)},{ts(min(END,s['end']-0.3))},Chap,,0,0,0,,{{\\fad(400,300)}}{txt}")
    for l in s["lines"]:
        parts = split(l["text"]); tot = sum(len(p) for p in parts); t0 = l["start"]
        for p in parts:
            d = l["dur"] * len(p) / tot
            ev.append(f"Dialogue: 1,{ts(t0)},{ts(t0+d+(0.25 if p is parts[-1] else 0))},Sub,,0,0,0,,{p.rstrip('、')}"); t0 += d
(O / "subs.ass").write_text(head + "\n".join(ev) + "\n", encoding="utf-8")
# 3) 読み上げを時刻どおりに並べる
ins, fl, k = [], [], 0
for s in T["sections"]:
    for l in s["lines"]:
        if l["start"] >= END: continue
        ins += ["-i", str(O / "voice" / (l["id"] + ".wav"))]; ms = int(l["start"] * 1000)
        fl.append(f"[{k}:a]adelay={ms}|{ms}[a{k}]"); k += 1
fl.append("".join(f"[a{i}]" for i in range(k)) + f"amix=inputs={k}:normalize=0,apad,atrim=0:{END},loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl), "-map", "[a]", str(O / "voice.wav")], check=True)
# 3') BGM：曲をくり返して全編に敷き、読み上げの下へ小さく（−30 LUFS 相当）、頭と終わりはフェード
AUD = O / "voice.wav"
if a.bgm:
    AUD = O / "mix.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(O / "voice.wav"), "-stream_loop", "-1", "-i", a.bgm, "-filter_complex",
        f"[1:a]atrim=0:{END},loudnorm=I=-30:TP=-6,afade=t=in:d=1.5,afade=t=out:st={END-3:.2f}:d=3,aresample=48000[b];[0:a][b]amix=inputs=2:normalize=0,alimiter=limit=0.89[a]",
        "-map", "[a]", "-t", str(END), str(AUD)], check=True)
# 4) 映像：12→24コマ（中間をなめらかに混ぜる）、1080p、章の変わり目は黒へ落とす
fades = "".join(f",fade=t=out:st={s['end']-0.45:.2f}:d=0.35:enable='between(t,{s['end']-0.45:.2f},{s['end']-0.1:.2f})',fade=t=in:st={s['end']-0.1:.2f}:d=0.35:enable='between(t,{s['end']-0.1:.2f},{s['end']+0.25:.2f})'" for s in T["sections"][:-1] if s["end"] < END)
vf = f"framerate=fps=24,scale=1920:1080:flags=lanczos,unsharp=5:5:0.5{fades},fade=t=in:st=0:d=0.8,fade=t=out:st={END-1.5:.2f}:d=1.5,ass={O/'subs.ass'},format=yuv420p"
out = O / ("test.mp4" if a.until else "final.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(O / "frames.txt"), "-i", str(AUD),
                "-vf", vf, "-r", "24", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-t", str(END), "-movflags", "+faststart", str(out)], check=True)
print(out, n, "コマ")
