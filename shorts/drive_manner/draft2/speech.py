"""Recover the phoneme timing of the approved takes from VOICEVOX 0.25.2."""

import json
import wave
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

audio = Path("../audio")
out = Path("queries")
out.mkdir(exist_ok=True)
events = []
for i, line in enumerate(json.loads((audio / "timing.json").read_text()), 1):
    stem = f"{i:02}_{line['id']}"
    info = json.loads((audio / "takes" / f"{stem}.json").read_text())
    file = out / f"{stem}.json"
    if not file.exists():
        url = "http://127.0.0.1:50021/audio_query?" + urlencode(
            {"speaker": line["id"], "text": info["words"]}
        )
        query = json.load(urlopen(url, data=b""))
        assert query["kana"] == info["kana"]
        query.update(
            prePhonemeLength=0.058,
            postPhonemeLength=0.086,
            speedScale=info["speed"],
            intonationScale=1.14 if line["id"] == 82 else 1.04,
            pitchScale=-0.043 if i == 19 else 0.016 if i in (8, 15, 17) else 0.0,
        )
        file.write_text(json.dumps(query, indent=2, ensure_ascii=False))
    q = json.loads(file.read_text())
    with wave.open(str(audio / "takes" / f"{stem}.wav")) as w:
        length = w.getnframes() / w.getframerate()
    moras = []
    for p in q["accent_phrases"]:
        moras += p["moras"]
        if p["pause_mora"]:
            moras.append(p["pause_mora"])
        elif p["is_interrogative"] and p["moras"][-1]["pitch"] > 0:
            moras.append({"vowel": p["moras"][-1]["vowel"], "vowel_length": 0.15})

    # Match the 256-sample units used by the 24 kHz synthesis decoder.
    def ticks(sec, speed=q["speedScale"]):
        return round((sec or 0) * 24000 / (256 * speed))

    time = ticks(0.058)
    marks = []
    for m in moras:
        begin = time
        time += ticks(m.get("consonant_length"))
        end = time + ticks(m["vowel_length"])
        marks.append((begin, time, end, m["vowel"], m.get("consonant")))
        time = end
    time += ticks(0.086)
    print(
        stem, "wav minus predicted (ms)", round(1000 * (length - time * 256 / 24000), 2)
    )

    def sec(t, offset=line["wav_offset"], length=length, time=time):
        return round(offset + length * t / time, 5)

    for b, a, e, v, c in marks:
        events.append([line["id"], sec(b), sec(a), sec(e), v, c])
Path("moras.json").write_text(json.dumps(events, ensure_ascii=False))
