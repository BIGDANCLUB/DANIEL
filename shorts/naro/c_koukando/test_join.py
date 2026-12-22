"""各章の代わりに短い完成動画を使い、音と絵の境界を検査する。"""

import json
import subprocess
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

import numpy as np

import compose
from parts import FPS
from timeline import ROOT


class JoinTest(unittest.TestCase):
    def test_join(self):
        sr = compose.SR
        with (
            tempfile.TemporaryDirectory(dir=ROOT) as tmp,
            patch.object(compose, "OUT", Path(tmp)),
        ):
            folder = Path(tmp)
            frames = [30, 32, 38, 42, 46, 36, 34, 44]
            starts = np.cumsum([0, *frames]) * (sr // FPS)
            for i, count in enumerate(frames):
                stem = "open" if i == 0 else f"p{i + 1:02}"
                path = folder / (stem + ".wav")
                # Incoming voice at 0.468, outgoing cue immediately before the cut.
                a = np.zeros(count * sr // FPS + sr)
                for pos in (round(0.468 * sr), count * sr // FPS - 4800):
                    a[pos : pos + 2400] = 0.48 * np.sin(np.arange(2400) * np.pi / 24)
                a[-sr:] = 0.12 * np.sin(np.arange(sr) * np.pi / 60)
                with wave.open(str(path), "wb") as f:
                    f.setparams((2, 2, sr, 0, "NONE", ""))
                    f.writeframes(np.repeat(a * 32767, 2).astype("<i2").tobytes())
                # Only the standalone MP4 is available at some boundaries.
                subprocess.run(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-f",
                        "lavfi",
                        "-i",
                        "color=c=blue:s=64x36:r=24",
                        "-i",
                        path,
                        "-t",
                        str(count / FPS),
                        "-c:v",
                        "libx264",
                        "-c:a",
                        "aac",
                        path.with_suffix(".mp4"),
                    ],
                    check=True,
                )
                if i in (2, 3):
                    path.unlink()
            compose.join()
            movie = folder / "full.mp4"
            v, a = json.loads(
                subprocess.check_output(
                    ["ffprobe", "-v", "error", "-show_streams", "-of", "json", movie]
                )
            )["streams"]
            self.assertEqual(int(v["nb_frames"]), sum(frames))
            for stream in (v, a):
                self.assertAlmostEqual(
                    float(stream["duration"]), sum(frames) / FPS, delta=0.002
                )
            data = np.frombuffer(
                subprocess.check_output(
                    ["ffmpeg", "-v", "error", "-i", movie, "-f", "f32le", "-"]
                ),
                "<f4",
            )[::2]
            for i, start in enumerate(starts[:-1]):
                for pos in (start + round(0.468 * sr), starts[i + 1] - 4800):
                    self.assertGreater(np.std(data[pos + 240 : pos + 2160]), 0.29)
                end = starts[i + 1]
                if i not in (2, 3, 7):
                    self.assertGreater(np.std(data[end + 240 : end + 2400]), 0.05)
                if i < 7:
                    self.assertLess(np.std(data[end + 19600 : end + 21200]), 0.003)
