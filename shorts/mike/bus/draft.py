"""Offline rebuild. Use after changing the reading or replacing one of the casts."""

from script import *
import os, subprocess, fcntl


def command(*args):
    subprocess.run([sys.executable, "-B", *args], cwd=HERE, check=True)


def rebuild():
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="2")
    lock = (W / "draft.lock").open("a")
    fcntl.flock(lock, fcntl.LOCK_EX)
    stamp = W / "draft2-inputs"
    inputs = [
        *HERE.glob("*.py"),
        TIMING,
        HERE / "transcript.txt",
        *sorted((W.parent / "models").glob("*.blend")),
        HERE.parent / "models/pose.py",
    ]
    state = "\n".join(f"{p.name} {p.stat().st_size} {p.stat().st_mtime_ns}" for p in sorted(inputs))
    can_resume = stamp.exists() and stamp.read_text() == state and "--resume" in sys.argv
    if (W / "animatic2.flag").exists():
        (W / "animatic2.flag").rename(W / "previous.flag")
    if not can_resume:
        directory = W / "raw2"
        if directory.exists():
            directory.rename(W / f"raw2-{directory.stat().st_mtime_ns}")
        stamp.write_text(state)
    command("verify.py")
    command("sound.py")
    for n in SHOTS:
        command("film.py", "draft", "--resume", n)
    command("edit.py", "assemble", "sheets")
    print("Review animatic2_sheet_*.jpg before marking this draft ready.")


if __name__ == "__main__":
    rebuild()
