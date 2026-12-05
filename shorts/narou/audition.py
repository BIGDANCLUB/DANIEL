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
    "ボルグ（語り）": {
        "text": "俺は、ボルグ。45歳。この竜舎で、竜の世話をしている。俺が世話しているのは、いちばん奥の部屋の、一頭だけだ。",
        "style": "45歳の男性。王宮の竜舎番。低めで落ち着いた、誠実で温かい声。一人称の語り。淡々と、でも感情がにじむ。聞き取りやすく。",
        "voices": ["Iapetus", "Orus", "Charon", "Sadaltager"],
    },
    "ケチャール": {
        "text": "寝てる！寝てるだけの竜に、牛半頭！老いぼれ竜の世話係なんか、もう、いらねえよ！",
        "style": "28歳の若い貴族の男性。高めで鼻にかかった、いばった声。人を見下して大笑いする。大げさに。",
        "voices": ["Fenrir", "Puck", "Zephyr", "Enceladus"],
    },
    "グラウ": {
        "text": "この者を追い出すなら、我も、この国を出る。若い竜たちも、連れていく。",
        "style": "何百年も生きた竜が人の姿になった女性。低めで威厳のある、落ち着いた声。古風な話し方。",
        "voices": ["Gacrux", "Kore", "Pulcherrima", "Erinome"],
    },
    "国王": {
        "text": "三百年前。この地は、人の住めない、雪と氷の土地だった。初代の王は、グラウ様と、盟約を結んだ。",
        "style": "50代後半の国王。重みのある、威厳と温かみのある男性の声。",
        "voices": ["Alnilam", "Algieba", "Schedar", "Rasalgethi"],
    },
    "ピピ": {
        "text": "ボルグさん！おはようございます！グラウ様、今日も、起きませんね。",
        "style": "12歳の男の子。元気で素直、少し高い声。",
        "voices": ["Leda", "Laomedeia", "Autonoe", "Achird"],
    },
}


def tts_pair(style, text, v1, v2):
    body = {
        "systemInstruction": {"parts": [{"text": f"{style}\nA と B は別々の人。それぞれ同じ文を、同じ読み方で読む。A と B の間は2秒の無音をあける。"}]},
        "contents": [{"parts": [{"text": text, "speechMetadata": {"speaker": "A"}},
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


def main():
    from gemini_voice import trim
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for role, r in ROLES.items():
        for v in r["voices"]:
            f = os.path.join(out, f"{role}_{v}.wav")
            if os.path.exists(f):
                continue
            print(role, v, flush=True)
            prompt = (f"# AUDIO PROFILE\n{r['style']}\n### DIRECTOR'S NOTES\n指示文は読まず、TRANSCRIPT の日本語だけを読み上げること。"
                      f"\n#### TRANSCRIPT\n{r['text']}")
            for n in range(3):
                pcm, rate = tg._tts({"model": MODEL, "voice": v}, prompt)
                pcm = trim(pcm, rate)
                if tg.plausible(pcm, rate, r["text"]):
                    break
                print("  長すぎる（指示まで読んだ）→ 作り直し", flush=True)
            tg._write(f, pcm, rate)


if __name__ == "__main__":
    main()
