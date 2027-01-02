#@title ▶ を押すだけ：ComfyUI ＋ pi-H3 1.5（★ が出たら URL を Claude に送る。セルは実行したまま）
OLD_H3 = False   #@param {type:"boolean"}
# ↑ 前の H3（lightx2v）も使う仕事があるときだけチェック（Google ドライブの h3_models を読みます）
import os, re, subprocess, sys, time, glob, json, shutil, urllib.request
os.environ["HF_XET_HIGH_PERFORMANCE"] = "1"                       # モデルの取りこみを速くする
from concurrent.futures import ThreadPoolExecutor
T0 = time.time(); C = "/content/ComfyUI"; M = C + "/models"; PORT = 8188; PY = sys.executable
say = lambda *a: print(f"[{int(time.time() - T0) // 60}分{int(time.time() - T0) % 60:02d}秒]", *a, flush=True)
def sh(c, must=True):
    r = subprocess.run(c, shell=True, text=True, capture_output=True)
    if must and r.returncode: raise RuntimeError(c + "\n" + (r.stdout + r.stderr)[-2500:])
    return r.stdout.strip()
def procs(word):
    out = []
    for p in glob.glob("/proc/[0-9]*"):
        try: a = open(p + "/cmdline", "rb").read().decode().split("\0")
        except (OSError, UnicodeDecodeError): continue
        if any(os.path.basename(x) == word for x in a[:3]): out.append(int(p[6:]))
    return out
gpu = sh("nvidia-smi --query-gpu=name,memory.total --format=csv,noheader", False)
assert gpu, "GPU がありません。「ランタイム > ランタイムのタイプを変更」で L4 か A100 を選んでください"
say("GPU：", gpu)
for w in ("main.py",):                                             # 前の ComfyUI が残っていたら止める
    for p in procs(w): os.kill(p, 9)

def setup():                                                       # 1) ComfyUI と拡張機能
    if not os.path.isdir(C + "/.git"):
        sh(f"mkdir -p {C} && cd {C} && git init -q && (git remote add origin https://github.com/comfyanonymous/ComfyUI || true) && "
           "(git fetch -q --depth 1 origin tag v0.50.0 && git checkout -q -f v0.50.0 || (git fetch -q --depth 1 origin master && git checkout -q -f FETCH_HEAD))")
    sh(f"grep -viE '^(torch|torchvision|torchaudio)([ =<>~]|$)' {C}/requirements.txt > /content/req.txt && {PY} -m pip install -q -r /content/req.txt")
    N = C + "/custom_nodes/ComfyUI-piFlow"
    if not os.path.isdir(N): sh(f"git clone -q --depth 1 https://github.com/Lakonik/ComfyUI-piFlow {N}")
    import tomllib
    d = [x for x in tomllib.load(open(N + "/pyproject.toml", "rb")).get("project", {}).get("dependencies", []) if not x.startswith("torch")]
    if d: sh(PY + " -m pip install -q " + " ".join(f"'{x}'" for x in d))
    say("ComfyUI の準備 できた")

H, L = "Comfy-Org/MiniMax-H3", "Lakonik/pi-H3"
FILES = [(H, "diffusion_models/minimax_h3_fl2va_pruned_int8_convrot.safetensors", "diffusion_models"),
         (H, "text_encoders/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors", "text_encoders"),
         (H, "vae/minimax_h3_video_vae_int8_convrot.safetensors", "vae"), (H, "vae/minimax_h3_audio_vae_fp32.safetensors", "vae"),
         (L, "pi_h3_1_5_2step_dwd_adapter_int8_convrot.safetensors", "loras"), (L, "pi_h3_1_5_4step_dwd_adapter_int8_convrot.safetensors", "loras")]
def get(x):                                                        # 2) モデル（6つ同時に、Colab の中へ直接）
    from huggingface_hub import hf_hub_download
    repo, f, d = x; to = f"/content/h3_models/{d}/{os.path.basename(f)}"; os.makedirs(os.path.dirname(to), exist_ok=True)
    if not os.path.exists(to): shutil.move(os.path.realpath(hf_hub_download(repo, f, local_dir="/content/h3_dl")), to)
    say("モデル", os.path.basename(to), round(os.path.getsize(to) / 1e9, 1), "GB")

if OLD_H3:
    from google.colab import drive; drive.mount("/content/drive")
say("準備とモデルの取りこみを、同時に始めます")
with ThreadPoolExecutor(7) as ex:
    for j in [ex.submit(setup)] + [ex.submit(get, x) for x in FILES]: j.result()
for repo, f, d in FILES:                                           # 置き場所をつなぐ
    a, b = f"/content/h3_models/{d}/{os.path.basename(f)}", f"{M}/{d}/{os.path.basename(f)}"
    os.makedirs(os.path.dirname(b), exist_ok=True)
    if not os.path.exists(b): os.symlink(a, b)
extra = []
if OLD_H3:
    open("/content/old_h3.yaml", "w").write("old_h3:\n  base_path: /content/drive/MyDrive/h3_models\n" + "".join(f"  {d}: {d}\n" for d in ("diffusion_models", "text_encoders", "vae", "loras")))
    extra = ["--extra-model-paths-config", "/content/old_h3.yaml"]

say("ComfyUI を起動しています"); log = open("/content/comfy.log", "w")
subprocess.Popen([PY, "main.py", "--listen", "127.0.0.1", "--port", str(PORT), *extra], cwd=C, stdout=log, stderr=log, start_new_session=True)
nodes = {}
for _ in range(100):
    time.sleep(3)
    try: nodes = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/object_info", timeout=30)); break
    except Exception: assert procs("main.py"), "起動できませんでした。下の文字を Claude に送ってください\n" + open("/content/comfy.log").read()[-3000:]
assert "DWD Decode" in nodes, "pi-H3 の部品がありません。下の文字を Claude に送ってください\n" + open("/content/comfy.log").read()[-3000:]

def tunnel():                                                      # 3) URL（切れたら、自動で作り直す）
    cf = "/content/cloudflared"
    if not os.path.exists(cf):
        sh(f"wget -q -O {cf} https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64"); os.chmod(cf, 0o755)
    for p in procs("cloudflared"): os.kill(p, 9)
    for _ in range(4):
        subprocess.Popen([cf, "tunnel", "--url", f"http://127.0.0.1:{PORT}"], stdout=open("/content/cf.log", "w"), stderr=subprocess.STDOUT, start_new_session=True)
        for _ in range(30):
            time.sleep(2); u = re.findall(r"https://[a-z0-9-]+\.trycloudflare\.com", open("/content/cf.log").read())
            if u: print("\n★ この URL を Claude に送る：", u[0], "\n", flush=True); return
        for p in procs("cloudflared"): os.kill(p, 9)
    print(open("/content/cf.log").read()[-1500:])
tunnel(); say("準備が終わりました。セルは実行したままに。全部できたら「ランタイム > 接続を解除して削除」")
while procs("main.py"):
    time.sleep(20)
    if not procs("cloudflared"): say("URL が切れたので作り直します"); tunnel()
print("ComfyUI が止まりました。下の文字を Claude に送ってください\n", open("/content/comfy.log").read()[-2500:])
