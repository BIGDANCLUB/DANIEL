"""実写の面白猫動画（まとめ動画から切り出し）を、1本ずつ使える動画素材にする（12/20 ユーザー指定）。

python3 catmeme/neko_clip.py neko/src01.py            → neko/clips/src01_01_〜.mp4 …（全部）
python3 catmeme/neko_clip.py neko/src01.py 3 7        → 3番と7番だけ作り直す

- 元の動画から映像の部分だけ切り出す（下の白い帯のテロップは切る・黒い「Funny cats」の画面は使わない）
- ショートのように上に黒い帯：1行目は白、2行目は黄色（クリップごとに変える。指定がないときは内容に合わせてこちらで付ける）
- BGM なし。元の音は使わず（まとめ動画の曲が乗っているため）、動きに合わせて SE を付ける
  ジャンプ＝ジャンプの音（12/20 ユーザー指定：毎回マリオにしない。game_mario_jump／_bao／_retro_hop_excited・jump_low・spring_byoin・boing_02 を
  クリップごとに回して使う。同じ音を続けない）、ぶつかる・落ちる＝小気味よい音。SE は se/ にある素材から（12/20 ユーザー指定：版権物でもよい）
- 出力は 1080x1920・30fps。映像は帯の下に全体が入る大きさで置き、左右のすき間は同じ映像をぼかして埋める

設定ファイル（neko/src01.py など）：
SRC = "src/src01.mov"          # neko/ からのパス
CROP_H = 960                   # 映像として使う高さ（上から。下の白い帯を切る）
CLIPS = [dict(name="aircon", t=(0.0, 4.5), cap=("1行目（白）", "2行目（黄色）"), se=[(0.35, "game_mario_jump", -6), …]), …]
SE の時刻は元の動画の秒（クリップの頭からではない）。
"""
import importlib.util
import os
import subprocess
import sys

import world_short as Wd

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, BAND = 1080, 1920, 330


def se_path(n):
    for e in (".mp3", ".wav"):
        p = os.path.join(HERE, "se", n + e)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(n)


def band_png(cap, path):
    l1, l2 = cap
    rows = [("{w}" + l1, 92, Wd.BLACK, 100)]
    if l2 and not l1:   # 1行だけのときは ("", "雑巾") のように書くと黄色の大きな1行（12/20）
        rows = [("{y}" + l2, 130, Wd.BLACK, 165)]
    elif l2:
        rows.append(("{y}" + l2, 100, Wd.BLACK, 232))
    else:
        rows = [("{w}" + l1, 100, Wd.BLACK, 165)]
    Wd.rich_band(rows, 0, BAND).save(path)


def make(cfg_path, only=None):
    spec = importlib.util.spec_from_file_location("cfg", cfg_path)
    cfg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cfg)
    base = os.path.dirname(os.path.abspath(cfg_path))
    src = os.path.join(base, cfg.SRC)
    tag = os.path.splitext(os.path.basename(cfg_path))[0]
    out_dir = os.path.join(base, "clips")
    os.makedirs(out_dir, exist_ok=True)
    vh = H - BAND
    for k, c in enumerate(cfg.CLIPS, 1):
        if only and k not in only:
            continue
        a, b = c["t"]
        dur = b - a
        png = os.path.join(out_dir, f".band_{tag}_{k}.png")
        band_png(c["cap"], png)
        out = os.path.join(out_dir, f"{tag}_{k:02d}_{c['name']}.mp4")
        ins = ["-ss", f"{a}", "-t", f"{dur}", "-i", src, "-i", png, "-f", "lavfi", "-t", f"{dur}", "-i", "anullsrc=r=44100:cl=stereo"]
        top = getattr(cfg, "CROP_TOP", 0)   # 上に画面収録のボタンなどが写っているときに切る高さ（12/20）
        fl = [f"[0:v]crop=iw:{cfg.CROP_H - top}:0:{top},fps=30,split[v1][v2]",
              f"[v1]scale={W}:{vh}:force_original_aspect_ratio=increase,crop={W}:{vh},gblur=sigma=28,eq=brightness=-0.12[bg]",
              f"[v2]scale=-2:{vh}:flags=lanczos[fg]",
              f"[bg][fg]overlay=(W-w)/2:0[vv]",
              f"[vv]pad={W}:{H}:0:{BAND}:black[vp]",
              f"[vp][1:v]overlay=0:0[v]"]
        amix = ["[2:a]"]
        for j, (t, name, gain) in enumerate(c.get("se", [])):
            ins += ["-i", se_path(name)]
            ms = max(0, int(round((t - a) * 1000)))
            fl.append(f"[{3 + j}:a]aresample=44100,aformat=channel_layouts=stereo,volume={gain}dB,adelay={ms}|{ms}[s{j}]")
            amix.append(f"[s{j}]")
        fl.append("".join(amix) + f"amix=inputs={len(amix)}:normalize=0:duration=first,alimiter=limit=0.95[a]")
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fl), "-map", "[v]", "-map", "[a]",
                        "-t", f"{dur}", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", "30",
                        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart", out], check=True)
        os.remove(png)
        print("->", os.path.relpath(out, HERE), f"({dur:.1f}s)")


if __name__ == "__main__":
    make(sys.argv[1], {int(x) for x in sys.argv[2:]} or None)
