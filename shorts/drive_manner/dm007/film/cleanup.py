"""Only remove the intermediate files produced by this film."""

import sys
from pathlib import Path

mode = sys.argv[1]
assert mode in {"preview", "proof", "final", "art"}
directory = Path(".work") / mode
if mode == "art":
    patterns = ["*.png"]
else:
    patterns = ["[0-9][0-9][0-9][0-9].jpg" + ext for ext in ("", ".part", ".json")]
    patterns += ["dm007_preview.mp4", "dm007_draft1.mp4", "mux.mp4", "key"]
for pattern in patterns:
    for item in directory.glob(pattern):
        item.unlink()
if mode == "preview":
    for item in Path(".work").glob("preview_contact*.jpg"):
        item.unlink()
