"""Local tests. No network, TTS request, restore or mutation of input takes."""

from script import *
import tempfile, math


def verify():
    from overlay import CAPS
    import voice as v

    assert len(SHOTS) == 35 and len(ROWS) == 13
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

    movie = W / "animatic2.mp4"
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
    levels = json.loads((W / "audio2_measurement.json").read_text())
    assert abs(float(levels["input_i"]) + 14) <= 0.5 and float(levels["input_tp"]) <= -1
    paths = set(W.glob("look2_*.jpg"))
    assert paths == {W / f"look2_{n}.jpg" for n in SHOTS}
    for p in paths:
        image_check(p, (1080, 1920))
    image_check(W / "contact2.jpg", (1310, 3507))
    for i in range(math.ceil(END / 20)):
        image_check(W / f"animatic2_sheet_{i + 1:02}.jpg", (1170, 1768))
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
    assert len(hold) >= 12 and np.abs(np.stack(hold) - hold[-1]).mean() < 1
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


if __name__ == "__main__":
    verify()
    if "--review" in sys.argv:
        check_delivery()
