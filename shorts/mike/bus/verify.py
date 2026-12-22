"""Local tests. No network, TTS request, restore or mutation of input takes."""

from script import *
import tempfile, math


def verify():
    from overlay import CAPS
    import voice as v

    assert len(SHOTS) == 36 and len(ROWS) == 13
    assert all(a <= b for a, b in zip([s for s, _, _, _ in CAPS], [e for _, e, _, _ in CAPS]))
    assert len(words(" ".join(LINES))) == sum(map(len, ROWS))
    for source in ["shots.py", "sound.py", "overlay.py"]:
        for match in re.finditer(r"""when\((\d+),\s*["']([^"']+)["']\)""", (HERE / source).read_text()):
            when(int(match[1]), match[2])
    # Check that the cut boundaries and peaks follow the current reading.
    assert 6 <= END - SHOTS["porch"][0] <= 8
    assert SHOTS["escape"][0] < when(10, "push") < SHOTS["escape"][1]
    assert 0 <= SHOTS["escape"][1] - ROWS[9][-1][2] < 1 / 8
    assert SHOTS["escape"][1] == when(11, "if")
    assert abs(SHOTS["react"][1] - SHOTS["react"][0] - 1.5) < 1e-6
    assert SHOTS["wreck"][0] == when(4, "of the engine")
    assert SHOTS["roll"][0] < when(4, "slams") < SHOTS["roll"][1]
    assert SHOTS["engine"][0] < when(4, "flames") < SHOTS["engine"][1]
    assert min(b - a for a, b in SHOTS.values()) > 0.125
    assert all(shot(a) == name for name, (a, b) in SHOTS.items())
    assert SHOTS["chase"][0] < when(13, "another day") < SHOTS["catch"][0]
    original = v.read(v.D / "Charon.wav")
    assert len(v.align(v.samples(original), words(LINES[5]))) == 15
    with tempfile.TemporaryDirectory(dir=W) as d:
        p = Path(d) / "batch.wav"
        with wave.open(str(p), "wb") as f:
            f.setparams((1, 2, v.R, 0, "NONE", ""))
            f.writeframes((b"\x00" * 48000).join([original] * 13))
        parts = v.split(p, [LINES[5]] * 13)
        assert (
            len(parts) == 13
            and sum(map(len, parts)) == len(original) * 13 + 48000 * 12
            and min(map(len, parts)) >= len(original) - 1200
        )
    print(
        len(CAPS),
        "groups;",
        sum(map(len, ROWS)),
        "aligned words;",
        END,
        "seconds;",
        math.ceil(END * 8),
        "frames",
    )


def check_delivery():
    from PIL import Image
    import subprocess
    import numpy as np
    import cv2

    def image_check(path, size):
        with Image.open(path) as pic:
            assert pic.size == size and pic.format == "JPEG", path
            pic.verify()

    movie = W / "animatic3.mp4"
    details = json.loads(
        subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(movie)])
    )
    v, a = details["streams"]
    assert (v["codec_name"], v["width"], v["height"], v["avg_frame_rate"]) == ("h264", 360, 640, "8/1")
    frames = math.ceil(END * 8)
    assert int(v["nb_frames"]) == frames
    assert a["codec_name"] == "aac" and a["channels"] == 2 and int(a["sample_rate"]) == 48000
    assert (
        abs(float(a["duration"]) - frames / 8) < 0.004
        and abs(float(v["duration"]) - frames / 8) < 0.004
    )
    levels = json.loads((W / "audio3_measurement.json").read_text())
    assert abs(float(levels["input_i"]) + 14) <= 0.5 and float(levels["input_tp"]) <= -1
    for i in range(math.ceil(END / 20)):
        image_check(W / f"animatic3_sheet_{i + 1:02}.jpg", (1170, 1768))
    assert (W / "PLAN.md").exists()
    cv2.setNumThreads(1)
    video = cv2.VideoCapture(str(movie), cv2.CAP_FFMPEG, [cv2.CAP_PROP_N_THREADS, 1])
    seen = set()
    hold = []
    for k in range(frames):
        ok, im = video.read()
        assert ok
        n = shot(k / 8)
        seen.add(n)
        if n != "glasses":
            assert im.std() > 5, k
        if k / 8 >= END - 1.55:
            hold.append(cv2.resize(im, (90, 160)).astype("f"))
    assert seen == set(SHOTS)
    assert len(hold) >= 12 and np.abs(np.stack(hold) - hold[-1]).mean() > 1
    assert not video.read()[0]
    video.release()
    print(
        len(seen),
        "shots",
        frames,
        "frames",
        a["duration"],
        "seconds",
        levels["input_i"],
        "LUFS",
        levels["input_tp"],
        "dBTP",
    )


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
