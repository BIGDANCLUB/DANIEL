"""Verify the actual delivered streams, word order and review sheet count."""

from timeline import *
import subprocess, re, difflib
from math import ceil
from collections import Counter


def check():
    out = OUT / "HM-002_animatic.mp4"
    probe = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_format",
                "-of",
                "json",
                str(out),
            ]
        )
    )
    (WORK / "probe.json").write_text(json.dumps(probe, indent=2))
    v, a = probe["streams"]
    assert (v["width"], v["height"], v["r_frame_rate"], v["pix_fmt"]) == (
        540,
        960,
        "15/1",
        "yuv420p",
    )
    assert (a["codec_name"], a["channels"], a["sample_rate"]) == ("aac", 2, "48000")
    assert (
        abs(float(v["duration"]) - D) < 0.001 and abs(float(a["duration"]) - D) < 0.002
    )
    stamp_list = (
        subprocess.check_output(
            [
                "ffprobe",
                "-loglevel",
                "error",
                "-select_streams",
                "v",
                "-show_entries",
                "frame=pts_time",
                "-of",
                "csv=p=0",
                str(out),
            ]
        )
        .decode()
        .splitlines()
    )
    timestamps = np.array([float(x.split(",")[0]) for x in stamp_list if x.strip()])
    assert len(timestamps) == round(D * 15)
    assert abs(timestamps - np.arange(len(timestamps)) / 15).max() < 1e-5
    stats = (
        subprocess.run(
            [
                "ffmpeg",
                "-hide_banner",
                "-i",
                str(out),
                "-vn",
                "-af",
                "ebur128=peak=true",
                "-f",
                "null",
                "-",
            ],
            stderr=subprocess.PIPE,
            check=True,
        )
        .stderr.decode()
        .split("Summary:")[-1]
    )
    (WORK / "levels.txt").write_text(stats)
    print(D, len(timestamps), probe["format"]["size"], stats)
    transcript = (
        (WORK / "voice/master_asr.txt")
        .read_text()
        .lower()
        .replace("play time", "playtime")
    )
    all_words = book.words(" ".join(l["text"] for l in book.LINES))
    assert all_words == book.words(transcript) == [w["word"] for w in compose.WORDS]
    sheets = sorted(OUT.glob("hm_animatic_sheet_*.jpg"))
    assert len(sheets) == ceil(D / 40)
    text = json.loads((WORK / "text.json").read_text())
    print("words", len(all_words), "risks", len(text["risks"]))
    assert not text["risks"]
    assert text["frames"] == len(timestamps)
    checks = json.loads((WORK / "contacts1.json").read_text())
    assert len(checks) == len(timestamps)
    rows = {}
    for item in ("floor", "bars", "tread", "rung", "house"):
        tested = [r[item] for _, _, r in checks if item in r]
        rows[item] = [len(tested), min(tested)]
    print("samples and min gap", rows)
    assert all(x[1] >= -0.0002 for x in rows.values())
    print("checks passed")


if __name__ == "__main__":
    check()
