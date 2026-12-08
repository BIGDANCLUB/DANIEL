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
    "リーネ": {
        "text": "下がるな！剣が折れた者は、盾を持って門をふさげ！……あんなにきれいな仕事を見たのは、初めてだったわ。",
        "style": "24歳の女性騎士で、この国の王女。凛とした、まっすぐで力強い声。戦いでは声を張り、ふだんはやさしく品がある。",
        "voices": ["Zephyr", "Aoede", "Despina", "Callirrhoe", "Vindemiatrix"],
    },
    "竜王": {
        "text": "炉の火が消えた。三百年の盟約を、破ったのはだれだ。……ふん。やはりガントの弟子だな。",
        "style": "何千年も生きた赤い竜の王が人の姿になった大男。とても低く太く、威厳と迫力のある声。怒ると重く、笑うと豪快。",
        "voices": ["Algenib", "Orus", "Gacrux", "Iapetus", "Schedar"],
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
