import json, sys
from PIL import Image, ImageDraw
from pathlib import Path

cuts = json.load(open("shots.json"))
mode = sys.argv[1] if len(sys.argv) > 1 else "proof"
fps = 30 if mode == "final" else 15
w = 243
h = w * 16 // 9
for k in range(0, len(cuts), 15):
    sheet = Image.new("RGB", (w * 5, (h + 24) * 3), "#24374b")
    d = ImageDraw.Draw(sheet)
    for j, shot in enumerate(cuts[k : k + 15]):
        n = int((shot["start"] + 0.53 * (shot["end"] - shot["start"])) * fps)
        p = Path(f".work/{mode}/{n:04}.jpg")
        x, y = j % 5 * w, j // 5 * (h + 24)
        d.text((x + 4, y + 3), str(n) + "  " + shot["name"], fill="white")
        if p.exists():
            sheet.paste(Image.open(p).resize((w, h)), (x, y + 24))
    sheet.save(f".work/p{k//15}.jpg", quality=92)
