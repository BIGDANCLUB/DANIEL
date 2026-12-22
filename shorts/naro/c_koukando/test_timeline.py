"""WAV と台本の回帰テスト。Blender やネットワークは不要。"""

import io
import json
import re
import tempfile
import unittest
import wave
from contextlib import redirect_stderr
from itertools import groupby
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
        for part in ("p02", "p03", "p04", "p05", "p06", "p07", "p08"):
            (self.root / f"parts/{part}.py").touch()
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

    def test_chapter_three(self):
        timeline.voice_json("p03")
        data = json.loads((self.root / "voice_lines_p03.json").read_text())
        previous = json.loads((self.source / "voice_lines_p02.json").read_text())
        for name, voice in previous["voices"].items():
            self.assertEqual(data["voices"][name], voice)
        lines = data["lines"]
        for who, voice in [("女子A", "Aoede"), ("女子B", "Zephyr"), ("男子A", "Puck")]:
            self.assertEqual(data["voices"][who]["gemini"], voice)
            self.assertEqual(sum(line["who"] == who for line in lines), 1)

        # A long monologue may be split over cuts. Compare uninterrupted speech.
        def group_speech(rows):
            return [
                (who, "".join(row[1] for row in block))
                for who, block in groupby(rows, lambda row: row[0])
            ]

        source = (self.source / "SCRIPT_p03.md").read_text().splitlines()
        expected = group_speech(
            line.split("：", 1)
            for line in source
            if line.partition("：")[0] in data["voices"]
        )
        self.assertEqual(
            expected, group_speech((line["who"], line["text"]) for line in lines)
        )
        say = "".join(line["say"] for line in lines)
        self.assertNotRegex(say, r"\d")
        for kana in ("ひゃく", "ろくじゅうに", "ごじゅうはち"):
            self.assertIn(kana, say)
        shots = timeline.load_shots("p03", fit=True)
        self.assertEqual(shots, timeline.load_shots("p03"))
        self.assertTrue(215 <= sum(s.seconds for s in shots) <= 240)
        self.assertEqual(
            [line["id"] for line in lines], [c[0] for s in shots for c in s.lines()]
        )
        for s in shots:
            self.assertTrue(2 <= s.seconds <= 6 and s.frames % 2 == 0, s.name)
            self.assertTrue(all(0 <= start < s.seconds for start, _ in s.sounds))
            if s.fx in ("fixed", "steady"):
                self.assertFalse(s.sounds)
                self.assertGreater(s.seconds - s.captions[0][1], 1)
        with wave.open(str(self.root / lines[3]["out"]), "wb") as wav:
            wav.setparams((1, 2, 24000, 0, "NONE", ""))
            wav.writeframes(bytes(24000 * 2))
        fitted = timeline.load_shots("p03", fit=True)
        self.assertNotEqual(shots[3].timing, fitted[3].timing)
        self.assertEqual(shots[:3] + shots[4:], fitted[:3] + fitted[4:])

    def test_chapter_four(self):
        timeline.voice_json("p04")
        data = json.loads((self.root / "voice_lines_p04.json").read_text())
        previous = json.loads((self.source / "voice_lines_p03.json").read_text())
        self.assertEqual(data["voices"], previous["voices"])
        self.assertEqual(data["model"], "gemini-3.1-flash-tts-preview")
        lines = data["lines"]
        self.assertEqual(
            {x["who"] for x in lines},
            {"N", "あなた", "先生", "まどか", "男子A", "大地"},
        )
        source = (self.source / "SCRIPT_p04.md").read_text().splitlines()
        original = [
            row.split("：", 1)
            for row in source
            if row.partition("：")[0] in data["voices"]
        ]

        def dialogue(rows):
            return [
                (key, "".join(text for _, text in group))
                for key, group in groupby(rows, lambda item: item[0])
            ]

        self.assertEqual(
            dialogue(original), dialogue((x["who"], x["text"]) for x in lines)
        )
        say = "".join(x["say"] for x in lines)
        self.assertNotRegex(say, r"\d")
        for word in ("ひゃく", "ひとり", "さんばい"):
            self.assertIn(word, say)
        shots = timeline.load_shots("p04", fit=True)
        self.assertEqual(shots, timeline.load_shots("p04"))
        self.assertEqual(
            [x["id"] for x in lines], [c[0] for s in shots for c in s.lines()]
        )
        self.assertTrue(300 <= sum(s.seconds for s in shots) <= 320)
        montage = {r[0] for _, group in timeline.script("p04").DAYS for r in group}
        for s in shots:
            self.assertTrue(2 <= s.seconds <= (3 if s.fx in montage else 6), s.name)
            self.assertTrue(s.frames % 2 == 0)
            self.assertTrue(all(0 <= at < s.seconds for at, _ in s.sounds))
            self.assertTrue(
                all(0 <= start < end <= s.seconds for start, end, *_ in s.captions)
            )
        with wave.open(str(self.root / lines[0]["out"]), "wb") as stream:
            stream.setparams((1, 2, 24000, 0, "NONE", ""))
            stream.writeframes(bytes(24000 * 2))
        fitted = timeline.load_shots("p04", fit=True)
        self.assertNotEqual(fitted[0].timing, shots[0].timing)
        self.assertEqual(fitted[1:], shots[1:])

    def test_chapter_five(self):
        timeline.voice_json("p05")
        cfg = json.loads((self.root / "voice_lines_p05.json").read_text())
        voices = cfg["voices"].copy()
        self.assertEqual(voices.pop("九条")["gemini"], "Algieba")
        old = json.loads((self.source / "voice_lines_p04.json").read_text())
        self.assertEqual(voices, old["voices"])
        self.assertEqual(cfg["model"], "gemini-3.1-flash-tts-preview")
        lines = cfg["lines"]

        def speech(rows):
            return [
                (who, "".join(row[1] for row in group))
                for who, group in groupby(rows, lambda row: row[0])
            ]

        source = (self.source / "SCRIPT_p05.md").read_text().splitlines()
        self.assertEqual(
            speech(
                row.split("：", 1)
                for row in source
                if row.partition("：")[0] in cfg["voices"]
            ),
            speech((line["who"], line["text"]) for line in lines),
        )
        self.assertEqual(
            [line["text"] for line in lines if line["tone"] == "小声で、冷たく"],
            ["きみの名前より、ぼくの名前のほうが、通りやすいんだ。", "分かるよね？"],
        )
        say = "".join(line["say"] for line in lines)
        self.assertNotRegex(say, r"\d")
        for word in (
            "まいなすごじゅう",
            "まいなすはちじゅう",
            "にじゅうまんえん",
            "にしゅうかん",
            "ひゃく",
        ):
            self.assertIn(word, say)
        shots = timeline.load_shots("p05", fit=True)
        self.assertEqual(shots, timeline.load_shots("p05"))
        self.assertTrue(300 <= sum(s.seconds for s in shots) <= 330)
        self.assertEqual(len({s.fx for s in shots}), len(shots))
        self.assertEqual(
            [line["id"] for line in lines], [cue[0] for s in shots for cue in s.lines()]
        )
        for s in shots:
            self.assertTrue(2 <= s.seconds <= 6 and s.frames % 2 == 0, s.name)
            self.assertTrue(all(0 <= a < b <= s.seconds for a, b, *_ in s.captions))
            self.assertTrue(all(0 <= a < s.seconds for a, _ in s.sounds))
        with wave.open(str(self.root / lines[0]["out"]), "wb") as stream:
            stream.setparams((1, 2, 24000, 0, "NONE", ""))
            stream.writeframes(bytes(24000 * 2))
        fitted = timeline.load_shots("p05", fit=True)
        self.assertNotEqual(shots[0].timing, fitted[0].timing)
        self.assertEqual(shots[1:], fitted[1:])

    def test_chapter_six(self):
        timeline.voice_json("p06")
        cfg = json.loads((self.root / "voice_lines_p06.json").read_text())
        voices = cfg["voices"].copy()
        self.assertEqual(voices.pop("小さいあなた")["gemini"], "Laomedeia")
        self.assertEqual(voices.pop("小さいまどか")["gemini"], "Leda")
        self.assertEqual(
            voices,
            json.loads((self.source / "voice_lines_p05.json").read_text())["voices"],
        )
        self.assertEqual(cfg["model"], "gemini-3.1-flash-tts-preview")
        lines = cfg["lines"]
        source = (self.source / "SCRIPT_p06.md").read_text().splitlines()

        # Long lines may span cuts. Preserve every character and speaker change.
        def speech(rows):
            return [(who, letter) for who, words in rows for letter in words]

        self.assertEqual(
            speech(
                row.split("：", 1)
                for row in source
                if row.partition("：")[0] in cfg["voices"]
            ),
            speech((line["who"], line["text"]) for line in lines),
        )
        say = "".join(line["say"] for line in lines)
        self.assertNotRegex(say, r"\d")
        for token in (
            "じゅうねんまえ",
            "ななさい",
            "ひゃく",
            "いちねん",
            "いちにち",
            "わすれて！",
        ):
            self.assertIn(token, say)
        self.assertTrue(
            all(line["say"] == "うん。" for line in lines if line["text"] == "……うん。")
        )
        shots = timeline.load_shots("p06", fit=True)
        self.assertEqual(shots, timeline.load_shots("p06"))
        self.assertEqual(
            [line["id"] for line in lines], [cue[0] for s in shots for cue in s.lines()]
        )
        self.assertTrue(290 <= sum(s.seconds for s in shots) <= 310)
        self.assertEqual(len(shots), len({s.fx for s in shots}))
        for s in shots:
            self.assertTrue(2 <= s.seconds <= 6 and s.frames % 2 == 0, s.name)
            self.assertTrue(
                all(0 <= start < end <= s.seconds for start, end, *_ in s.captions)
            )
            self.assertTrue(all(0 <= start < s.seconds for start, _ in s.sounds))
            if s.fx == "inaudible":
                self.assertFalse(s.captions)
                self.assertIn("boom", dict(s.sounds).values())
        with wave.open(str(self.root / lines[0]["out"]), "wb") as stream:
            stream.setparams((1, 2, 24000, 0, "NONE", ""))
            stream.writeframes(bytes(24000 * 2))
        fitted = timeline.load_shots("p06", fit=True)
        self.assertNotEqual(fitted[0].timing, shots[0].timing)
        self.assertEqual(fitted[1:], shots[1:])

    def test_chapter_seven(self):
        timeline.voice_json("p07")
        config = json.loads((self.root / "voice_lines_p07.json").read_text())
        lines = config["lines"]
        self.assertEqual(config["batch"], 12)
        self.assertEqual(config["model"], "gemini-3.1-flash-tts-preview")
        self.assertEqual(
            config["voices"],
            json.loads((self.source / "voice_lines_p06.json").read_text())["voices"],
        )
        text = (self.source / "SCRIPT_p07.md").read_text().replace("（メッセージ）", "")
        self.assertEqual(
            [
                row.split("：", 1)
                for row in text.splitlines()
                if row.partition("：")[0] in config["voices"]
            ],
            [[line["who"], line["text"]] for line in lines],
        )
        say = "".join(line["say"] for line in lines)
        self.assertNotRegex(say, r"\d")
        for token in ("じゅうねんまえ", "にじゅうさん", "ひゃく"):
            self.assertIn(token, say)
        self.assertTrue(all(len(line["tone"]) <= 10 for line in lines))
        self.assertTrue(all("p07_" in line["out"] for line in lines))
        for name, seconds in [("s04", 2.07), ("s06", 1.61), ("p07_s73", 3.52)]:
            with wave.open(str(self.root / f"out/voice/{name}_01.wav"), "wb") as wav:
                wav.setparams((1, 2, 24000, 0, "NONE", ""))
                wav.writeframes(bytes(2 * round(seconds * 24000)))
        paths = {fx: line["out"] for _, _, fx, line, *_ in timeline.cuts("p07")}
        self.assertEqual(paths["doubt"], "out/voice/s04_01.wav")
        self.assertEqual(paths["smile"], "out/voice/s06_01.wav")
        shots = timeline.load_shots("p07", fit=True)
        self.assertEqual(shots, timeline.load_shots("p07"))
        self.assertTrue(300 <= sum(s.seconds for s in shots) <= 320)
        self.assertEqual(len({s.fx for s in shots}), len(shots))
        table = {s.fx: s for s in shots}
        for s in shots:
            self.assertTrue(2 <= s.seconds <= 6 and s.frames % 2 == 0, s.name)
            self.assertTrue(all(0 <= a < b <= s.seconds for a, b, *_ in s.captions))
            self.assertTrue(all(0 <= a < s.seconds for a, _ in s.sounds))
        for fx in ("inverted", "pout", "forced", "treasure"):
            self.assertEqual(table[fx].seconds, 2)
        love = table["confess"]
        rest = (
            love.seconds
            - love.captions[0][1]
            + table["teardrop"].seconds
            + table["pico"].cue("ping")
        )
        self.assertTrue(2.5 <= rest <= 3)

    def test_epilogue(self):
        timeline.voice_json("p08")
        path = self.root / "voice_lines_p08.json"
        config = json.loads(path.read_text())
        self.assertEqual(config["model"], "gemini-3.1-flash-tts-preview")
        self.assertEqual(config["batch"], 12)
        script = (self.source / "SCRIPT_p08.md").read_text()
        lines = config["lines"]
        self.assertEqual(
            [(line["who"], line["text"]) for line in lines],
            re.findall(r"^([^〔#\n：]+)：(.+)$", script, re.MULTILINE),
        )
        old = json.loads((self.source / "voice_lines_p07.json").read_text())
        for line in lines:
            who = line["who"]
            self.assertEqual(config["voices"][who], old["voices"][who])
            self.assertEqual(line["out"], "out/voice/" + line["id"] + ".wav")
            self.assertTrue(line["say"] and len(line["tone"]) < 14)
        for stem in ("s08_01", "s11_01"):
            with wave.open(str(self.root / f"out/voice/{stem}.wav"), "wb") as wav:
                wav.setparams((1, 2, 24000, 0, "NONE", ""))
                wav.writeframes(bytes(96000))
        timeline.voice_json("p08")
        apps = [
            line
            for line in json.loads(path.read_text())["lines"]
            if line["who"] == "アプリ"
        ]
        self.assertEqual(
            [a["out"] for a in apps], ["out/voice/s08_01.wav", "out/voice/s11_01.wav"]
        )
        opening = json.loads((self.source / "voice_lines.json").read_text())
        for app in apps:
            source = next(
                line for line in opening["lines"] if line["out"] == app["out"]
            )
            self.assertEqual(app["say"], source["say"])
        shots = timeline.load_shots("p08", fit=True)
        self.assertTrue(190 <= sum(s.seconds for s in shots) <= 210)
        self.assertTrue(all(2 <= s.seconds <= 6 and s.frames % 2 == 0 for s in shots))
        table = {s.fx: s for s in shots}
        self.assertFalse(table["chime"].captions)
        self.assertEqual(table["chime"].cue("bell"), 0.32)
        self.assertGreater(table["wind"].seconds, 4)
        self.assertEqual(shots[-1].fx, "ring")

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
