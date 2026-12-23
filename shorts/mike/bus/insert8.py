"""Insert the checked six-paragraph Charon take, retaining the old PCM on both sides."""

from voice import *

base = W / "review8/base"
lines = (HERE / "transcript.txt").read_text().splitlines()[10:16]
old = json.loads((base / "timing.json").read_text())
take = D / "insert8-1.wav"


def prepare():
    assert len(lines) == 6
    if not take.exists():
        record(take.stem, "Charon", lines)
    assert not check(take, " ".join(lines))[0]
    raw = read(take)
    m = align(samples(raw), words(" ".join(lines)))
    i = 0
    for j, l in enumerate(lines):
        last = i + len(words(l))
        a = 0 if not i else (m[i - 1][2] + m[i][1]) * 240
        b = len(raw) if last == len(m) else (m[last - 1][2] + m[last][1]) * 240
        path = D / f"insert8-n{j+1}.wav"
        piece = vb.skill.trim(raw[a:b], R, keep=0.07)
        if not path.exists():
            api._write(str(path), piece, R)
        assert read(path) == piece
        # One recognizer expands "window's" in the isolated line. The whole take
        # is also checked word for word above using the literal contraction.
        assert check(path, l)[0] == 0 or (
            j == 3
            and words(path.with_suffix(".txt").read_text().replace("window is", "window's"))
            == words(l)
        )
        start = (a + raw[a:b].index(piece)) / (2 * R)
        yield samples(piece), [
            (w, max(0, s * 0.01 - start), min(e * 0.01 - start, len(piece) / R))
            for w, s, e in m[i:last]
        ]
        i = last


def build():
    oldpcm = read(base / "voice.wav")
    rows = old["paragraphs"]
    lo, hi = [round(rows[i]["words"][0][1] * R) for i in (10, 11)]
    delta = 648 * (R // 24)
    buf = bytearray(2 * (hi - lo + delta))
    dest = rows[:10]
    ref = samples(oldpcm[2 * round(rows[7]["words"][0][1] * R) : 2 * lo])

    def level(x):
        power = (x[: len(x) // 480 * 480].reshape(-1, 480) ** 2).mean(axis=1)
        return np.sqrt(power[power > 0.00055].mean())

    k = 0
    for j, (x, marks) in enumerate(prepare()):
        span = (2.00, 3.12, 9.75, 5.33, 5.59, 5.80)[j]
        length = span - (0.20, 0.16, 0.16, 0.16, 0.19, 0.13)[j]
        # Compress only long in-sentence silences before pitch-preserving retiming.
        for i in range(len(marks) - 1, 0, -1):
            a, b = marks[i - 1][2], marks[i][1]
            if b - a > 0.32:
                x = np.r_[x[: round((a + 0.115) * R)], x[round((b - 0.115) * R) :]]
                marks[i:] = [(w, s - (b - a - 0.23), e - (b - a - 0.23)) for w, s, e in marks[i:]]
        z = filter_audio(x, f"atempo={len(x)/(R*length):.7f},highpass=f=70")
        z *= min(0.97 / max(abs(z)), level(ref) / level(z))
        step = len(z) / len(x)
        t = (lo + k) / R
        row = [[w, round(t + s * step, 4), round(t + e * step, 4)] for w, s, e in marks]
        row[0][1] = round(t, 4)
        row[-1][2] = round(t + len(z) / R, 4)
        assert all(a < b for w, a, b in row)
        dest.append(dict(p=11 + j, words=row))
        assert k + len(z) <= len(buf) // 2 and len(z) < round(span * R)
        buf[2 * k : 2 * (k + len(z))] = pcm(z)
        k += round(span * R)
    print("Last pause", (len(buf) // 2 - k) / R + span - len(z) / R)
    for row in rows[11:]:
        dest.append(
            dict(
                p=row["p"] + 5,
                words=[
                    [w, round(a + delta / R, 4), round(b + delta / R, 4)]
                    for w, a, b in row["words"]
                ],
            )
        )
    body = oldpcm[: lo * 2] + buf + oldpcm[hi * 2 :]
    assert body[2 * (hi + delta) :] == oldpcm[hi * 2 :] and len(body) - len(oldpcm) == 2 * delta
    old.update(duration=round(len(body) / (2 * R), 4), paragraphs=dest, insert_frames=648)
    paced = D / "insert8-paced.wav"
    if not paced.exists() or read(paced) != buf:
        api._write(str(paced), bytes(buf), R)
        paced.with_suffix(".txt").unlink(missing_ok=True)
    assert not check(paced, " ".join(lines))[0]
    api._write(str(W / "voice.wav"), body, R)
    TIMING.write_text(json.dumps(old, indent=1) + "\n")


if __name__ == "__main__":
    build()
