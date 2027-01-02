"""ComfyUI（Colab のトンネル経由）に、Blender の絵を参照にした動画生成を頼む。
   COMFY_URL=https://xxxx.trycloudflare.com python3 tools/comfy.py MODE 画像.png "プロンプト" 出力.mp4 [--last 最後の絵.png] [--len 124] [--seed 1] [--steps 4]
   MODE: ref（絵を参照に新しく描く）／ i2v（絵を最初のコマにして動かす）"""
import json, os, sys, time, uuid, urllib.request, urllib.parse, argparse
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument("mode", choices=["ref", "i2v"]); ap.add_argument("image"); ap.add_argument("prompt"); ap.add_argument("out")
ap.add_argument("--last"); ap.add_argument("--len", type=int, default=124); ap.add_argument("--seed", type=int, default=1); ap.add_argument("--steps", type=int, default=4)
ap.add_argument("--w", type=int, default=1344); ap.add_argument("--h", type=int, default=768)
a = ap.parse_args(); U = os.environ["COMFY_URL"].rstrip("/")
def req(path, data=None, headers=None):
    r = urllib.request.Request(U + path, data, headers or {})
    try: return urllib.request.urlopen(r, timeout=300).read()
    except urllib.error.HTTPError as e: sys.exit(f"HTTP {e.code} {path}: {e.read()[:3000].decode('utf8', 'replace')}")
def upload(p):
    b = uuid.uuid4().hex; name = f"colony_{uuid.uuid4().hex[:8]}_{Path(p).name}"
    body = (f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\nContent-Type: image/png\r\n\r\n').encode() + Path(p).read_bytes() + f'\r\n--{b}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--{b}--\r\n'.encode()
    return json.loads(req("/upload/image", body, {"Content-Type": f"multipart/form-data; boundary={b}"}))["name"]
g = {
 "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "minimax_h3_fl2va_pruned_fp8_scaled.safetensors", "weight_dtype": "default"}},
 "2": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["1", 0], "lora_name": "minimax_h3_fl2v_lightx2v_turbo_4step_v0.1_comfy.safetensors", "strength_model": 1.0}},
 "3": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors", "type": "minimax", "device": "default"}},
 "4": {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_h3_video_vae_fp16.safetensors"}},
 "5": {"class_type": "VAELoader", "inputs": {"vae_name": "minimax_h3_audio_vae_fp32.safetensors"}},
 "6": {"class_type": "LoadImage", "inputs": {"image": upload(a.image)}},
 "9": {"class_type": "RandomNoise", "inputs": {"noise_seed": a.seed}},
 "10": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "res_multistep"}},
 "11": {"class_type": "BasicScheduler", "inputs": {"model": ["2", 0], "scheduler": "simple", "steps": a.steps, "denoise": 1.0}},
 "12": {"class_type": "BasicGuider", "inputs": {"model": ["2", 0], "conditioning": ["8", 0]}},
 "13": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["9", 0], "guider": ["12", 0], "sampler": ["10", 0], "sigmas": ["11", 0], "latent_image": ["8", 1]}},
 "14": {"class_type": "VAEDecode", "inputs": {"samples": ["13", 0], "vae": ["4", 0]}},
 "16": {"class_type": "CreateVideo", "inputs": {"images": ["14", 0], "fps": 24.0}},
 "17": {"class_type": "SaveVideo", "inputs": {"video": ["16", 0], "filename_prefix": "video/colony", "format": "auto", "codec": "auto"}},
}
if a.mode == "ref":
    g["8"] = {"class_type": "MiniMaxH3ReferenceToVideo", "inputs": {"clip": ["3", 0], "prompt": a.prompt, "width": a.w, "height": a.h, "length": a.len, "ref_image_size": "match", "vae": ["4", 0], "ref_images.ref_image_1": ["6", 0]}}
else:
    g["8"] = {"class_type": "MiniMaxH3ImageToVideo", "inputs": {"clip": ["3", 0], "vae": ["4", 0], "prompt": a.prompt, "width": a.w, "height": a.h, "length": a.len, "first_frame": ["6", 0]}}
    if a.last:
        g["7"] = {"class_type": "LoadImage", "inputs": {"image": upload(a.last)}}; g["8"]["inputs"]["last_frame"] = ["7", 0]
pid = json.loads(req("/prompt", json.dumps({"prompt": g, "client_id": uuid.uuid4().hex}).encode(), {"Content-Type": "application/json"}))["prompt_id"]
print("queued", pid, flush=True); t0 = time.time()
while True:
    time.sleep(10); h = json.loads(req("/history/" + pid))
    if pid in h:
        st = h[pid].get("status", {})
        if st.get("status_str") == "error": sys.exit("ERROR " + json.dumps(st, ensure_ascii=False)[:3000])
        outs = h[pid].get("outputs", {})
        for o in outs.values():
            for k, v in o.items():
                for f in v if isinstance(v, list) else []:
                    if isinstance(f, dict) and str(f.get("filename", "")).endswith((".mp4", ".webm", ".mov")):
                        q = urllib.parse.urlencode(dict(filename=f["filename"], subfolder=f.get("subfolder", ""), type=f.get("type", "output")))
                        Path(a.out).write_bytes(req("/view?" + q)); print("saved", a.out, f"{time.time()-t0:.0f}s"); sys.exit()
        sys.exit("no video in outputs: " + json.dumps(outs)[:1500])
    if time.time() - t0 > 3000: sys.exit("timeout")
