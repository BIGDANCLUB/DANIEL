#@title pi-H3 1.5 を入れて ComfyUI を起動し直す（このまま実行したままにする）
import os, re, subprocess, sys, time, glob, json, shutil, urllib.request
C = "/content/ComfyUI"; M = C + "/models"; PORT = 8188
sh = lambda c: subprocess.run(c, shell=True, text=True, capture_output=True)
assert os.path.isdir(C), "ComfyUI がありません。先に、いつもの ComfyUI のセルを実行してください"

def procs(word):                                   # 動いているプログラムを探す
    out = []
    for p in glob.glob("/proc/[0-9]*"):
        try: a = open(p + "/cmdline", "rb").read().decode().split("\0")
        except OSError: continue
        if any(os.path.basename(x) == word for x in a[:3]): out.append((int(p[6:]), a))
    return out

old = procs("main.py"); PY = os.path.realpath(f"/proc/{old[0][0]}/exe") if old else sys.executable
if old and old[0][1][0].startswith("/"): PY = old[0][1][0]      # 仮想環境のときは、その python を使う

print("1/4 拡張機能を入れています"); N = C + "/custom_nodes/ComfyUI-piFlow"
r = sh(f"git -C {N} pull" if os.path.isdir(N) else f"git clone --depth 1 https://github.com/Lakonik/ComfyUI-piFlow {N}")
assert os.path.isdir(N), r.stderr
try:
    import tomllib
    deps = [d for d in tomllib.load(open(N + "/pyproject.toml", "rb")).get("project", {}).get("dependencies", []) if not d.startswith("torch")]
    if deps: print(sh(PY + " -m pip install -q " + " ".join(f"'{d}'" for d in deps)).stderr[-300:])
except Exception as e: print("（追加の部品の確認は飛ばしました）", e)

print("2/4 モデルを Colab の中に入れています（はじめは10分ほど）")
from huggingface_hub import hf_hub_download
H, L = "Comfy-Org/MiniMax-H3", "Lakonik/pi-H3"
for repo, f, d in [(H, "diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors", "diffusion_models"),
                   (H, "text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors", "text_encoders"),
                   (H, "vae/minimax_h3_video_vae_int8_convrot.safetensors", "vae"), (H, "vae/minimax_h3_audio_vae_fp32.safetensors", "vae"),
                   (L, "pi_h3_1_5_2step_dwd_adapter_int8_convrot.safetensors", "loras"), (L, "pi_h3_1_5_4step_dwd_adapter_int8_convrot.safetensors", "loras")]:
    to = f"{M}/{d}/{os.path.basename(f)}"; os.makedirs(os.path.dirname(to), exist_ok=True)
    if not os.path.exists(to): shutil.move(os.path.realpath(hf_hub_download(repo, f, local_dir="/content/h3_dl")), to)
    print("  ", os.path.basename(to), round(os.path.getsize(to) / 1e9, 1), "GB")

print("3/4 ComfyUI を起動し直しています")
for pid, _ in procs("main.py"): os.kill(pid, 15)
time.sleep(5)
for pid, _ in procs("main.py"): os.kill(pid, 9)
log = open("/content/comfy_pih3.log", "w")
subprocess.Popen([PY, "main.py", "--listen", "127.0.0.1", "--port", str(PORT)], cwd=C, stdout=log, stderr=log, start_new_session=True)
for _ in range(120):
    time.sleep(3)
    try: nodes = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/object_info", timeout=30)); break
    except Exception: nodes = {}
ok = [k for k in nodes if "dwd" in k.lower() or "piflow" in k.lower().replace("-", "").replace("_", "")]
print("   pi-H3 の部品：", ok or "見つかりません。下の記録を Claude に送ってください\n" + open("/content/comfy_pih3.log").read()[-3000:])

print("4/4 URL を用意しています")
if procs("cloudflared"): print("\n★ URL は前と同じです。そのまま Claude に「入れた」と伝えてください")
else:
    cf = shutil.which("cloudflared") or "/content/cloudflared"
    if not os.path.exists(cf):
        sh(f"wget -q -O {cf} https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64"); os.chmod(cf, 0o755)
    subprocess.Popen([cf, "tunnel", "--url", f"http://127.0.0.1:{PORT}"], stdout=open("/content/cf.log", "w"), stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(40):
        time.sleep(2); u = re.findall(r"https://[a-z0-9-]+\.trycloudflare\.com", open("/content/cf.log").read())
        if u: print("\n★ 新しい URL（Claude に送る）：", u[0]); break
    else: print(open("/content/cf.log").read()[-1500:])
print("\nこのセルは実行したままにしてください。動画が全部できたら「ランタイム > 接続を解除して削除」")
while procs("main.py"): time.sleep(30)
print("ComfyUI が止まりました：\n", open("/content/comfy_pih3.log").read()[-2000:])
