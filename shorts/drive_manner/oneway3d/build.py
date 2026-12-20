"""DM-005. One continuous piece of street, separate switchable signal heads."""

import argparse
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
os.chdir(Path(__file__).resolve().parent)
from geometry import palette, photo, save_asset

# isort: split
from plants import branch_atlas
from roadbed import surfacing

from blocks import district
from pavement import layout, signs, streets


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--draft", action="store_true", help="Skip the ambient occlusion pass")
    args = parser.parse_args()
    palette()
    photo("Brick", "brick_wall_09", 2.77, "fff9ee", 0.48, 1024)
    surfacing()
    branch_atlas()
    streets()
    signs()
    district()
    save_asset("oneway", 0 if args.draft else 32, layout)


if __name__ == "__main__":
    main()
