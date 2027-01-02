# 絵を pi-H3 1.5（MiniMax H3 の高速版。Colab の ComfyUI、入れ方は colab_pi_h3.py）で動画素材にする。最初と最後のコマを同じ絵にして、くり返してもつながるようにする。
#   H3_URL=https://xxxx.trycloudflare.com python3 h3_comfy.py ep11 [ID …]
# 指示は epXX/h3_shots.json：{"ID": [{"sec": 5, "prompt": "...", "loop": true}, …]}。できた動画は epXX/h3/<ID>_<番号>.mp4（音なし）。
import json, os, sys, time, urllib.request, urllib.parse, subprocess, uuid
URL = os.environ["H3_URL"].rstrip("/"); HERE = os.path.dirname(os.path.abspath(__file__))
W, H, STEPS = int(os.environ.get("H3_W", 1344)), int(os.environ.get("H3_H", 768)), int(os.environ.get("H3_STEPS", 4))
STYLE = (" Japanese manga illustration style exactly as in the first frame: same line art, colors, faces, clothes and background. "
         "Static locked-off camera. Natural, small, gentle movements only; hands and objects keep their exact shape. "
         "No text, no new people, no new objects, no scene change.")

def req(path, data=None, headers=None, t=100):
    for k in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(URL + path, data=data, headers={"User-Agent": "Mozilla/5.0", **(headers or {})}), timeout=t).read()
        except urllib.error.HTTPError as e:
            if e.code < 500: raise RuntimeError(e.read().decode()[:1500])
        except Exception:
            pass
        time.sleep(4 * (k + 1))
    raise RuntimeError("つながらない " + path)

def upload(path, name):
    b = uuid.uuid4().hex
    body = (f'--{b}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--{b}\r\nContent-Disposition: form-data; name="image"; '
            f'filename="{name}"\r\nContent-Type: image/png\r\n\r\n').encode() + open(path, "rb").read() + f"\r\n--{b}--\r\n".encode()
    return json.loads(req("/upload/image", body, {"Content-Type": f"multipart/form-data; boundary={b}"}))["name"]

def graph(img, prompt, sec, seed, loop):
    n = max(5, round(sec * 24)); n += (5 - n % 17) % 17
    i2v = {"clip": ["3", 0], "vae": ["4", 0], "prompt": prompt + STYLE, "width": W, "height": H, "length": n, "first_frame": ["6", 0]}
    if loop: i2v["last_frame"] = ["6", 0]
    N = lambda c, **i: {"class_type": c, "inputs": i}
    i2v["prompt"] = ("integrated_multimodal_description: [Shot 1] " + prompt + STYLE
                     + "\noverall_soundscape: Quiet room tone, no speech.\nnon_diegetic_music: None.")
    return {"1": N("UNETLoader", unet_name="minimax_h3_fl2va_pruned_int8_convrot.safetensors", weight_dtype="default"),
            "2": N("Load LakonLab Adapter", model=["1", 0], adapter_name=f"pi_h3_1_5_{STEPS}step_dwd_adapter_int8_convrot.safetensors", adapter_strength=1.0),
            "3": N("CLIPLoader", clip_name="qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors", type="minimax", device="default"),
            "4": N("VAELoader", vae_name="minimax_h3_video_vae_int8_convrot.safetensors"),
            "5": N("LoadImage", image=img), "6": N("ImageScale", image=["5", 0], upscale_method="lanczos", width=W, height=H, crop="center"),
            "7": {"class_type": "MiniMaxH3ImageToVideo", "inputs": i2v}, "8": N("RandomNoise", noise_seed=seed),
            "16": N("MiniMaxH3SigmaShift", model=["2", 0], shift_video=12.0, shift_audio=3.0),
            "17": {"class_type": "BlockSparseAttention", "inputs": {"model": ["16", 0], "selection": "spark-attn", "selection.keep_percent": 20.0,
                   "start_percent": 0.0, "end_percent": 1.0, "dense_blocks": "", "min_tokens": 12288, "extra_tokens": 0,
                   "sink_conditioning": "exact_kv_and_rows", "verbose": False}},
            "9": N("KSamplerSelect", sampler_name="euler"),
            "10": {"class_type": "pi-Flow Scheduler", "inputs": {"model": ["17", 0], "steps": STEPS, "min_raw_t": 0.0, "max_raw_t": 1.0, "final_step_size_scale": 0.5}},
            "11": N("BasicGuider", model=["17", 0], conditioning=["7", 0]),
            "12": N("SamplerCustomAdvanced", noise=["8", 0], guider=["11", 0], sampler=["9", 0], sigmas=["10", 0], latent_image=["7", 1]),
            "13": {"class_type": "DWD Decode", "inputs": {"samples": ["12", 0]}},
            "14": N("CreateVideo", images=["13", 0], fps=24.0),
            "15": N("SaveVideo", video=["14", 0], filename_prefix="rogo/" + img[:-4], format="mp4", codec="h264")}

def main():
    ep = sys.argv[1]; d = os.path.join(HERE, ep); shots = json.load(open(f"{d}/h3_shots.json")); only = sys.argv[2:]
    os.makedirs(f"{d}/h3", exist_ok=True); jobs = []
    for iid, L in shots.items():
        if only and iid not in only: continue
        todo = [(k, s) for k, s in enumerate(L) if not os.path.exists(f"{d}/h3/{iid}_{k}.mp4")]
        if not todo: continue
        name = upload(f"{d}/images/{iid}.png", f"{ep}_{iid}.png")
        for k, s in todo:
            g = graph(name, s["prompt"], s.get("sec", 5), s.get("seed", 100 + k), s.get("loop", True))
            r = json.loads(req("/prompt", json.dumps({"prompt": g}).encode(), {"Content-Type": "application/json"}))
            jobs.append((iid, k, r["prompt_id"])); print("頼んだ", iid, k, r["prompt_id"], r.get("node_errors") or "", flush=True)
    miss = 0
    while jobs:
        time.sleep(10)
        for j in list(jobs):
            iid, k, pid = j
            try: h = json.loads(req("/history/" + pid, t=30)).get(pid)
            except RuntimeError: miss += 1; print("つながらない", miss, flush=True); assert miss < 20; break
            if not h: continue
            jobs.remove(j); st = h["status"]; ms = {m[0]: m[1].get("timestamp", 0) for m in st.get("messages", [])}
            out = [f for o in h["outputs"].values() for v in o.values() if isinstance(v, list) for f in v if isinstance(f, dict) and "filename" in f and f["filename"].endswith(".mp4")]
            if not out:
                print("失敗", iid, k, str([m for m in st.get("messages", []) if m[0] == "execution_error"])[:900], flush=True); continue
            f = out[0]; raw = req("/view?" + urllib.parse.urlencode({"filename": f["filename"], "subfolder": f.get("subfolder", ""), "type": f.get("type", "output")}), t=300)
            p = f"{d}/h3/{iid}_{k}.mp4"; open(p + ".part", "wb").write(raw); os.replace(p + ".part", p)
            print("できた", iid, k, len(raw) // 1000, "KB", round((ms.get("execution_success", 0) - ms.get("execution_start", 0)) / 1000), "秒", flush=True)

main()
