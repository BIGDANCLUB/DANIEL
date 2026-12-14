"""声の見本：Gemini TTS（声の組み合わせA・B）と VOICEVOX を、同じセリフで聞きくらべる。"""
import io, json, os, sys, wave, urllib.request, urllib.parse
import numpy as np
sys.path.insert(0, "/home/user/DANIEL/shorts")
import tts_gemini as TG

OUT = os.path.dirname(os.path.abspath(__file__))
LINES = [  # (役, セリフ, 演技)
    ("minase", "あの、そこ2台分ですよ！", "相手の非をはっきり注意する。少しむっとして、まっすぐ"),
    ("kanamori", "は？知ってるけど？", "相手を見下して、鼻で笑うように速く"),
    ("kanamori", "残クレで買ったんだよ。返す時、金かかったらどうすんだ！", "いらだって、だんだん声を荒らげる。ガラの悪いチンピラ風"),
    ("minase", "5分たったら、ロック上がりますよ？", "冷静に、少しあきれて"),
    ("staff", "1台1枠で、停め直してください", "笑顔のままていねいに、でもきっぱり"),
    ("beginner", "す、すみません〜！", "初心者ドライバーがあせって、泣きそうに"),
    ("kanamori", "うそだろぉ！？", "信じられなくて絶叫する。声が裏返る"),
    ("kanamori", "2台分、取られた…", "がっくりして、泣き声で"),
    ("staff", "申し訳ございません、ちょうど売り切れました", "ていねいに、申し訳なさそうに"),
    ("minase", "いただきまーす♪", "とてもうれしそうに、明るく"),
    ("kanamori", "俺のプリン…", "めそめそ泣きながら、小さく"),
]
PROFILE = {
    "minase": "19歳の日本人女子大生。落ち着いた、かわいく澄んだ声。アニメの声優のように感情をはっきり出す。",
    "kanamori": "39歳の日本人男性。ガラの悪い小金持ちのチンピラ。だみ声ぎみで、見下した態度。アニメの悪役のように大げさに演技する。",
    "staff": "20代後半の日本人男性の喫茶店員。やさしく、ていねい。",
    "beginner": "20代の日本人女性の初心者ドライバー。あせっている。",
}
SETS = {
    "A": {"minase": "Leda", "kanamori": "Algenib", "staff": "Achird", "beginner": "Aoede"},
    "B": {"minase": "Kore", "kanamori": "Fenrir", "staff": "Puck", "beginner": "Zephyr"},
}
VV = {"minase": 0, "kanamori": 82, "staff": 52, "beginner": 8}

def read_wav(p):
    with wave.open(p) as w:
        sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x, sr

def resample(x, sr, to=24000):
    if sr == to: return x
    n = int(len(x) * to / sr); return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)

def vv(text, spk, out):
    q = urllib.parse.urlencode({"text": text, "speaker": spk})
    aq = json.loads(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:50021/audio_query?{q}", data=b"", method="POST")).read())
    aq.update(speedScale=1.25, intonationScale=1.4, outputSamplingRate=24000)
    wav = urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:50021/synthesis?speaker={spk}", data=json.dumps(aq).encode(), method="POST", headers={"Content-Type": "application/json"})).read()
    open(out, "wb").write(wav)

def join(parts, out):
    gap = np.zeros(int(0.35 * 24000), np.float32)
    a = np.concatenate([np.concatenate([p, gap]) for p in parts])
    a = a / (np.abs(a).max() + 1e-9) * 0.9
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes((a * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
  pass
for name, voices in (SETS.items() if __name__ == "__main__" else []):
    parts = []
    for i, (role, text, tone) in enumerate(LINES):
        p = os.path.join(OUT, f"gem{name}_{i:02d}.wav")
        if not os.path.exists(p):
            tc = {**TG.DEFAULTS, "voice": voices[role],
                  "style": f"# AUDIO PROFILE\n{PROFILE[role]}\n## THE SCENE\n縦型ショートの寸劇（ドライブマナー）。コインパーキングでのやり取り。\n### DIRECTOR'S NOTES\n棒読みにせず、ショート動画らしくテンポよく、感情を大げさに。間を空けない。"}
            TG.synthesize(tc, text, p, tone=tone)
        x, sr = read_wav(p); parts.append(resample(x, sr))
    join(parts, os.path.join(OUT, f"sample_gemini_{name}.wav")); print("done", name)
if __name__ == "__main__":
  parts = []
  for i, (role, text, tone) in enumerate(LINES):
    p = os.path.join(OUT, f"vv_{i:02d}.wav"); vv(text, VV[role], p)
    x, sr = read_wav(p); parts.append(resample(x, sr))
  join(parts, os.path.join(OUT, "sample_voicevox.wav")); print("done vv")
