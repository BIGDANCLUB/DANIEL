"""Build both films' short-lived audio cues and captions entirely under v6/face_a/.tmp."""
import os
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[3]
work = Path(__file__).resolve().parent / ".tmp"
for episode in ("dm003", "dm006"):
    original = root / episode
    local = work / episode
    render = local / "film"
    render.mkdir(parents=True, exist_ok=True)
    for resource in ("audio", "script_v2.md"):
        source = original / resource
        copy = local / resource
        if not copy.exists():
            copy.symlink_to(source, target_is_directory=source.is_dir())
        if not copy.samefile(source):
            raise RuntimeError(f"Unexpected local reference in {copy}")
    for script in ("edit.py", "art.py"):
        subprocess.run(
            [sys.executable, "-B", original / "film" / script],
            cwd=render,
            env=dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1"),
            check=True,
            stdout=subprocess.DEVNULL,
        )
    for name in ("shots.json", "captions.json"):
        if (render / name).read_bytes() != (original / "film" / name).read_bytes():
            raise RuntimeError(f"{episode} timing differs from {name}")
    print(episode, "staged, shot list and captions identical")
