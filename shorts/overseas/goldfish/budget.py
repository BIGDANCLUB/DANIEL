"""Bound the episode footprint, including its output and encoding cache."""

from studio import FRAMES, W, OUT, HERE
import shutil


def used():
    return sum(
        p.stat().st_blocks * 512
        for base in (FRAMES, W, HERE)
        for p in base.rglob("*")
        if p.is_file()
    ) + sum(
        p.stat().st_blocks * 512 for glob in ("GF-008*", "gf_*") for p in OUT.glob(glob)
    )


def guard(reserve):
    if (
        used() + reserve > 3_000_000_000
        or shutil.disk_usage(W).free < reserve + 300_000_000
    ):
        raise SystemExit("Insufficient space for remaining deliverables")


if __name__ == "__main__":
    print(used())
