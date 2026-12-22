from script import *
import base64, wave, json, os, urllib.request, urllib.error, difflib, subprocess, fcntl
import numpy as np

sys.path[:0] = [str(ROOT / x) for x in ("shorts", "shorts/overseas", "_work/overseas/fort/lib")]
import voice_batch as vb, tts_gemini as api

D = W / "speech"
D.mkdir(exist_ok=True)
R = 24000


def request(path, body):
    from datetime import datetime, timezone

    if datetime.now(timezone.utc) < datetime(2026, 12, 22, 8, 10, tzinfo=timezone.utc):
        raise SystemExit("JST 17:10 まで録音禁止")
    if (D / "daily-stop").exists():
        raise SystemExit("上限で停止")
    req = urllib.request.Request(
        api.API + "/" + path,
        json.dumps(body).encode(),
        headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"], "Content-Type": "application/json"},
    )
    if "-tts" in path:
        with (D / "calls").open("a+") as log:
            fcntl.flock(log, fcntl.LOCK_EX)
            log.seek(0)
            if max(2, len(log.readlines())) >= 8 or len(list(D.glob("take-*.count"))) >= 6:
                raise SystemExit("TTS budget used")
            (D / f"take-{len(list(D.glob('take-*.count'))) + 1}.count").touch(exist_ok=False)
            print(
                path,
                body["generationConfig"]["speechConfig"]["voiceConfig"]["prebuiltVoiceConfig"][
                    "voiceName"
                ],
                file=log,
                flush=True,
            )
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        detail = e.read().lower().replace(b"_", b"").replace(b" ", b"")
        if e.code == 429 and b"perday" in detail:
            (D / "daily-stop").touch()
            (W / "STATUS.txt").write_text("上限で停止\n")
            raise SystemExit("上限で停止")
        raise SystemExit(f"HTTP {e.code} {path}")


api._request = request


def read(p):
    with wave.open(str(p)) as f:
        return f.readframes(f.getnframes())


def samples(raw):
    return np.frombuffer(raw, "<i2") / 32768.0


def record(name, actor, lines):
    p = D / (name + ".wav")
    if not p.exists():
        head = vb.HEAD.replace(
            "A warm, friendly American narrator for a short animated how-to video about pets.",
            "American male documentary narrator. Low register, composed, authoritative.",
        ).replace(
            "natural, light storytelling.",
            "tight, urgent, quick delivery at 200 words per minute. Crisp falling cadences, never shout.",
        )
        raw, r = api._tts(dict(model="gemini-3.8-flash-tts", voice=actor), head + "\n".join(lines))
        assert r == R
        api._write(str(p), raw, R)
    return p


def check(p, expected):
    transcript = p.with_suffix(".txt")
    if not transcript.exists():
        parts = [
            dict(inlineData=dict(mimeType="audio/wav", data=base64.b64encode(p.read_bytes()).decode())),
            dict(
                text="Transcribe English verbatim, preserving every word and contraction. Spell numbers out in words. Return only the transcript."
            ),
        ]
        transcript.write_text(
            request("models/gemini-3.8-flash:generateContent", dict(contents=[dict(parts=parts)]))[
                "candidates"
            ][0]["content"]["parts"][-1]["text"]
        )
    a, b = words(expected), words(transcript.read_text())
    diff = [
        (a[i:j], b[k:l])
        for tag, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
        if tag != "equal"
    ]
    x = samples(read(p))
    pitch = []
    for i in range(0, len(x) - 1200, 360):
        y = x[i : i + 1200]
        if np.std(y) < 0.025:
            continue
        c = np.correlate(y, y, "full")[1199:]
        lag = c[102:360].argmax() + 102
        if c[lag] > 0.4 * c[0]:
            pitch.append(R / lag)
    med = np.median(pitch)
    print(p.stem, len(x) / R, "Hz", round(med, 1), "diff", diff, flush=True)
    return len(diff), med, p.stem


def pcm(x):
    return np.clip(x * 32767, -32767, 32767).astype("<i2").tobytes()


def filter_audio(x, effect="anull", rate=R):
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-f",
        "s16le",
        "-ar",
        str(R),
        "-ac",
        "1",
        "-i",
        "-",
        "-af",
        effect,
        "-ar",
        str(rate),
        "-f",
        "s16le",
        "-",
    ]
    return samples(subprocess.check_output(cmd, input=pcm(x)))


def align(x, expected):
    from pocketsphinx import Decoder

    d = Decoder(loglevel="ERROR")
    if not d.lookup_word("upwind"):
        d.add_word("upwind", "AH P W IH N D")
    d.set_align_text(" ".join(expected))
    d.start_utt()
    d.process_raw(pcm(filter_audio(x, rate=16000)), False, True)
    d.end_utt()
    marks = [
        (s.word.split("(")[0], s.start_frame, s.end_frame + 1)
        for s in d.seg()
        if not s.word.startswith(("<", "["))
    ]
    if [a[0] for a in marks] != expected:
        raise ValueError("alignment mismatch")
    return marks


def split(p, lines):
    raw = read(p)
    if len(lines) == 1:
        return [raw]
    parts = vb.cut_by_words(sys.modules[__name__], raw, R, lines, words) or vb.skill.split_longest(
        raw, R, lines
    )
    if parts:
        return parts
    # With no inter-paragraph pause, keep the full take and cut at word boundaries.
    m = align(samples(raw), words(" ".join(lines)))
    cuts = (
        [0]
        + [(m[i - 1][2] + m[i][1]) * 240 for i in np.cumsum([len(words(l)) for l in lines])[:-1]]
        + [len(raw)]
    )
    return [raw[a:b] for a, b in zip(cuts, cuts[1:])]


def master(paths):
    xs = []
    aligned = []
    for p, l in zip(paths, LINES):
        x = samples(read(p))
        m = [list(a) for a in align(x, words(l))]
        # Shorten only unvoiced gaps.
        for i in range(len(m) - 1, 0, -1):
            a, b = m[i - 1][2], m[i][1]
            if b - a > 24:
                x = np.r_[x[: (a + 10) * 240], x[(b - 10) * 240 :]]
                for k in m[i:]:
                    k[1] -= b - a - 20
                    k[2] -= b - a - 20
        xs.append(x)
        aligned.append(m)
    tempo = sum(map(len, xs)) / R / (78 - sum(GAPS) - BEAT_TOTAL)
    out = np.zeros(80 * R)
    start = 0
    marks = []
    for m, x, gap in zip(aligned, xs, GAPS):
        z = filter_audio(x, "atempo=%.6f,atempo=%.6f,highpass=f=70" % (tempo**0.5, tempo**0.5))
        # The tempo filter is linear, so carry the first alignment over instead of repeating it.
        r = len(z) / len(x) / 100
        a = [(w, s * r, e * r) for w, s, e in m]
        a[-1] = (a[-1][0], a[-1][1], len(z) / R)
        if len(marks) + 1 in BEATS:
            key, pause = BEATS[len(marks) + 1]
            j = index(len(marks) + 1, key)
            k = round((a[j - 1][2] + a[j][1]) * R / 2)
            z = np.r_[z[:k], np.zeros(round(R * pause)), z[k:]]
            a[j:] = [(w, s + pause, e + pause) for w, s, e in a[j:]]
        marks.append(a)
        out[start : start + len(z)] = z
        start += len(z) + round(gap * R)
    api._write(str(W / "voice.wav"), pcm(out[:start]), R)
    save_timing(marks, "recorded", len(words(" ".join(LINES))) / (start / R - sum(GAPS) - BEAT_TOTAL))


def batch():
    import hashlib

    folder = D / hashlib.sha256("\n".join(LINES).encode()).hexdigest()[:12]
    folder.mkdir(exist_ok=True)
    paths = [folder / f"{j + 1:02}.wav" for j in range(13)]
    todo = [j for j, p in enumerate(paths) if not p.exists()]
    for attempt in range(6):
        if not todo:
            break
        name = folder.name + "_" + "_".join(map(str, todo)) + "_" + str(attempt)
        group = [LINES[j] for j in todo]
        p = record(name, "Charon", group)
        whole = check(p, " ".join(group))
        try:
            parts = split(p, group)
        except (ValueError, RuntimeError):
            # Align against what was actually heard when a paragraph was omitted.
            heard = words(p.with_suffix(".txt").read_text())
            script = words(" ".join(group))
            m = align(samples(read(p)), heard)
            mapping = {}
            for i, k, length in difflib.SequenceMatcher(
                None, script, heard, autojunk=False
            ).get_matching_blocks():
                mapping.update({i + x: k + x for x in range(length)})
            raw = read(p)
            parts = []
            i = 0
            for line in group:
                count = len(words(line))
                if all(i + x in mapping for x in range(count)):
                    a = m[mapping[i]][1]
                    b = m[mapping[i + count - 1]][2]
                    parts.append(raw[max(0, a - 3) * 480 : (b + 3) * 480])
                else:
                    parts.append(None)
                i += count
        assert len(parts) == len(todo)
        if whole[0]:
            print("Checking divergent take paragraph by paragraph", flush=True)
        for j, raw in zip(todo, parts):
            if not raw or len(raw) / (2 * R) < len(words(LINES[j])) * 0.135:
                continue
            temp = D / f"{name}-p{j + 1}.wav"
            api._write(str(temp), vb.skill.trim(raw, R, keep=0.07), R)
            if check(temp, LINES[j])[0] == 0:
                try:
                    align(samples(read(temp)), words(LINES[j]))
                except (ValueError, RuntimeError):
                    continue
                paths[j].write_bytes(temp.read_bytes())
        todo = [j for j in todo if not paths[j].exists()]
    if todo:
        raise SystemExit(f"Needs review {todo}")
    master(paths)
    (W / "STATUS.txt").write_text("録音・照合済み\n")


if __name__ == "__main__" and sys.argv[1:] == ["record"]:
    batch()
