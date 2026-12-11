"""身を守るシリーズのナレーション（VOICEVOX）。行ごとに声を作り、字幕の切れ目（「/」）ごとの時刻も出す。
usage: python3 voice.py hakubacho   → hakubacho/voice/line_XX.wav と hakubacho/voice/timing.json
字幕の時刻：行の声のモーラの長さを足していき、各切れ目の「そこまでのモーラ数」の時刻を頭にする。"""
import importlib
import io
import json
import re
import os
import sys
import urllib.parse
import urllib.request
import wave

import numpy as np

URL = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
SR = 24000


def post(path, data=None, params=None):
    q = urllib.parse.urlencode(params or {})
    req = urllib.request.Request(f"{URL}{path}?{q}", data=json.dumps(data).encode() if data is not None else b"",
                                 method="POST", headers={"Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=120).read()


def query(text, speaker, kana=None):
    aq = json.loads(post("/audio_query", None, {"text": text, "speaker": speaker}))
    if kana:
        try:
            aq["accent_phrases"] = json.loads(post("/accent_phrases", None, {"text": kana, "speaker": speaker, "is_kana": "true"}))
        except Exception as e:  # noqa: BLE001
            print("  kana を読めませんでした（ふつうの読みを使う）:", kana, e)
    return aq


def moras(aq):
    """[(モーラの文字, 長さ秒)]（句の間の pause も入れる）。speedScale で割る。"""
    out = []
    for ph in aq["accent_phrases"]:
        for m in ph["moras"]:
            out.append((m["text"], (m.get("consonant_length") or 0) + m["vowel_length"]))
        if ph.get("pause_mora"):
            out.append(("、", ph["pause_mora"]["vowel_length"]))
    sp = aq["speedScale"]
    return [(t, d / sp) for t, d in out]


def count_morae(text, speaker):
    aq = json.loads(post("/audio_query", None, {"text": text, "speaker": speaker}))
    return sum(len(p["moras"]) for p in aq["accent_phrases"])


def build(name):
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, os.path.join(here, name))
    S = importlib.import_module("script")
    out = os.path.join(here, name, "voice")
    os.makedirs(out, exist_ok=True)
    t = S.LEAD
    timing = []
    for k, L in enumerate(S.LINES):
        if L.get("rewind"):
            timing.append(dict(L, start=round(t, 3), dur=L["rewind"], caps=[]))
            t += L["rewind"] + S.GAP
            continue
        chunks = L["text"].split("/")
        READ = getattr(S, "READ", {})                       # 読み方の置きかえ（字幕の文字はそのまま）
        rd = lambda c: __import__("functools").reduce(lambda a, kv: a.replace(*kv), READ.items(), c)
        aq = query("".join(rd(c) for c in chunks), S.SPEAKER, L.get("kana"))
        aq.update(speedScale=S.SPEED, pitchScale=S.PITCH, intonationScale=S.INTONATION, prePhonemeLength=0.0,
                  postPhonemeLength=0.05, outputSamplingRate=SR, outputStereo=False)
        wav = post("/synthesis", aq, {"speaker": S.SPEAKER})
        with wave.open(io.BytesIO(wav)) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        ms = moras(aq)
        # 字幕の切れ目：切れ目ごとのモーラ数（単独で読ませた数）を、行の中のモーラ列にあてはめる
        cnt = [count_morae(rd(c), S.SPEAKER) for c in chunks]
        voiced = [i for i, (tx, _) in enumerate(ms) if tx != "、"]
        tot = len(voiced)
        scale = tot / max(1, sum(cnt))
        acc = [0.0]
        for _, d in ms:
            acc.append(acc[-1] + d)
        caps, c0 = [], 0.0
        for j, c in enumerate(chunks):
            idx = min(tot - 1, int(round(c0)))
            caps.append(dict(text=c.rstrip("、。"), t=round(acc[voiced[idx]], 3)))
            c0 += cnt[j] * scale
        p = os.path.join(out, f"line_{k:02d}.wav")
        with wave.open(p, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
        d = len(x) / SR
        for c in caps:
            c["t"] = round(t + c["t"], 3)
        timing.append(dict(L, start=round(t, 3), dur=round(d, 3), wav=p, caps=caps, reading="".join(m for m, _ in ms)))
        print(f"{k:02d} {d:5.2f}s  " + "".join(m for m, _ in ms), flush=True)
        t += d + L.get("gap", S.GAP) + (getattr(S, "PAUSE_AFTER_DEMO", 0.0) if L["text"].rstrip("、。").endswith("でも") else 0.0)
    total = round(t - S.GAP + S.TAIL, 2)
    json.dump(dict(total=total, lines=timing), open(os.path.join(out, "timing.json"), "w"), ensure_ascii=False, indent=1)
    nchar = sum(len(re.sub("[/、。]", "", L["text"])) for L in S.LINES)
    print(f"total {total}s, {nchar}文字, {nchar / total:.1f}文字/秒")


if __name__ == "__main__":
    build(sys.argv[1])
