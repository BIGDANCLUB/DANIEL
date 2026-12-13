"""Create a small, self-contained Colab bundle. No working directories or secrets."""

import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def pack():
    names = [
        "scenes/scene_01.blend",
        "audio/mix.wav",
        "audio/timing.json",
        "audio/TIMING.md",
        "colab/render_frames.py",
        "colab/run_colab.py",
        "colab/finish.py",
        "overlays/title.png",
        "overlays/score0.png",
        "overlays/score1.png",
    ]
    names += [f"overlays/talk{i:02d}.png" for i in range(19)]
    target = ROOT / "colab/draft1_colab.zip"
    manifest = {}
    with zipfile.ZipFile(
        target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=4
    ) as z:
        for name in names:
            data = (ROOT / name).read_bytes()
            manifest[name] = hashlib.sha256(data).hexdigest()
            z.writestr("draft1/" + name, data)
        z.writestr("draft1/manifest.json", json.dumps(manifest, indent=2))
    with zipfile.ZipFile(target) as z:
        assert not z.testzip()
        assert len(z.namelist()) == len(names) + 1
    print(target, round(target.stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__":
    pack()
