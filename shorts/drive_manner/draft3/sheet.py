import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

mode = sys.argv[1]
base = Path(".work") / mode
idx = [int(i) for i in sys.argv[2:]] or sorted(int(p.stem) for p in base.glob("*.jpg"))
cols = min(6, len(idx))
w, h = 220, 392
out = Image.new("RGB", (w * cols, (h + 19) * math.ceil(len(idx) / cols)))
d = ImageDraw.Draw(out)
shots = json.loads(
    Path("shots_b.json" if mode.endswith("_b") else "shots.json").read_text()
)
for i, k in enumerate(idx):
    a = Image.open(base / f"{k:04}.jpg")
    x, y = (i % cols) * w, (i // cols) * (h + 19)
    out.paste(a.resize((w, h), Image.Resampling.LANCZOS), (x, y + 19))
    name = (
        "boarding"
        if k >= 900 and not mode.startswith("final")
        else [
            n
            for n, t in shots.items()
            if t <= k / (30 if mode.startswith("final") else 15)
        ][-1]
    )
    d.text(
        (x + 4, y),
        f"{k:04}  {name}",
        font=ImageFont.truetype("DejaVuSans.ttf", 15),
        fill="#77e1e1",
    )
out.save(".work/sheet.jpg", quality=94)
