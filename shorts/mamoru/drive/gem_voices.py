"""Gemini TTS（Flash Lite TTS）の女性の声で聞きくらべ。タイトルコール（早口）＋本編2行を、声ごとに続けて読む。
usage: python3 gem_voices.py <title.png> <out.mp4>   （キーは GEMINI_API_KEY。表示しない）"""
import base64
import json
import os
import subprocess
import sys
import time
import urllib.request
import wave

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import title as T  # noqa: E402

MODEL = os.environ.get("TTS_MODEL", "gemini-3.8-flash-lite-tts")
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
SR = 24000
VOICES = [("見本：四国めたん あまあま", None, 0), ("Leda", "若々しい", 0), ("Leda 高め", "若々しい＋高く", 1.08), ("Zephyr", "明るい", 0), ("Autonoe", "明るい", 0),
          ("Laomedeia", "はずむ", 0), ("Achernar", "やわらか", 0), ("Aoede", "軽やか", 0), ("Erinome", "すんだ", 0), ("Vindemiatrix", "やさしい", 0)]
TEXTS = [
    ("Say quickly and decisively, in one breath, as a 19-year-old Japanese woman", "どうすれば睡眠薬を飲まされない？"),
    ("Say calmly, like a 19-year-old Japanese university student explaining the news", "今年6月、東京近郊で、ペーパードライバー講習を受けていた30代の女性が、睡眠薬入りの飲み物を飲まされたとされる。"),
    ("Say gently and clearly, like a 19-year-old Japanese university student giving advice", "飲み物は、自分で買った、ふたの開いていない物だけ。"),
]


def tts(style, text, voice):
    body = {"contents": [{"parts": [{"text": text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    for k in range(4):
        try:
            req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
            r = json.load(urllib.request.urlopen(req, timeout=180))
            part = r["candidates"][0]["content"]["parts"][0]["inlineData"]
            x = np.frombuffer(base64.b64decode(part["data"]), np.int16).astype(np.float32) / 32768
            nz = np.where(np.abs(x) > 0.01)[0]
            return x[max(0, nz[0] - 300): nz[-1] + 600] if len(nz) else x
        except Exception as e:  # noqa: BLE001
            print("  retry", voice, type(e).__name__, getattr(e, "code", ""), flush=True)
            time.sleep(5 * (k + 1))
    raise RuntimeError("TTS failed")


def speed(x, k):
    src, dst = "/tmp/claude-0/s/217939950573/scratchpad/sp_in.wav", "/tmp/claude-0/s/217939950573/scratchpad/sp_out.wav"
    with wave.open(src, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-filter:a", f"atempo={k}", "-ar", str(SR), dst], check=True)
    with wave.open(dst) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def pitch(x, k):
    """声の高さだけ上げる（速さはそのまま）。"""
    src, dst = "/tmp/claude-0/s/217939950573/scratchpad/pt_in.wav", "/tmp/claude-0/s/217939950573/scratchpad/pt_out.wav"
    with wave.open(src, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", f"asetrate={int(SR * k)},aresample={SR},atempo={1 / k:.5f}", dst], check=True)
    with wave.open(dst) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def main(png, out):
    base = Image.open(png).convert("RGBA")
    tmp = out + "_parts"
    os.makedirs(tmp, exist_ok=True)
    parts = []
    import voices as VV
    for i, (name, feel, hi) in enumerate(VOICES):
        seg = [np.zeros(int(0.3 * SR), np.float32)]
        for j, (style, text) in enumerate(TEXTS):
            if feel is None:                    # 見本：VOICEVOX 四国めたん あまあま
                seg += [VV.say(text, 0, 0.0, j == 0), np.zeros(int(0.4 * SR), np.float32)]
                continue
            y = tts(style, text, name.split()[0])
            if hi:
                y = pitch(y, hi)
            if text == TEXTS[0][1]:            # タイトルコールは早口に（音の高さは変えずに 1.3 倍の速さ）
                y = speed(y, 1.3)
            seg += [y, np.zeros(int(0.4 * SR), np.float32)]
        x = np.concatenate(seg)
        x = x / (np.abs(x).max() + 1e-9) * 0.85
        wp = f"{tmp}/g{i}.wav"
        with wave.open(wp, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((x * 32767).astype(np.int16).tobytes())
        g = base.copy()
        d = ImageDraw.Draw(g)
        d.rounded_rectangle((60, 1660, 1020, 1800), 24, fill=(255, 255, 255, 235), outline=(20, 20, 24, 255), width=5)
        d.text((540, 1730), f"{'⓪①②③④⑤⑥⑦⑧⑨'[i]} {name}" + (f"（{feel}）" if feel else ""), font=T.F(54), fill=(20, 20, 24), anchor="mm")
        ip = f"{tmp}/g{i}.png"
        g.convert("RGB").save(ip)
        mp = f"{tmp}/g{i}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", ip, "-i", wp, "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p",
                        "-r", "30", "-c:a", "aac", "-ar", "44100", "-b:a", "192k", "-shortest", mp], check=True)
        parts.append(mp)
        print("voice", i + 1, name, f"{len(x) / SR:.1f}s", flush=True)
    lst = f"{tmp}/list.txt"
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
