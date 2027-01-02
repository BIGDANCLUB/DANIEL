"""ショットごとに描画 → 短い動画(out/clips/<ID>.mp4)にまとめ → コマを消す。途中で止まっても同じコマンドで続きから。
   python3 tools/render_chunks.py --blender /path/to/blender [--gpu] [--res 1920x1080] [--samples 48] [--fps 12] [--shot A01 ...] [--clips DIR]
   最後に全ショットがそろうと out/clips/colony_frames.mp4（音なし・字幕なし）を作る。"""
import argparse, json, shutil, subprocess, sys, time, os
from pathlib import Path
R = Path(__file__).resolve().parent.parent; O = R / "out"; O.mkdir(exist_ok=True)
ap = argparse.ArgumentParser()
ap.add_argument("--blender", default=os.environ.get("BLENDER", "blender")); ap.add_argument("--gpu", action="store_true")
ap.add_argument("--res", default="1920x1080"); ap.add_argument("--samples", type=int, default=48); ap.add_argument("--fps", type=int, default=12)
ap.add_argument("--shot", nargs="+"); ap.add_argument("--clips", default=str(O / "clips")); ap.add_argument("--threads", default="0")
a = ap.parse_args()
if not (O / "timeline.json").exists(): shutil.copy(R / "timeline.json", O / "timeline.json")
sys.path.insert(0, str(R / "blender")); from shots import SHOTS
C = Path(a.clips); C.mkdir(parents=True, exist_ok=True)
tag = f"{a.res}_{a.samples}_{a.fps}"; mark = C / "settings.txt"
if mark.exists() and mark.read_text().strip() != tag: sys.exit(f"{C} には別の設定（{mark.read_text().strip()}）の動画があります。フォルダを変えるか消してください。")
mark.write_text(tag)
env = dict(os.environ, SDL_AUDIODRIVER="dummy", ALSOFT_DRIVERS="null")
todo = [s for s in SHOTS if (not a.shot or s.id in a.shot)]; t0 = time.time(); done_f = 0
for n, s in enumerate(todo, 1):
    clip = C / f"{s.id}.mp4"; need = s.frames(a.fps)
    if clip.exists() and clip.stat().st_size: continue
    F = O / "frames" / s.id
    cmd = [a.blender, "-b", "-t", a.threads, "-P", str(R / "blender/render_shots.py"), "--", "--shot", s.id, "--fps", str(a.fps), "--res", a.res, "--samples", str(a.samples)] + (["--gpu"] if a.gpu else [])
    log = subprocess.run(cmd, env=env, capture_output=True, text=True)
    got = sorted(F.glob("[0-9]*.png")) if F.exists() else []
    if len(got) != need:
        print(log.stdout[-1500:], log.stderr[-1500:]); sys.exit(f"{s.id}: {len(got)}/{need} コマしかありません")
    tmp = C / f".{s.id}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(a.fps), "-i", str(F / "%04d.png"), "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", "-g", "1", "-f", "mp4", str(tmp)], check=True)
    tmp.replace(clip); shutil.rmtree(F); done_f += need
    dev = next((l for l in log.stdout.splitlines() if l.startswith(("OPTIX", "CUDA", "Cycles CPU"))), "?")
    el = time.time() - t0; left = sum(x.frames(a.fps) for x in todo[n:] if not (C / f"{x.id}.mp4").exists())
    print(f"{n}/{len(todo)} {s.id} {need}コマ [{dev}] 平均 {el/done_f:.1f}秒/コマ 残り約 {left*el/done_f/3600:.1f} 時間", flush=True)
if not a.shot and all((C / f"{s.id}.mp4").exists() for s in SHOTS):
    (C / "list.txt").write_text("".join(f"file '{s.id}.mp4'\n" for s in SHOTS))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(C / "list.txt"), "-c", "copy", str(C / "colony_frames.mp4")], check=True)
    print("完成:", C / "colony_frames.mp4")
