"""Edit the timing proof directly from the Three.js renders and timer PNGs."""

from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from zipfile import ZipFile


def proof():
    work = Path(".tmp/motion")
    with TemporaryDirectory(dir=work) as scratch:
        d = Path(scratch)
        # Hold the scripted 3:58, 4:40 and 5:00 long enough to read.
        seconds = [238] * 10 + list(range(238, 281)) + [280] * 7 + list(range(281, 301)) + [300] * 16
        with ZipFile("out/parking/timer.zip") as z:
            for j, t in enumerate(seconds):
                (d / f"time{j}.png").write_bytes(z.read(f"timer_{t:03}.png"))

        # The three cameras use the same timeline. Frame 0 = start of #16.
        frames = [0] * 7 + list(range(28)) + [27] * 15
        for j, f in enumerate(frames):
            for angle, step in [("pair", f), ("left", min(f, 12)), ("right", max(14, f))]:
                (d / f"{angle}{j}.png").hardlink_to(work / f"{angle}{step}.png")

        args = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-filter_complex_threads", "2"]

        def hold(file, n):
            args.extend(["-framerate", "25", "-loop", "1", "-t", str(n / 25), "-i", str(file)])

        hold("out/lot_sign.jpg", 32)
        hold("out/lot_overhead.jpg", 27)
        hold("out/lot_turn.jpg", len(seconds))
        for key in ("time", "pair", "left", "right"):
            args.extend(["-framerate", "25", "-i", str(d / (key + "%d.png"))])
        hold("out/lot_keypad.jpg", 17)
        for key, t in [("3", 24), ("4", 24), ("thanks", 26)]:
            hold(work / f"pay{key}.png", t)
        filters = [
            "[3:v]scale=366:-1:flags=lanczos[hud]",
            "[2:v][hud]overlay=54:94:shortest=1[wait]",
            "[4:v][5:v][6:v]vstack=inputs=3[strip]",
        ]
        take = ["0:v", "1:v", "wait", "strip", "7:v", "8:v", "9:v", "10:v"]
        for i, key in enumerate(take):
            filters.append(f"[{key}]setsar=1,format=yuv420p,setpts=PTS-STARTPTS[c{i}]")
        filters.append("".join(f"[c{i}]" for i in range(len(take))) + f"concat=n={len(take)}:v=1:a=0[out]")
        run(
            args
            + [
                "-filter_complex",
                ";".join(filters),
                "-map",
                "[out]",
                "-an",
                "-c:v",
                "libx264",
                "-threads",
                "3",
                "-preset",
                "medium",
                "-crf",
                "15",
                "-movflags",
                "+faststart",
                "out/lot_motion.mp4",
            ],
            check=True,
        )


if __name__ == "__main__":
    proof()
