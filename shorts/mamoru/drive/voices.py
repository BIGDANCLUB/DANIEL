"""女性の声の聞きくらべ：タイトルコールと本編の2行を、声ごとに続けて読む。画面はタイトルの画に声の名前。
usage: python3 voices.py <title.png> <out.mp4>"""
import io, json, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import title as T

VOICES = [("四国めたん ノーマル", 2, 0.0), ("四国めたん ノーマル 高め", 2, 0.06), ("四国めたん あまあま", 0, 0.0), ("春日部つむぎ", 8, 0.03), ("雨晴はう", 10, 0.0), ("春歌ナナ", 54, 0.0), ("小夜/SAYO", 46, 0.0), ("琴詠ニア", 74, 0.0)]
TEXTS = ["どうすれば睡眠薬を飲まされない？",
         "今年6月、東京近郊で、ペーパードライバー講習を受けていた30代の女性が、睡眠薬入りの飲み物を飲まされたとされる。",
         "飲み物は、自分で買った、ふたの開いていない物だけ。"]


def say(text, sp, pitch=0.0, fast=False):
    aq = json.loads(T.post("/audio_query", None, {"text": text, "speaker": sp}))
    aq.update(speedScale=1.38 if fast else 1.12, pitchScale=pitch, intonationScale=1.2, prePhonemeLength=0.05, postPhonemeLength=0.1, outputSamplingRate=T.SR, outputStereo=False)
    with wave.open(io.BytesIO(T.post("/synthesis", aq, {"speaker": sp}))) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def main(png, out):
    base = Image.open(png).convert("RGBA")
    tmp = out + "_parts"; os.makedirs(tmp, exist_ok=True)
    parts = []
    for i, (name, sp, pitch) in enumerate(VOICES):
        x = np.concatenate(sum([[say(t, sp, pitch, j == 0), np.zeros(int(0.35 * T.SR), np.float32)] for j, t in enumerate(TEXTS)], [np.zeros(int(0.3 * T.SR), np.float32)]))
        x = x / (np.abs(x).max() + 1e-9) * 0.85
        wp = f"{tmp}/v{i}.wav"
        with wave.open(wp, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(T.SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
        g = base.copy(); d = ImageDraw.Draw(g)
        lab = f"{'①②③④⑤⑥⑦⑧'[i]} {name}"
        d.rounded_rectangle((60, 1660, 1020, 1800), 24, fill=(255, 255, 255, 235), outline=(20, 20, 24, 255), width=5)
        d.text((540, 1730), lab, font=T.F(60), fill=(20, 20, 24), anchor="mm")
        ip = f"{tmp}/v{i}.png"; g.convert("RGB").save(ip)
        mp = f"{tmp}/v{i}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", ip, "-i", wp, "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p",
                        "-r", "30", "-c:a", "aac", "-ar", "44100", "-b:a", "192k", "-shortest", mp], check=True)
        parts.append(mp)
    lst = f"{tmp}/list.txt"
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
