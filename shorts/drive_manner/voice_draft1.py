"""Read the approved lines verbatim. Cache takes and mix the 50-second soundtrack."""

import io
import json
import sys
import urllib.parse
import urllib.request
import wave
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parent
OUT = BASE / "audio"
TAKES = OUT / "takes"
TAKES.mkdir(exist_ok=True, parents=True)
SR = 24000
DURATION = 50
ROLES = {"男": 82, "水無瀬": 0, "店員": 52}
YELLOW = [
    "２台分",
    "知ってる",
    "嫌",
    "もう一台",
    "残クレ",
    "あんた",
    "お店の人",
    "まだある",
    "プリン",
    "白線",
    "俺",
    "停め直し",
    "取っといて",
    "できません",
    "よしっ",
    "お待たせ",
    "俺の",
    "いただきます",
    "プリン",
]


def lines():
    script = (BASE / "scripts.md").read_text().split("## 案1　")[1].split("## 案2")[0]
    result = []
    for row in script.splitlines():
        if not row.startswith("|") or "–" not in row:
            continue
        span, person, caption, _ = row.strip("|").split("|")
        if person not in ROLES:
            continue
        start, end = map(float, span.split("–"))
        i = len(result)
        assert YELLOW[i] in caption
        result.append(
            {
                "start": start,
                "end": end,
                "role": person,
                "id": ROLES[person],
                "caption": caption,
                "highlight": YELLOW[i],
            }
        )
    assert len(result) == 19
    return result


def request(api, role, body=None, **params):
    path = (
        "http://127.0.0.1:50021/"
        + api
        + "?"
        + urllib.parse.urlencode(dict(speaker=role, **params))
    )
    req = urllib.request.Request(
        path,
        b"" if body is None else json.dumps(body).encode(),
        {"Content-Type": "application/json"},
    )
    return urllib.request.urlopen(req, timeout=180).read()


def read(f):
    with wave.open(f) as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (SR, 1, 2)
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768


def write(path, x):
    with wave.open(str(path), "wb") as wav:
        wav.setparams((1, 2, SR, 0, "NONE", ""))
        wav.writeframes((np.clip(x, -0.995, 0.995) * 32767).astype("<i2").tobytes())


def take(i, line):
    # Explicit readings for the loan term and the parking verb.
    words = (
        line["caption"]
        .replace("／", "")
        .replace("２台分", "二台分")
        .replace("残クレ", "ざんクレ")
        .replace("停め", "とめ")
        .replace("白線", "はくせん")
    )
    role = line["id"]
    path = TAKES / f"{i:02d}_{role}.wav"
    cache = path.with_suffix(".json")
    duration = line["end"] - line["start"]
    if path.exists() and cache.exists() and "--fresh" not in sys.argv:
        saved = json.loads(cache.read_text())
        if saved["words"] == words and saved["duration"] == duration:
            return read(str(path)), saved["speed"]
    query = json.loads(request("audio_query", role, text=words))
    speed = {0: 1.02, 82: 1.008, 52: 1.01}[role]
    if i == 19:
        speed = 0.815
    query.update(
        prePhonemeLength=0.058,
        postPhonemeLength=0.086,
        outputSamplingRate=SR,
        speedScale=speed,
        intonationScale=1.14 if role == 82 else 1.04,
        pitchScale=-0.043 if i == 19 else 0.016 if i in (8, 15, 17) else 0.0,
    )
    for attempt in range(5):
        data = request("synthesis", role, query)
        x = read(io.BytesIO(data))
        if len(x) / SR <= duration - 0.027:
            break
        query["speedScale"] *= len(x) / SR / (duration - 0.046) * 1.016
    assert len(x) / SR < duration
    path.write_bytes(data)
    cache.write_text(
        json.dumps(
            {
                "words": words,
                "duration": duration,
                "speed": query["speedScale"],
                "kana": query["kana"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return x, query["speedScale"]


def effects():
    # All sounds below are synthesised from oscillators and filtered noise.
    x = np.zeros(SR * DURATION)
    rng = np.random.default_rng(27)

    def part(t, d, level, f, fall=4, bend=0, noise=0):
        i = round(SR * t)
        u = np.arange(min(round(SR * d), len(x) - i)) / SR
        env = (
            np.minimum(u * 560, 1) * np.exp(-fall * u / d) * np.minimum((d - u) * 70, 1)
        )
        y = np.sin(2 * np.pi * (u * f + u * u * bend / 2))
        if noise:
            y = np.convolve(
                rng.normal(size=len(u)), np.hanning(noise), mode="same"
            ) / np.sqrt(noise)
        x[i : i + len(u)] += level * env * y

    for t in [0, 32.41]:
        for f in [44, 88, 132, 221]:
            part(t, 13.4 if t == 0 else 4.2, 0.004, f, 0.34)
    part(0, 14, 0.019, 0, 0.34, noise=38)
    part(14, 36, 0.008, 0, 0.17, noise=23)
    for t in (14.11, 36.75):
        for dt, p in [(0, 1), (0.131, 1.224), (0.356, 1)]:
            for freq, amp in [(1320, 0.058), (2829, 0.017), (3692, 0.007)]:
                part(t + dt, 1.14, amp, freq * p, 5.2)
    for t in (13.67, 14.02, 14.39, 14.74, 36.92, 37.27, 37.62):
        part(t, 0.117, 0.043, 141, 4, -271)
        part(t, 0.08, 0.031, 0, 5, noise=9)
    for t in (33.45, 35.01):
        part(t, 1.43, 0.042, 97, 1.7, -24)
        part(t, 1.43, 0.054, 0, 2, noise=36)
    for t in (15.05, 16.05, 25.05, 45.3):
        part(t, 0.554, 0.044, 946, 5)
        part(t + 0.087, 0.59, 0.023, 1419, 5)
    part(38.1, 2.68, 0.021, 0, 0.3, noise=13)
    for t in (40.86, 45.29):
        part(t, 0.349, 0.048, 2284, 7)
        part(t, 0.194, 0.028, 912, 4)
    for t in (46.02, 47.28, 48.54):
        part(t, 0.236, 0.153, 196, 6, -586)
        part(t, 0.183, 0.107, 0, 7, noise=7)
    return x


def main():
    slots = lines()
    track = np.zeros((3, DURATION * SR))
    table = [
        "# 案1　声のタイミング",
        "",
        "VOICEVOX　四国めたん（あまあま 0）・青山龍星（不機嫌 82）・雀松朱司（ノーマル 52）",
        "",
        "字幕の枠と、録音の中で声が出ている区間を秒で表示。録音の前後の小さな無音は発声に含めません。",
        "",
        "|番号|役|ID|字幕|発声|速さ|セリフ|",
        "|---|---|---|---|---|---|---|",
    ]
    for i, line in enumerate(slots, 1):
        x, speed = take(i, line)
        start = line["start"]
        end = line["end"]
        offset = round((start + min(0.144, (end - start - len(x) / SR) * 0.28)) * SR)
        db = abs(x)
        voiced = np.where(db > db.max() * 0.027)[0]
        x *= min(0.84 / db.max(), 0.15 / np.sqrt(np.mean(x[voiced] ** 2)))
        a, b = [(offset + j) / SR for j in (voiced[0], voiced[-1])]
        line.update(
            voice_start=round(a, 4),
            voice_end=round(b, 4),
            wav_offset=round(offset / SR, 5),
        )
        assert a >= start and b < end
        track[[0, 82, 52].index(line["id"]), offset : offset + len(x)] = x
        table.append(
            f"|{i:02d}|{line['role']}|{line['id']}|{start:g}–{end:g}|{a:.2f}–{b:.2f}|{speed:.2f}|{line['caption']}|"
        )
        print(table[-1], flush=True)
    lip = np.sqrt((track.reshape(3, -1, SR // 30) ** 2).mean(axis=2))
    lips = np.clip(
        (
            np.stack(
                [np.convolve(row, [0.18, 0.64, 0.18], mode="same") for row in lip],
                axis=1,
            )
            - 0.006
        )
        / 0.103,
        0,
        1,
    )
    (OUT / "lips.json").write_text(json.dumps(lips.round(3).tolist()))
    (OUT / "timing.json").write_text(json.dumps(slots, ensure_ascii=False, indent=2))
    (OUT / "TIMING.md").write_text("\n".join(table) + "\n")
    mix = track.sum(axis=0) + effects()
    mix *= 0.923 / max(abs(mix))
    write(OUT / "mix.wav", mix)


if __name__ == "__main__":
    main()
