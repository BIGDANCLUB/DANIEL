"""面白猫動画集：neko/clips のクリップを暗転でつないで、BGM が終わるまでの長さの1本にする（12/21 ユーザー指定）。

python3 catmeme/neko_matome.py → neko/out/neko_matome_01.mp4（縦）
python3 catmeme/neko_matome.py --yoko → neko/out/neko_matome_01_yoko.mp4（横・neko/clips_yoko を使う）
- クリップは全部使う。順番はランダム（12/21 ユーザー指定）。クリップの頭と終わりを 0.25秒でフェードし、あいだに黒い画面をはさむ（＝暗転）
- 長さは BGM 3本（コミカルに追いかけっこ → リコーダー脱力小人の行進 → 吉本新喜劇のテーマ）が終わるまで。
  クリップの合計との差は、暗転の黒い時間で合わせる
- BGM は小さめ（SE が聞こえるように）。3本の大きさをそろえる。こち亀は頭と終わりの無音を切る
"""
import glob
import os
import random
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
N = os.path.join(HERE, "neko")
TMP = os.path.join(N, "out", "tmp")
# 12/21 ユーザー指定：こち亀のオチの BGM → 「コミカルに追いかけっこ」に変更し、それを最初に
BGMS = [("comical_oikakekko.mp3", 0.0, None), ("recorder_kobito.mp3", 0.0, None), ("shinkigeki.mp3", 0.0, None)]   # (ファイル, 頭, 終わり)
BGM_LUFS, FADE = -24, 0.25
SEED = 1221
YOKO = "--yoko" in __import__("sys").argv   # 横動画（12/21 ユーザー指定：ショートではなく横動画で出す）


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


def run(*a):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)


def main():
    os.makedirs(TMP, exist_ok=True)
    clips = sorted(glob.glob(os.path.join(N, "clips_yoko" if YOKO else "clips", "src*.mp4")))
    random.Random(SEED).shuffle(clips)   # 12/21 ユーザー指定：クリップの順番はランダム（SEED を変えると別の並びになる）
    for k, c in enumerate(clips, 1):
        print(k, os.path.basename(c))
    # BGM を1本に
    parts = []
    for k, (f, a, b) in enumerate(BGMS):
        p = os.path.join(TMP, f"bgm{k}.wav")
        run("-i", os.path.join(N, "bgm", f), *(["-ss", f"{a}"] if a else []), *(["-to", f"{b}"] if b else []),
            "-af", f"loudnorm=I={BGM_LUFS}:TP=-2:LRA=11", "-ar", "44100", "-ac", "2", p)
        parts.append(p)
    total = sum(dur(p) for p in parts)
    ds = [dur(c) for c in clips]
    gap = (total - sum(ds)) / (len(clips) - 1)
    print(f"BGM {total:.1f}秒・クリップ {len(clips)}本 {sum(ds):.1f}秒・暗転の黒 {gap:.2f}秒")
    assert 0.1 <= gap <= 1.5, "暗転で合わせられる長さではない（クリップを足すか減らす）"
    lst = os.path.join(TMP, "list.txt")
    with open(lst, "w") as fh:
        for k, (c, d) in enumerate(zip(clips, ds)):
            o = os.path.join(TMP, f"c{k:02d}.mp4")
            g = gap if k < len(clips) - 1 else 0.0
            vf = f"fade=t=in:st=0:d={FADE},fade=t=out:st={d - FADE:.3f}:d={FADE}" + (f",tpad=stop_mode=add:stop_duration={g:.3f}:color=black" if g else "")
            af = f"afade=t=in:st=0:d=0.05,afade=t=out:st={d - 0.15:.3f}:d=0.15,apad=whole_dur={d + g:.3f}"
            run("-i", c, "-vf", vf, "-af", af, "-t", f"{d + g:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", o)
            fh.write(f"file '{o}'\n")
    body = os.path.join(TMP, "body.mp4")
    run("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", body)
    out = os.path.join(N, "out", "neko_matome_01_yoko.mp4" if YOKO else "neko_matome_01.mp4")
    ins = ["-i", body] + sum((["-i", p] for p in parts), [])
    fl = (f"[1:a][2:a][3:a]concat=n=3:v=0:a=1,afade=t=out:st={total - 1.0:.2f}:d=1.0[bgm];"
          f"[0:a][bgm]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.95[a]")
    run(*ins, "-filter_complex", fl, "-map", "0:v", "-map", "[a]", "-t", f"{total:.2f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", out)
    print("->", os.path.relpath(out, HERE), f"({dur(out):.1f}s)")


if __name__ == "__main__":
    main()
