"""Render the sound cues at preview speed and check the finished AVC and AAC streams."""

import json
import subprocess
import wave
from pathlib import Path

import numpy as np

out = Path("out")
tmp = Path(".tmp")
timing = json.loads((out / "edit.json").read_text())
cues = json.loads((out / "cues.json").read_text())["cues"]
fps, frames = timing["fps"], timing["count"]
duration = frames / fps
rate = 48000


def on_cut(cut_name, source):
    cut = next(c for c in timing["edit"] if c["name"] == cut_name)
    f = (source - cut["inTime"]) / (cut["outTime"] - cut["inTime"])
    return (cut["frame"] + cut["frames"] * f) / fps


def synth(n, kind):
    x = np.arange(n) / rate

    def tone(f):
        return np.sin((2 * np.pi * f) * x)

    if kind == "horn":
        a = sum(tone(k * v) / (k**1.47) for v in [409, 508] for k in range(1, 8)) * 0.154
        envelope = np.minimum(x / 0.007, 1) * np.minimum((n / rate - x) / 0.043, 1)
    else:
        a = (tone(982) + tone(1964) * 0.099) * 0.117
        envelope = np.minimum(x / 0.012, 1) * np.minimum((n / rate - x) / 0.029, 1)
    return a * envelope


def write_wav(path, a):
    with wave.open(str(path), "wb") as file:
        file.setparams((1, 2, rate, 0, "NONE", "NONE"))
        file.writeframes((a * 32767).astype("<i2").tobytes())


def sound():
    audio = np.zeros(round(rate * duration))
    horn = on_cut("noses", cues["horn"])
    gear = on_cut("glance", cues["gearR"])
    drive = next(c["frame"] for c in timing["edit"] if c["name"] == "depart") / fps
    # The review has time compression within cuts. Preserve the warning cadence
    # by retriggering in the edit clock while the selector remains in R.
    events = []

    def place(t, name, d):
        start = round(rate * t)
        part = synth(round(rate * d), name)
        audio[start : start + len(part)] += part
        events.append({"id": name, "start": round(t, 6), "duration": d})

    place(horn, "horn", 0.146)
    for start in np.arange(gear, drive - 0.18, 0.89):
        place(start, "reverse", 0.18)
    assert all(0 <= e["start"] and e["start"] + e["duration"] <= drive for e in events)
    write_wav(tmp / "audio.wav", audio)
    write_wav(out / "reverse.wav", synth(round(rate * 0.18), "reverse"))
    write_wav(out / "horn.wav", synth(round(rate * 0.146), "horn"))
    return events


def check(events):
    movie = out / "motion.mp4"
    info = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=codec_name,width,height,nb_frames,avg_frame_rate,duration,sample_rate",
                "-of",
                "json",
                movie,
            ]
        )
    )
    stream, audio = info["streams"]
    assert (stream["width"], stream["height"]) == (1280, 720)
    assert stream["codec_name"] == "h264" and stream["avg_frame_rate"] == f"{fps}/1"
    assert audio["codec_name"] == "aac" and int(audio["sample_rate"]) == rate
    cmd = ["ffmpeg", "-v", "error", "-xerror", "-threads", "2", "-i", movie]
    raw = subprocess.check_output(
        [*cmd, "-an", "-vf", "scale=256:144", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    )
    image = np.frombuffer(raw, np.uint8).reshape(-1, 144, 256, 3)
    assert len(image) == frames == int(stream["nb_frames"])
    gray = image.mean(3, dtype=np.float32)
    step = np.abs(np.diff(gray, axis=0)).mean((1, 2))
    starts = [x["frame"] for x in timing["edit"][1:]]
    assert np.min(gray.std((1, 2))) > 10
    assert all(step[j - 1] > 9 for j in starts)
    within = np.delete(step, np.array(starts) - 1)
    # A delivery truck used to pass through the last camera. Catch such jumps.
    assert within.max() < 36, "Check for a blocked camera or an unintended cut"
    wav = np.frombuffer(
        subprocess.check_output([*cmd, "-vn", "-ac", "1", "-ar", str(rate), "-f", "f32le", "-"]), "<f4"
    )
    heard = [
        float(np.max(abs(wav[round(e["start"] * rate) : round((e["start"] + 0.1) * rate)]))) for e in events
    ]
    assert min(heard) > 0.05 and max(heard) < 0.99
    report = {
        "streams": info["streams"],
        "decoded": len(image),
        "cuts": starts,
        "minContrast": round(float(gray.std((1, 2)).min()), 2),
        "minCutDifference": round(float(min(step[j - 1] for j in starts)), 2),
        "maxWithinShotDifference": round(float(within.max()), 2),
        "previewEvents": events,
        "checkedPeaks": [round(a, 3) for a in heard],
    }
    (out / "movie.json").write_text(json.dumps(report, indent=2) + "\n")
    print(frames, "frames,", duration, "s,", len(events), "sound events")


if __name__ == "__main__":
    events = sound()
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-framerate",
            str(fps),
            "-i",
            tmp / "frames/%04d.jpg",
            "-i",
            tmp / "audio.wav",
            "-t",
            str(duration),
            "-c:v",
            "libx264",
            "-threads",
            "4",
            "-crf",
            "15",
            "-pix_fmt",
            "yuv420p",
            "-vf",
            "scale=out_color_matrix=bt709",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-movflags",
            "+faststart",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            out / "motion.mp4",
        ],
        check=True,
    )
    check(events)
