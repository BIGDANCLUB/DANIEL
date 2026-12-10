"""声の選び直し：役ごとに候補の声で同じ文を読ませ、参考元の声と比べる。
（複数話者モードは読み方の指示を渡せないため、1つの声につき1回）

usage: python3 audition.py <参考の役の音声フォルダ> <出力フォルダ>
"""
import base64, json, os, sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import tts_gemini as tg  # noqa: E402

MODEL = "gemini-3.8-flash-tts"

ROLES = {
    "ユウリ": {
        "text": "俺はユウリ、十七歳。勇者パーティで、荷物持ちと道具係をしている。……弱点は……くすぐり？",
        "style": "17歳の少年。素直でまっすぐな、少し高めの若い男の子の声。明るさと誠実さがあり、ツッコミの所は少しとぼける。",
        "voices": ["Fenrir", "Puck", "Achird", "Zubenelgenubi", "Sadachbia", "Umbriel"],
    },
    "ミア": {
        "text": "ユウリ、おはよう。今日も早いね。……王女様、昨日も来てましたよね。",
        "style": "18歳の僧侶の女の子。やさしく明るい、かわいらしい声。やきもちを焼くときは、笑顔のまま少しむっとする。",
        "voices": ["Laomedeia", "Aoede", "Callirrhoe", "Despina", "Autonoe", "Sulafat"],
    },
    "ノクト": {
        "text": "小さき者。なぜ逃げぬ。……やっと、読んでくれた。三百年、待ってたんだ。",
        "style": "三百年封印されていた魔王。前半は巨大な竜として、低く太く地の底からひびく声。後半は少年の姿に戻り、泣きながら少し高く弱々しい声で話す。",
        "voices": ["Iapetus", "Algenib", "Rasalgethi", "Schedar", "Alnilam", "Orus"],
    },
}


def tts_pair(style, text, v1, v2):
    prompt = (f"# AUDIO PROFILE\n{style}\nA と B は別々の人。それぞれ同じ文を、同じ読み方で読む。A と B の間は2秒あける。"
              f"\n### DIRECTOR'S NOTES\n指示文は読まず、TRANSCRIPT の日本語だけを読み上げること。\n#### TRANSCRIPT\nA: {text}\nB: {text}")
    body = {
        "contents": [{"parts": [{"text": prompt.replace(f"A: {text}\nB: {text}", text), "speechMetadata": {"speaker": "A"}},
                                {"text": text, "speechMetadata": {"speaker": "B"}}]}],
        "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"multiSpeakerVoiceConfig": {
            "speakerVoiceConfigs": [
                {"speaker": "A", "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": v1}}},
                {"speaker": "B", "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": v2}}}]}}},
    }
    res = tg._request(f"models/{MODEL}:generateContent", body)
    part = res["candidates"][0]["content"]["parts"][0]["inlineData"]
    pcm, ch, w, rate = tg.decode_audio(base64.b64decode(part["data"]), part.get("mimeType", ""))
    return pcm, rate


def split2(pcm, rate):
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    win = int(0.01 * rate)
    fr = len(a) // win
    db = 20 * np.log10(np.sqrt((a[:fr * win].reshape(fr, win) ** 2).mean(1)) + 1e-9)
    q = db < -38
    loud = np.where(~q)[0]
    s0, s1 = loud[0], loud[-1]
    best, i = (0, None), s0
    while i < s1:
        if q[i]:
            j = i
            while j < s1 and q[j]:
                j += 1
            if j - i > best[0]:
                best = (j - i, (i + j) // 2)
            i = j
        else:
            i += 1
    c = best[1] * win
    return pcm[:c * 2], pcm[c * 2:]


PAIR = False   # 2人まとめての生成は、この TTS モデルでは切り分けに失敗しやすいので使わない（2026-12-10）


def main():
    """聞きくらべ用の音を作る。2つの声を1回の生成で読ませて（multi-speaker）、回数を半分にする。"""
    from gemini_voice import trim
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for role, r in ROLES.items():
        todo = [v for v in r["voices"] if not os.path.exists(os.path.join(out, f"{role}_{v}.wav"))]
        style = f"{r['style']}\n指示文は読まず、日本語の文だけを読み上げること。"
        while todo:
            pair, todo = todo[:2], todo[2:]
            print(role, " / ".join(pair), flush=True)
            if PAIR and len(pair) == 2:
                try:
                    pcm, rate = tts_pair(style, r["text"], *pair)
                    a, b = split2(pcm, rate)
                    if tg.plausible(a, rate, r["text"]) and tg.plausible(b, rate, r["text"]):
                        tg._write(os.path.join(out, f"{role}_{pair[0]}.wav"), trim(a, rate), rate)
                        tg._write(os.path.join(out, f"{role}_{pair[1]}.wav"), trim(b, rate), rate)
                        continue
                    print("  2人分をうまく分けられない → 1人ずつ作る", flush=True)
                except Exception as e:
                    if "上限" in str(e):
                        raise
                    print("  2人まとめて失敗 → 1人ずつ作る", e, flush=True)
            for v in pair:
                prompt = (f"# AUDIO PROFILE\n{r['style']}\n### DIRECTOR'S NOTES\n指示文は読まず、TRANSCRIPT の日本語だけを読み上げること。"
                          f"\n#### TRANSCRIPT\n{r['text']}")
                pcm, rate = tg._tts({"model": MODEL, "voice": v}, prompt)
                tg._write(os.path.join(out, f"{role}_{v}.wav"), trim(pcm, rate), rate)

if __name__ == "__main__":
    main()
