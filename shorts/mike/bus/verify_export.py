"""Isolated interruption and mux test on six frames. Does not modify the live queue."""

from production import Queue, TIMELINE, W, validate, digest, inputs
from tempfile import TemporaryDirectory
from pathlib import Path
import subprocess, json, wave
import numpy as np


class Interrupt(Queue):
    def frame(self, n, k, dt):
        super().frame(n, k, dt)
        if n == "section":
            raise InterruptedError("stop after one frame of the second shot")


def test():
    validate()
    assert inputs()
    with TemporaryDirectory(dir=W) as tmp:
        root = Path(tmp)
        order = ["turn", "section"]
        cuts = {n: TIMELINE[n][:3] for n in reversed(order)}
        progress = root / "progress.txt"
        args = (root, progress, cuts, order)
        try:
            Interrupt(*args).run()
        except InterruptedError:
            pass
        else:
            raise AssertionError("failed to simulate interruption")
        first = root / "turn.mp4"
        mtime = first.stat().st_mtime_ns
        assert "中断" in progress.read_text()
        assert len(list(root.rglob("*.png"))) == 1
        q = Queue(*args)
        q.run()
        assert q.frames == 6 and q.done == order
        assert first.stat().st_mtime_ns == mtime and not list(root.rglob("*.png"))
        rows = (root / "cost.tsv").read_text().splitlines()
        assert [(n, int(k)) for n, k, *_ in map(str.split, rows)] == [
            (n, k) for n in order for k in cuts[n]
        ]
        # Constant tone instead of any call to speech, music or network services.
        with wave.open(str(root / "tone.wav"), "wb") as f:
            f.setparams((2, 2, 48000, 0, "NONE", ""))
            tone = 2800 * np.sin(np.arange(12000) * 440 * 2 * np.pi / 48000)
            f.writeframes(np.repeat(tone.astype("<i2"), 2).tobytes())
        q.assemble(root / "tone.wav", root / "test.mp4")

        def frame_hashes(path):
            out = subprocess.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-threads",
                    "1",
                    "-i",
                    str(path),
                    "-an",
                    "-f",
                    "framemd5",
                    "-",
                ]
            ).decode()
            return [line.split(",")[-1] for line in out.splitlines() if not line.startswith("#")]

        hashes = frame_hashes(root / "test.mp4")
        assert hashes == sum((frame_hashes(root / f"{n}.mp4") for n in cuts), [])
        info = json.loads(
            subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(root / "test.mp4")]
            )
        )
        video, audio = info["streams"]
        assert video["r_frame_rate"] == "24/1" and int(video["nb_frames"]) == 6
        assert audio["codec_name"] == "aac" and abs(float(audio["duration"]) - 0.25) < 0.01
        assert all(abs(float(s["duration"]) - 0.25) < 0.01 for s in (video, audio))
        print(progress.read_text(), flush=True)
        print("OK: 6 render calls, 1 interruption, verified hashes in playback order, AAC in sync.")


if __name__ == "__main__":
    test()
