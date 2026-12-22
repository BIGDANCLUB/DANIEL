"""Rebuild the two stills of the embrace and their crop previews."""

import os
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
os.environ.update(PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="2")


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("rough", "final", "compose", "sheet"):
        raise SystemExit("Usage: make.py rough|final|compose|sheet")
    mode = sys.argv[1]
    if mode in ("rough", "final"):
        for name in ("icon", "hug", "porch"):
            subprocess.run(
                [
                    "nice",
                    "-n",
                    "15",
                    sys.executable,
                    "-B",
                    Path(__file__).with_name("render.py"),
                    mode,
                    name,
                ],
                check=True,
            )
    from finish import compose, WORK, OUT
    from preview import publish

    full = mode in ("final", "compose")
    icon, banner = compose(full)
    publish(icon, banner, OUT if full else WORK)


if __name__ == "__main__":
    main()
