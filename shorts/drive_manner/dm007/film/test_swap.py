"""Exercise #21 with two scratch WAV lengths without touching audio/."""

import itertools
import json
import subprocess
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
source = here.parent / "audio"
(here / ".work").mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(dir=here / ".work") as folder:
    root = Path(folder)
    scratch = root / "film"
    scratch.mkdir()
    audio = root / "audio"
    (audio / "lines").mkdir(parents=True)
    for path in [
        here.parent / "script_v2.md",
        source / "lines.json",
        *source.glob("lines/*.wav"),
    ]:
        if not path.name.startswith("21_"):
            (root / path.relative_to(here.parent)).symlink_to(path)
    for length in (1.3, 1.8):
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                f"sine=frequency=416:duration={length}",
                "-ar",
                "48000",
                "-y",
                audio / "lines/21_kanamori.wav",
            ],
            check=True,
        )
        subprocess.run(["python3", here / "edit.py"], cwd=scratch, check=True)
        subprocess.run(["python3", here / "mix.py"], cwd=scratch, check=True)
        length_wav = float(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "stream=duration",
                    "-of",
                    "csv=p=0",
                    scratch / ".work/mix.wav",
                ]
            )
        )
        shots = json.loads((scratch / "shots.json").read_text())
        lines = json.loads((scratch / "timing.json").read_text())
        cards = json.loads((scratch / "captions.json").read_text())
        t = next(x for x in lines if x["n"] == "21")
        assert round(t["end"] - t["start"], 3) == length
        assert (
            abs(next(x["start"] for x in lines if x["n"] == "22") - t["end"] - 0.14)
            < 0.001
        )
        for fps in (15, 30):
            frames = round(shots[-1]["end"] * fps)
            assert abs(frames / fps - shots[-1]["end"]) < 1e-9
            assert abs(length_wav - frames / fps) < 0.002
            visible = [
                any(c["start"] <= i / fps < c["end"] for c in cards)
                for i in range(frames)
            ]
            assert (visible.index(True) + visible[::-1].index(True)) / fps <= 1.2
            assert all(
                len(list(g)) / fps <= 1.2
                for k, g in itertools.groupby(visible)
                if not k
            )
            assert (
                max(
                    sum(c["start"] <= i / fps < c["end"] for i in range(frames)) / fps
                    for c in cards
                )
                <= 2.5
            )
