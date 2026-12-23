"""Local tests. No network, TTS request, restore or mutation of input takes."""

from script import *
import tempfile, math


def verify():
    from overlay import CAPS
    import voice as v

    assert len(SHOTS) == 34 + len(INSERT) and len(ROWS) == 18 and 100 <= END <= 105
    assert all(a <= b for a, b in zip([s for s, _, _, _ in CAPS], [e for _, e, _, _ in CAPS]))
    assert len(words(" ".join(LINES))) == sum(map(len, ROWS))
    for source in ["shots.py", "sound.py", "overlay.py", "escape8.py", "panels8.py"]:
        for match in re.finditer(
            r"""when\((\d+),\s*["']([^"']+)["']\)""", (HERE / source).read_text()
        ):
            when(int(match[1]), match[2])
    # Check that the cut boundaries and peaks follow the current reading.
    assert 6 <= END - SHOTS["porch"][0] <= 9
    assert SHOTS["escape"][0] < when(10, "push") < SHOTS["escape"][1]
    assert 0 <= SHOTS["escape"][1] - ROWS[9][-1][2] < 1 / 8
    assert SHOTS["escape"][1] == when(11, "first")
    assert abs(SHOTS["react"][1] - SHOTS["react"][0] - 1.5) < 1e-6
    assert SHOTS["wreck"][0] == when(4, "of the engine")
    assert SHOTS["roll"][0] < when(4, "slams") < SHOTS["roll"][1]
    assert SHOTS["engine"][0] < when(4, "flames") < SHOTS["engine"][1]
    assert min(b - a for a, b in SHOTS.values()) > 0.125
    assert all(shot(a) == name for name, (a, b) in SHOTS.items())
    assert SHOTS["chase"][0] < when(18, "another day") < SHOTS["catch"][0]
    verify_splice(v)
    verify_diagrams()
    original = v.read(v.D / "Charon.wav")
    assert len(v.align(v.samples(original), words(LINES[5]))) == 15
    with tempfile.TemporaryDirectory(dir=W) as d:
        p = Path(d) / "batch.wav"
        with wave.open(str(p), "wb") as f:
            f.setparams((1, 2, v.R, 0, "NONE", ""))
            f.writeframes((b"\x00" * 48000).join([original] * len(ROWS)))
        parts = v.split(p, [LINES[5]] * len(ROWS))
        assert (
            len(parts) == len(ROWS)
            and sum(map(len, parts)) == len(original) * len(ROWS) + 48000 * (len(ROWS) - 1)
            and min(map(len, parts)) >= len(original) - 1200
        )
    print(
        len(CAPS),
        "groups;",
        sum(map(len, ROWS)),
        "aligned words;",
        END,
        "seconds;",
        math.ceil(END * 24),
        "frames",
    )


def verify_splice(v):
    base = W / "review8/base"
    old = json.loads((base / "timing.json").read_text())
    past = (base / "transcript.txt").read_text().splitlines()
    assert past[:10] == LINES[:10] and past[11:] == LINES[16:]
    assert old["paragraphs"][:10] == DATA["paragraphs"][:10]
    assert all(2 <= SHOTS[n][1] - SHOTS[n][0] <= 4 for n in INSERT)
    shift = DATA["insert_frames"]
    assert shift == round((END - old["duration"]) * 24)
    for i in range(2):
        for (w, a, b), (x, s, e) in zip(
            old["paragraphs"][11 + i]["words"], ROWS[16 + i], strict=True
        ):
            assert w == x and max(abs((s - a) * 24 - shift), abs((e - b) * 24 - shift)) < 1e-6
    read = v.read
    orig = read(base / "voice.wav")
    new = read(W / "voice.wav")
    first, last = [2 * round(24000 * old["paragraphs"][i]["words"][0][1]) for i in (10, 11)]
    assert len(new) - len(orig) == shift * 2000
    assert orig[:first] == new[:first] and orig[last:] == new[last + shift * 2000 :]
    assert abs(len(new) / 48000 - END) < 0.0001
    for name in ("insert8-1", "insert8-paced"):
        path = W / "speech" / f"{name}.txt"
        assert words(path.read_text()) == words(" ".join(LINES[10:16]))
    assert new[first : last + shift * 2000] == read(W / "speech/insert8-paced.wav")
    for a, b in zip(ROWS, LINES, strict=True):
        assert [w for w, _, _ in a] == words(b)
        assert all(x < y for _, x, y in a)
        assert all(x[2] <= y[1] for x, y in zip(a, a[1:]))


def verify_diagrams():
    from panels8 import notes
    from PIL import Image, ImageDraw

    def drawn(k):
        t = k / 24
        n = shot(t)
        a, b = SHOTS[n]
        lines = []
        notes(
            ImageDraw.Draw(Image.new("RGB", (1080, 1920))),
            lambda text, *args: lines.append(text),
            n,
            t,
            (t - a) / (b - a),
        )
        return lines

    glass = math.ceil(when(13, "some") * 24)
    assert "LAMINATED GLASS" in drawn(glass)
    assert "TEMPERED GLASS" in drawn(glass - 9)
    force = math.ceil(when(14, "eighty") * 24)
    assert not drawn(force - 1)
    assert "85 lb" in drawn(force) and any("NTSB" in txt for txt in drawn(force))
    assert not drawn(math.ceil(when(14, "so") * 24))


def check_delivery():
    from review8 import verify_review, LOOK
    from reuse import audit
    from PIL import Image

    verify_review()
    audit()
    for label in LOOK:
        with Image.open(W / f"look9_{label}.jpg") as im:
            assert im.size == (1080, 1920)
            im.verify()
    with Image.open(W / "new9_sheet.jpg") as im:
        assert im.size == (2528, 4688)
        im.verify()


def check_looks():
    from reel import CHANGED, SERIES, indices, source, DIR, FPS
    from finish3 import still, COMPARE
    import cv2
    import numpy as np
    from PIL import Image

    def image(path, dims):
        with Image.open(path) as im:
            im.load()
            assert im.format == "JPEG" and im.size == dims, path
            a = np.asarray(im.resize((60, 100)))
            assert a.std() > 8, path

    paths = {still(n, j) for n in CHANGED for j in range(3)}
    assert paths == set(W.glob("look3_*.jpg"))
    for p in paths:
        image(p, (1080, 1920))
    image(W / "contact3.jpg", (2789, 4128))
    image(W / "gesture3.jpg", (1269, 2406))
    for n in CHANGED:
        keys, run = indices(n)
        for k in set(keys + run):
            assert shot(k / FPS) == n
            image(source(n, k), (720, 1280))
        if n in SERIES:
            assert len(run) == 6 and np.all(np.diff(run) == 1)
            for k in run:
                image(COMPARE / f"{n}_{k:04}.jpg", (1080, 1920))
            image(COMPARE / f"{n}_pairs.jpg", (1656, 1056))
            log = json.loads((COMPARE / f"{n}.json").read_text())
            assert log["frames"] == run and np.isfinite(log["stats"]).all()
    a, _, b = indices("hug")[0]
    for k in range(a, b + 1):
        image(source("hug", k), (720, 1280))
    clip = cv2.VideoCapture(str(W / "hug3.mp4"), cv2.CAP_FFMPEG, [cv2.CAP_PROP_N_THREADS, 1])
    assert clip.get(cv2.CAP_PROP_FPS) == FPS
    prev = None
    for i in range(b - a + 1):
        ok, pic = clip.read()
        assert ok and pic.shape == (1920, 1080, 3)
        if prev is not None:
            assert cv2.norm(prev, pic, cv2.NORM_L1) > 0
        prev = pic
    assert not clip.read()[0]
    clip.release()
    assert "第3稿" in (W / "PLAN.md").read_text()
    print(len(paths), "stills", len(SERIES), "runs", b - a + 1, "moving frames at", FPS, "fps")


if __name__ == "__main__":
    verify()
    if "--look3" in sys.argv:
        check_looks()
    if "--review" in sys.argv:
        check_delivery()
