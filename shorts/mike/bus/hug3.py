"""Real-time 24fps review of the full close-up with no duplicated end frame."""

from finish3 import *
from stability import stream
import cv2
import subprocess


def encode():
    a, _, z = indices("hug")[0]
    assert all(source("hug", k).exists() for k in range(a, z + 1))
    path = W / "hug3.mp4"
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-filter_threads",
        "1",
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgb24",
        "-s",
        "1080x1920",
        "-framerate",
        "24",
        "-i",
        "-",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-threads",
        "2",
        "-crf",
        "14",
        "-preset",
        "fast",
        "-movflags",
        "+faststart",
        str(path),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
        for k, pic in enumerate(stream(read("hug", j) for j in range(a, z + 1)), a):
            image = process(pic, k / FPS, False, False)
            pipe.stdin.write(image.tobytes())
            if k in indices("hug")[0]:
                Image.fromarray(image).save(
                    still("hug", indices("hug")[0].index(k)), quality=96, subsampling=0
                )
        pipe.stdin.close()
        assert pipe.wait() == 0
    v = cv2.VideoCapture(str(path), cv2.CAP_FFMPEG, [cv2.CAP_PROP_N_THREADS, 1])
    assert v.get(cv2.CAP_PROP_FPS) == 24
    dims = (144, 256)
    seq = []
    for k in range(a, z + 1):
        ok, frame = v.read()
        assert ok and frame.shape == (1920, 1080, 3)
        seq.append(cv2.resize(frame, dims, interpolation=cv2.INTER_AREA).astype("f"))
    assert not v.read()[0]
    v.release()
    changes = np.abs(np.diff(seq, axis=0)).mean((1, 2, 3))
    assert changes.min() > 0
    print("hug", len(seq), float(changes.min()), float(changes.max()), flush=True)
    (DIR / "hug3.json").write_text(json.dumps(changes.tolist()))
    sheet()


if __name__ == "__main__":
    encode()
