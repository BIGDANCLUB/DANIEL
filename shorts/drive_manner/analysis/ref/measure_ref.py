"""他チャンネルの参考動画を、同じ物差しで測る（動画そのものは repo に入れない。/home/user/refvid_ch/）
python3 measure_ref.py c01   → c01.json（カット・動きの量・声・字幕）と一覧画像（scratchpad）"""
import json, re, subprocess, sys, wave
from pathlib import Path
import numpy as np
sys.path.insert(0, "../.."); from listen import ask
D = Path("/home/user/refvid_ch"); S = Path("/tmp/claude-0/s/472038201879/scratchpad"); n = sys.argv[1]; src = D / f"{n}.mp4"
sh = lambda *a: subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", *map(str, a)], capture_output=True)
W, H, dur = [float(x) for x in re.findall(r"[\d.]+", subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height:format=duration", "-of", "csv=p=0", src], text=True))][:3]
w = int(H * 9 / 16) // 2 * 2 if W > H else int(W); x0 = (int(W) - w) // 2
# 画：30コマ/秒・小さくして、上の題（12%）をのぞいた部分の差を見る
raw = sh("-i", src, "-vf", f"crop={w}:{int(H)}:{x0}:0,fps=30,scale=90:160", "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-").stdout
V = np.frombuffer(raw, np.uint8).reshape(-1, 160, 90, 3).astype(np.float32); P = V[:, 46:]; d = np.abs(np.diff(P, axis=0)).mean((1, 2, 3))
hist = np.stack([np.concatenate([np.histogram(f[..., c], 16, (0, 256))[0] for c in range(3)]) for f in P]) / P[0].size * 3; dh = np.abs(np.diff(hist, axis=0)).sum(1) / 3
loc = np.array([np.median(np.r_[d[max(0, i - 6):i], d[i + 1:i + 7]]) for i in range(len(d))]); C = [i + 1 for i in range(len(d)) if d[i] > 14 and d[i] > 2.6 * loc[i] + 3 and dh[i] > .16]
cuts = [0]; [cuts.append(c) for c in C if c - cuts[-1] > 4]; cuts.append(len(V)); shots = [[round(a / 30, 2), round(b / 30, 2)] for a, b in zip(cuts, cuts[1:])]
mot = [round(float(np.mean(d[a:max(a + 1, b - 2)])), 1) for a, b in zip(cuts, cuts[1:])]
# 声：Gemini（flash）に1回だけ聞かせて、セリフと時刻を書き出す
wav = S / f"{n}.wav"; sh("-y", "-i", src, "-ac", "1", "-ar", "16000", wav); cache = Path(f"{n}_talk.json")
if not cache.exists():
    cache.write_text(json.dumps(ask(wav, "日本語のショート動画の音です。①すべてのセリフを順に：start と end（秒。0.1秒単位で正確に）、who（話す人。声で区別し、同じ人は同じ名前）、text（聞こえたとおり）、kana（読みをひらがなで。「、」や「…」もふくめない）、emotion（気持ちを10文字以内で）、voice（読み方の特徴を15文字以内で）。②効果音：at（秒）、what（どんな音か）、role（何のためか。短く）。③bgm：あるか、どんな曲か、どこで変わるか。④声は合成音声らしいか、どんな種類に聞こえるか。JSONだけ {\"lines\":[...],\"se\":[...],\"bgm\":\"\",\"tts\":\"\"}"), ensure_ascii=False, indent=1))
T = json.loads(cache.read_text()); L = T["lines"]; small = str.maketrans("", "", "ゃゅょぁぃぅぇぉャュョァィゥェォ、。！？!?…・「」 　")
for l in L: l["mora"] = len(l["kana"].translate(small)); l["rate"] = round(l["mora"] / max(.2, l["end"] - l["start"]), 1)
gaps = [round(b["start"] - a["end"], 2) for a, b in zip(L, L[1:])]; len_ = [b - a for a, b in shots]; talk = sum(l["end"] - l["start"] for l in L)
R = dict(sec=round(dur, 1), cuts=len(shots), cut_mean=round(np.mean(len_), 2), cut_median=round(float(np.median(len_)), 2), cut_min=round(min(len_), 2), cut_max=round(max(len_), 2), line_count=len(L), talk_share=round(talk / dur, 2), rate=round(sum(l["mora"] for l in L) / talk, 1), mora_line=round(np.mean([l["mora"] for l in L]), 1), gap_mean=round(float(np.mean(gaps)), 2), gap_max=max(gaps), se_count=len(T["se"]), shots=shots, motion=mot, gaps=gaps, **T)
Path(f"{n}.json").write_text(json.dumps(R, ensure_ascii=False, indent=1)); print({k: v for k, v in R.items() if k not in ("shots", "motion", "gaps", "lines", "se", "bgm", "tts")})
print("カット", " ".join(f"{a}-{b}({round(b - a, 1)}/動き{m})" for (a, b), m in zip(shots, mot)))
for l, g in zip(L, gaps + [None]): print(f"{l['start']:5}-{l['end']:5} {l['who']}｜{l['text']}｜{l['emotion']}｜{l['voice']}｜{l['rate']}音/秒 次まで{g}")
for e in T["se"]: print("SE", e["at"], e["what"], "→", e["role"])
print("BGM", T["bgm"]); print("声", T["tts"])
from PIL import Image, ImageDraw
t = [a + .5 * (b - a) for a, b in shots]; fs = "+".join(f"eq(n,{round(q * 30)})" for q in t); sh("-y", "-i", src, "-vf", f"crop={w}:{int(H)}:{x0}:0,fps=30,select='{fs}',scale=270:-1", "-vsync", "0", S / f"{n}_%03d.jpg")
F = sorted(S.glob(f"{n}_*.jpg")); a, b = Image.open(F[0]).size; K = 8; m = Image.new("RGB", (a * K, b * ((len(F) + K - 1) // K)))
for i, p in enumerate(F): im = Image.open(p); ImageDraw.Draw(im).text((4, b - 14), f"{t[i]:.1f}s", fill="red"); m.paste(im, (i % K * a, i // K * b)); p.unlink()
m.save(S / f"{n}_cuts.jpg", quality=86)
