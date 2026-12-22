# Gemini TTS Lite で試し声を作る（本番の音声は変えない）。キーは表示しない。
import os, sys, json, base64, wave, time, urllib.request, urllib.error
from pathlib import Path
KEY = os.environ.get("GEMINI_API_KEY")
if not KEY:
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
        KEY = winreg.QueryValueEx(k, "GEMINI_API_KEY")[0]
MODEL = "gemini-3.8-flash-lite-tts"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
TEXT = ("渋谷でJRに乗る人が、23年で1日およそ10万人減りました。"
        "山手線には、乗る人がおよそ2.5倍になった駅もあります。"
        "まずは大崎。1日およそ5万7千人から、13万8千人へ。前半だけで、およそ2.4倍です。")
STYLE = "データ解説動画のナレーター。落ち着いた声で、はっきり、テンポよく、聞き取りやすく読む。数字は正確に、間延びさせない。"
OUT = Path("out/voice_trial"); OUT.mkdir(parents=True, exist_ok=True)
for v in sys.argv[1:]:
    dest = OUT / f"gemini_lite_{v}.wav"
    if dest.exists(): print(v, "作成済み"); continue
    body = {"contents": [{"role": "user", "parts": [{"text": TEXT, "speech_metadata": {"style": STYLE}}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"voice": v}}}}
    for attempt in range(6):
        req = urllib.request.Request(URL, data=json.dumps(body).encode(), method="POST",
                                     headers={"Content-Type": "application/json", "x-goog-api-key": KEY})
        try:
            with urllib.request.urlopen(req, timeout=180) as r: resp = json.load(r)
            break
        except urllib.error.HTTPError as e:
            d = e.read().decode("utf-8", "replace")
            print(v, "HTTP", e.code, d[:300].replace("\n", " "))
            if e.code in (429, 500, 502, 503, 504) and attempt < 5: time.sleep(min(60, 5 * 2 ** attempt)); continue
            resp = None; break
    if not resp: continue
    parts = resp["candidates"][0]["content"]["parts"]
    pcm = b"".join(base64.b64decode(p["inlineData"]["data"]) for p in parts if "inlineData" in p)
    mime = next(p["inlineData"].get("mimeType", "") for p in parts if "inlineData" in p)
    rate = int(mime.split("rate=")[1].split(";")[0]) if "rate=" in mime else 24000
    if pcm[:4] == b"RIFF":  # audio/wav で返るときはそのまま保存
        dest.write_bytes(pcm)
    else:
        with wave.open(str(dest), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm)
    print(v, f"{len(pcm) / 2 / rate:.1f} 秒", mime)
