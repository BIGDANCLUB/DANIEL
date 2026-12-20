"""WAV と台本の回帰テスト。Blender やネットワークは不要。"""

import io
import json
import re
import tempfile
import unittest
import wave
from contextlib import redirect_stderr
from pathlib import Path
from unittest.mock import patch

import timeline


class TimelineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=timeline.ROOT)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "out/voice").mkdir(parents=True)
        (self.root / "parts").mkdir()
        (self.root / "parts/p02.py").touch()
        self.source = timeline.ROOT
        (self.root / "voice_lines.json").write_bytes(
            (self.source / "voice_lines.json").read_bytes()
        )
        context = patch.object(timeline, "ROOT", self.root)
        context.start()
        self.addCleanup(context.stop)

    def test_script(self):
        timeline.voice_json("p02")
        data = json.loads((self.root / "voice_lines_p02.json").read_text())
        shots = timeline.load_shots("p02")
        source = (self.source / "SCRIPT_p02.md").read_text().splitlines()
        expected = "".join(
            line.split("：", 1)[1]
            for line in source
            if re.match(r"^(N|あなた|大地|おばちゃん|アプリ|母|先生)：", line)
        )
        self.assertEqual("".join(line["text"] for line in data["lines"]), expected)
        self.assertEqual(
            [line["id"] for line in data["lines"]],
            [cue[0] for shot in shots for cue in shot.lines()],
        )
        for line in data["lines"]:
            self.assertNotRegex(line["say"], r"[0-9B]")
            self.assertIn(line["who"], data["voices"])
            self.assertEqual(line["out"], "out/voice/" + line["id"] + ".wav")
        self.assertTrue(all(2 <= s.seconds <= 6 and s.frames % 2 == 0 for s in shots))
        self.assertEqual(sum(s.frames for s in timeline.load_shots("p01")), 1440)

    def test_fit(self):
        before = timeline.load_shots("p02")
        for i, samples in [(1, 18317), (2, 154000)]:
            with wave.open(str(self.root / f"out/voice/p02_s{i:02}_01.wav"), "wb") as f:
                f.setparams((1, 2, 24000, 0, "NONE", ""))
                f.writeframes(bytes(2 * samples))
        log = io.StringIO()
        with redirect_stderr(log):
            shots = timeline.load_shots("p02", fit=True)
            self.assertEqual(shots, timeline.load_shots("p02"))
        self.assertIn("警告 p02_s02", log.getvalue())
        self.assertEqual(shots[2:], before[2:])
        for s, n in zip(shots, [18317, 154000], strict=False):
            start, end, *_ = s.captions[0]
            self.assertAlmostEqual(end - start, n / 24000)
            self.assertGreater(s.seconds, end)
            self.assertEqual(s.frames % 2, 0)
        self.assertNotEqual(shots[1].timing, before[1].timing)


if __name__ == "__main__":
    unittest.main()
