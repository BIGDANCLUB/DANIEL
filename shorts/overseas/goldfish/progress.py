"""A read-only summary of the committed frames, safe during a render."""

from studio import V2 as W, FRAMES
import json
from collections import Counter
from budget import used

if __name__ == "__main__":
    from film import COUNT, SCENES, START

    frames = sorted(FRAMES.glob("[0-9]" * 6 + ".json"))
    issues = Counter()
    for path in frames:
        data = json.loads(path.read_text())
        if not path.with_suffix(".webp").is_file():
            continue
        n = data["scene"]
        if any(label["risks"] for label in data["labels"]):
            issues[n, "type"] += 1
        if data["audit"][2] or data["board"][2]:
            issues[n, "surface"] += 1
        for kind, measurements in data["checks"].items():
            if min(measurements) < 0:
                issues[n, kind] += 1
    print(
        "frames",
        len(frames),
        "/",
        COUNT,
        "encoded chunks",
        len(list((W / "delivery").glob("*_1080.mp4"))),
        "issues",
        issues,
        "total bytes",
        used(),
    )
