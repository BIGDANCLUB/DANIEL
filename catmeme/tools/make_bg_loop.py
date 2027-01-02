"""MiniMax H3 が作った動画を、くり返して流せる背景（1920x1080・つなぎ目なし）にする。
python3 catmeme/tools/make_bg_loop.py <H3の動画> <出力 backgrounds/anim/xxx.mp4> [重ねるコマ数=20] [元の絵（あれば、色と明るさを元の絵に合わせる）]
やること：①終わりの数コマを、頭の数コマにだんだん重ねる（最後→最初の飛びを消す）②1920x1080 に広げる ③h264 で書き出す"""
import subprocess, sys
import cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
ov = int(sys.argv[3]) if len(sys.argv) > 3 else 20
cap = cv2.VideoCapture(src); fps = cap.get(5) or 24; fr = []
while True:
    ok, f = cap.read()
    if not ok: break
    fr.append(f.astype(np.float32))
n = len(fr); assert n > ov * 3, n
if len(sys.argv) > 4:   # 元の絵に、全体の色と明るさを合わせる（動画にすると少し色が変わるため）
    ref = cv2.resize(cv2.imread(sys.argv[4]), (fr[0].shape[1], fr[0].shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32)
    m0, s0 = np.mean(fr, axis=(0, 1, 2)), np.std(fr, axis=(0, 1, 2)); m1, s1 = ref.mean((0, 1)), ref.std((0, 1))
    fr = [np.clip((f - m0) * (s1 / s0) + m1, 0, 255) for f in fr]
body = fr[ov:n]                                   # 頭の ov コマは、終わりに重ねて使う
for k in range(ov):                               # 終わりの ov コマ ← だんだん「頭のコマ」へ
    a = (k + 1) / (ov + 1); a = a * a * (3 - 2 * a)
    body[len(body) - ov + k] = fr[n - ov + k] * (1 - a) + fr[k] * a
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p",
                      "-g", "12", "-an", out], stdin=subprocess.PIPE)
for f in body:
    k = max(1920 / f.shape[1], 1080 / f.shape[0]); g = cv2.resize(f, (int(f.shape[1] * k) + 1, int(f.shape[0] * k) + 1), interpolation=cv2.INTER_LANCZOS4)
    x0, y0 = (g.shape[1] - 1920) // 2, (g.shape[0] - 1080) // 2
    p.stdin.write(np.clip(g[y0:y0 + 1080, x0:x0 + 1920], 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
d = lambda a, b: float(np.abs(a - b).mean())
print(f"-> {out}  {len(body)}コマ・{len(body) / fps:.1f}秒  つなぎ目の差 {d(body[-1], body[0]):.2f}（となりのコマの平均 {np.mean([d(body[i], body[i + 1]) for i in range(len(body) - 1)]):.2f}）")
