"""MiniMax H3（ComfyUI）に、絵を1枚送って動画にしてもらう。公式テンプレート video_minimax_h3_i2v と同じつなぎ方（アップスケールと分割は切る）。
python3 h3_run.py <ComfyUIのURL> <アップロード済みの画像名> <幅> <高さ> <秒> <ステップ> <turbo 0/1> <出力名> <プロンプトのファイル>"""
import json, sys, time, urllib.request
U, img, W, H, sec, steps, turbo, out, pf = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]), sys.argv[7] == "1", sys.argv[8], sys.argv[9]
n = max(5, round(sec * 24)); length = n + (5 - n % 17) % 17          # テンプレートの式（長さは 17 の倍数＋5）
model = ["7", 0] if turbo else ["1", 0]
g = {
    "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "minimax_h3_fl2va_pruned_int8_convrot.safetensors", "weight_dtype": "default"}},
    "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors", "type": "minimax", "device": "default"}},
    "3": {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_h3_video_vae_int8_convrot.safetensors"}},
    "5": {"class_type": "LoadImage", "inputs": {"image": img}},
    "6": {"class_type": "MiniMaxH3ImageToVideo", "inputs": {"clip": ["2", 0], "vae": ["3", 0], "prompt": open(pf).read().strip(), "width": W, "height": H, "length": length, "first_frame": ["5", 0], "last_frame": ["5", 0]}},
    "7": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["1", 0], "lora_name": "minimax_h3_fl2v_lightx2v_turbo_4step_v0.1_comfy.safetensors", "strength_model": 1.0}},
    "8": {"class_type": "BasicScheduler", "inputs": {"model": model, "scheduler": "simple", "steps": steps, "denoise": 1.0}},
    "9": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "res_multistep"}},
    "10": {"class_type": "RandomNoise", "inputs": {"noise_seed": int(__import__("os").environ.get("SEED", "42"))}},
    "11": {"class_type": "BasicGuider", "inputs": {"model": model, "conditioning": ["6", 0]}},
    "12": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["10", 0], "guider": ["11", 0], "sampler": ["9", 0], "sigmas": ["8", 0], "latent_image": ["6", 1]}},
    "13": {"class_type": "VAEDecode", "inputs": {"samples": ["12", 0], "vae": ["3", 0]}},
    "15": {"class_type": "CreateVideo", "inputs": {"images": ["13", 0], "fps": 24.0}},
    "16": {"class_type": "SaveVideo", "inputs": {"video": ["15", 0], "filename_prefix": "video/" + out, "format": "auto", "format.codec": "auto"}},
}
if not turbo: del g["7"]
if __import__("os").environ.get("NOLAST") == "1": del g["6"]["inputs"]["last_frame"]   # 最後の絵を決めない（途中に別の物が出る時の対策。くり返しは make_bg_loop.py でつなぐ）
def call(path, data=None, timeout=120):
    r = urllib.request.Request(U + path, data=None if data is None else json.dumps(data).encode(), headers={"Content-Type": "application/json", "User-Agent": "curl/8"})
    return json.loads(urllib.request.urlopen(r, timeout=timeout).read() or b"{}")
try:
    r = call("/prompt", {"prompt": g, "client_id": "bg-test"})
except urllib.error.HTTPError as e:
    print("ERR", e.code, e.read().decode()[:3000]); sys.exit(1)
pid = r["prompt_id"]; print("queued", pid, "length", length, r.get("node_errors"), flush=True)
t0 = time.time()
while True:
    time.sleep(15)
    try: h = call("/history/" + pid, timeout=60)
    except Exception as e: print("poll", type(e).__name__, flush=True); continue
    if pid in h:
        st = h[pid].get("status", {}); print("done %.0fs" % (time.time() - t0), st.get("status_str"), flush=True)
        for m in st.get("messages", []):
            if m[0] in ("execution_error", "execution_interrupted"): print(json.dumps(m[1], ensure_ascii=False)[:2500])
        print(json.dumps(h[pid].get("outputs"), ensure_ascii=False)[:1500]); break
    if time.time() - t0 > 3000: print("timeout"); break
    if int(time.time() - t0) % 120 < 15: print("... %.0fs" % (time.time() - t0), flush=True)
