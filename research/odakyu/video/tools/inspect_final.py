"""完成ファイル out/final.mp4 の検査。
  python tools/inspect_final.py
長さ・コマ数・解像度、音声のずれ（mix_bgm.wav と照合）、黒画面、止まった絵、
60 秒ごとの継ぎ目、字幕確認用の静止画（out/final_check/）を出す。
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
F = OUT / "final.mp4"
CHK = OUT / "final_check"
CHK.mkdir(exist_ok=True)


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def probe():
    r = run(["ffprobe", "-v", "error", "-count_packets", "-show_entries",
             "stream=codec_type,codec_name,width,height,r_frame_rate,nb_read_packets,duration,sample_rate,channels",
             "-show_entries", "format=duration,size,bit_rate", "-of", "json", str(F)])
    return json.loads(r.stdout)


def audio_at(path, t, dur=4.0, sr=48000):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t}", "-t", f"{dur}", "-i", str(path),
                        "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.float32)


def frame_at(t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.4f}", "-i", str(F), "-frames:v", "1",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    return cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR)


def main():
    tl = json.loads((OUT / "timeline.json").read_text(encoding="utf-8"))
    dur = tl["duration"]
    info = probe()
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next(s for s in info["streams"] if s["codec_type"] == "audio")
    frames = int(v["nb_read_packets"])
    print(f"映像 {v['width']}x{v['height']} {v['r_frame_rate']} {frames} コマ / 長さ {float(info['format']['duration']):.3f} 秒"
          f" / {int(info['format']['size'])/1e9:.2f} GB / {int(info['format']['bit_rate'])/1e6:.1f} Mbps")
    print(f"台本の尺 {dur:.3f} 秒 = {round(dur*60)} コマ（差 {frames-round(dur*60)} コマ）")
    print(f"音声 {a['codec_name']} {a['sample_rate']} Hz {a['channels']}ch")

    # 音声のずれ
    ref = OUT / "mix_bgm.wav"
    if not ref.exists():
        ref = OUT / "mix.wav"
    worst = 0.0
    for t in np.linspace(20, dur - 20, 8):
        x = audio_at(ref, t)
        y = audio_at(F, t - 0.25, 4.5)
        if len(x) < 1000 or len(y) < len(x):
            print(f"  {t:7.1f} 秒: 音声を読めない"); continue
        c = np.correlate(y, x, mode="valid")
        k = int(np.argmax(c))
        off = (k / 48000 - 0.25) * 1000
        norm = c[k] / (np.linalg.norm(x) * np.linalg.norm(y[k:k + len(x)]) + 1e-9)
        worst = max(worst, abs(off))
        print(f"  {t:7.1f} 秒: ずれ {off:+.1f} ms（一致度 {norm:.3f}）")
    print(f"音声のずれ 最大 {worst:.1f} ms（参照 {ref.name}）")

    # 音量・無音
    r = run(["ffmpeg", "-v", "info", "-i", str(F), "-vn", "-af", "ebur128=peak=true,silencedetect=noise=-50dB:d=0.5", "-f", "null", "-"])
    lines = r.stderr.splitlines()
    i_line = [l for l in lines if l.strip().startswith("I:")]
    sil = [l for l in lines if "silence_duration" in l]
    print("音量", i_line[-1].strip() if i_line else "?", f"/ 0.5 秒以上の無音 {len(sil)} か所")

    # 黒画面・止まった絵
    r = run(["ffmpeg", "-v", "info", "-i", str(F), "-an", "-vf", "scale=480:270,blackdetect=d=0.2:pix_th=0.08,freezedetect=n=0.0005:d=2.0", "-f", "null", "-"])
    lines = r.stderr.splitlines()
    black = [l.split("]")[-1].strip() for l in lines if "black_start" in l]
    fr_s = [float(l.split("freeze_start:")[1]) for l in lines if "freeze_start" in l]
    fr_d = [float(l.split("freeze_duration:")[1]) for l in lines if "freeze_duration" in l]
    print(f"黒画面 {len(black)} か所", black[:5])
    print(f"2 秒以上止まった絵 {len(fr_d)} か所", [(round(s, 1), round(d, 1)) for s, d in zip(fr_s, fr_d)][:12])

    # 60 秒ごとの継ぎ目：境目をまたぐ 1 コマの差を、直前・直後の 1 コマの差と比べる
    bad = 0
    n = int(dur // 60)
    for b in range(1, n + 1):
        t = b * 60.0
        if t >= dur - 0.1:
            continue
        fs = [frame_at(t + k / 60.0) for k in (-2, -1, 0, 1)]
        if any(f is None for f in fs):
            print(f"  継ぎ目 {t:.0f} 秒: コマを読めない"); bad += 1; continue
        d = [float(np.abs(fs[i].astype(np.int16) - fs[i + 1].astype(np.int16)).mean()) for i in range(3)]
        ok = d[1] <= max(d[0], d[2]) * 3 + 1.5
        if not ok:
            bad += 1
        print(f"  継ぎ目 {t:5.0f} 秒: 前 {d[0]:.2f} / 境目 {d[1]:.2f} / 後 {d[2]:.2f} {'OK' if ok else '要確認'}")
    print(f"継ぎ目 {n} か所のうち要確認 {bad}")

    # 字幕確認用：各行の中ほどのコマを 16 枚
    lines_tl = [ln for sc in tl["scenes"] for ln in sc["lines"]]
    pick = [lines_tl[int(i)] for i in np.linspace(0, len(lines_tl) - 1, 16)]
    tiles = []
    listing = []
    for ln in pick:
        t = (ln["start"] + ln["end"]) / 2
        im = frame_at(t)
        if im is None:
            continue
        im = cv2.resize(im, (960, 540), interpolation=cv2.INTER_AREA)
        cv2.putText(im, f"{t:.1f}", (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        tiles.append(im)
        listing.append({"t": round(t, 2), "id": ln.get("id"), "text": ln.get("text")})
    for i in range(0, len(tiles), 4):
        g = tiles[i:i + 4]
        while len(g) < 4:
            g.append(np.zeros_like(tiles[0]))
        cv2.imwrite(str(CHK / f"captions_{i//4}.jpg"), np.vstack([np.hstack(g[:2]), np.hstack(g[2:])]), [cv2.IMWRITE_JPEG_QUALITY, 86])
    (CHK / "captions.json").write_text(json.dumps(listing, ensure_ascii=False, indent=1), encoding="utf-8")
    print("字幕確認用", len(tiles), "枚 →", CHK)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
