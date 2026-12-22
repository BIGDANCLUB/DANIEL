"""パート別の読み台本と、WAV に同期したカット表を作る。"""

import argparse
import json
import re
import sys
import wave
from importlib import import_module
from math import ceil
from pathlib import Path

from parts import FPS, Shot
from parts.p01 import SHOTS

BY_NAME = {s.name: s for s in SHOTS}
ROOT = Path(__file__).resolve().parent


def script(part):
    if not re.fullmatch(r"p\d{2,}", part) or not (ROOT / "parts" / f"{part}.py").is_file():
        raise SystemExit(f"unknown part: {part}")
    return import_module(f"parts.{part}")


def cuts(part):
    book = script(part)
    index = 0
    for place, group in book.SCENES:
        for fx, who, words, tone, before, after in group:
            index += 1
            name = f"{part}_s{index:02}"
            say = book.reading(words)
            line = {
                "id": name + "_01",
                "who": who,
                "say": say,
                "text": words,
                "tone": tone,
                "out": f"out/voice/{name}_01.wav",
                "slot": round(len(say) / 5.5, 3),
            }
            source = getattr(book, "REUSE", {}).get(fx)
            if source and (ROOT / "out/voice" / f"{source}.wav").is_file():
                line["out"] = f"out/voice/{source}.wav"
                line["slot"] = duration(ROOT / line["out"])
            yield name, place, fx, line, before, after


def voice_json(part):
    config = json.loads((ROOT / "voice_lines.json").read_text())
    if part != "p01":
        for who, (voice, style) in script(part).VOICES.items():
            config["voices"][who] = {
                "gemini": voice,
                "style": "# AUDIO PROFILE\n" + style,
            }
        config["lines"] = [line for _, _, _, line, _, _ in cuts(part) if line["who"]]
    dest = ROOT / f"voice_lines_{part}.json"
    dest.write_text(json.dumps(config, ensure_ascii=False, indent=1) + "\n")
    print(dest, len(config["lines"]))


def duration(path):
    with wave.open(str(path), "rb") as f:
        return f.getnframes() / f.getframerate()


def load_shots(part, fit=False):
    if part == "p01":
        if fit:
            raise SystemExit("p01 は既存の60秒固定タイムラインです")
        return SHOTS
    book = script(part)
    dest = ROOT / "parts" / f"{part}_timing.json"
    saved = {} if fit or not dest.exists() else json.loads(dest.read_text())
    timing = {}
    shots = []
    missing = 0
    for name, place, fx, line, start, pause in cuts(part):
        who = line["who"]
        path = ROOT / line["out"]
        actual = duration(path) if who and path.exists() else None
        missing += int(bool(who) and actual is None)
        length = actual if actual is not None else line["slot"]
        estimate = start + line["slot"] + pause
        if actual is not None and start + actual > estimate:
            print(
                f"警告 {name} 見積もり {estimate:.2f}s を音声が超過、延長します",
                file=sys.stderr,
            )
        end = start + length
        frames = max(48, 2 * ceil((end + pause) * FPS / 2))
        old = saved.get(name)
        if old and old["wav_seconds"] == actual and old["say"] == line["say"]:
            start, end, frames = old["start"], old["end"], old["frames"]
        elif old:
            print(
                f"警告 {name} 音声または読みが変わりました。再計算します。--fit {part} 推奨",
                file=sys.stderr,
            )
        if actual is not None:
            end = start + actual
        if end > frames / FPS:
            print(f"警告 {name} 字幕がカットを超過、延長します", file=sys.stderr)
            frames = 2 * ceil((end + pause) * FPS / 2)
        if frames > 6 * FPS:
            print(f"警告 {name} {frames / FPS:.2f}s（6秒超）", file=sys.stderr)
        timing[name] = {
            "frames": frames,
            "seconds": frames / FPS,
            "start": start,
            "end": end,
            "wav_seconds": actual,
            "say": line["say"],
        }
        captions = ((start, end, who, line["text"]),) if who else ()
        actor = book.lead(fx, who)
        shots.append(
            Shot(
                name,
                frames,
                place,
                actor,
                fx,
                captions,
                book.SOUNDS.get(fx, ()),
                (0.74, 3.15),
            )
        )
    if fit:
        dest.write_text(json.dumps(timing, ensure_ascii=False, indent=2) + "\n")
        print(
            dest,
            len(shots),
            "cuts",
            sum(s.frames for s in shots) / FPS,
            "sec",
            missing,
            "estimated",
        )
    return shots


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    option = ap.add_mutually_exclusive_group(required=True)
    option.add_argument("--voice-json", metavar="PART")
    option.add_argument("--fit", metavar="PART")
    args = ap.parse_args()
    if args.voice_json:
        voice_json(args.voice_json)
    else:
        load_shots(args.fit, fit=True)
