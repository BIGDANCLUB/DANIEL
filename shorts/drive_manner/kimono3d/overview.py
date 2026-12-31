"""Render the existing stage and the DM-024 props with Three.js."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json
import os
import subprocess

os.chdir(Path(__file__).resolve().parent)
labels = {
    0: "神社の左手　交換した竹垣　3.2 m",
    1: "折れた横木と散らばった竹",
    2: "駐車枠から竹垣へ　衝突後",
    3: "前バンパーのへこみと外れかけの板",
    12: "竹垣の外から　車の前の白い湯気",
    8: "右足　白足袋と厚底の草履",
    5: "足もと　左がブレーキ、右がアクセル",
    6: "右のペダルに足をのせたところ",
    7: "アクセルを踏み込んだところ",
    9: "門松　松と南天、斜めに切った竹",
    10: "しめ飾り　だいだいと紙垂",
    11: "住宅街　西側の歩道と塀",
}
w, h, g = 688, 430, 20
font = lambda n: ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", n)
canvas = Image.new("RGB", (w * 3 + g * 4, 90 + (h + 66) * 4), "#172430")
d = ImageDraw.Draw(canvas)
d.text((g, 41), "DM-024", font=font(32), fill="#ffcd75", anchor="lm")
d.text((191, 41), "着物で 無理に運転する女　／　初詣の小物と配置", font=font(29), fill="white", anchor="lm")
d.text(
    (canvas.width - g, 41), "神社の駐車場　・　運転席　・　住宅街", font=font(22), fill="#b6c7cb", anchor="rm"
)
files = [Path(f".tmp/view{i}.jpg") for i in labels]
try:
    subprocess.run(["node", "probe.cjs", json.dumps(dict(ids=list(labels), w=w))], check=True)
    for j, (path, title) in enumerate(zip(files, labels.values())):
        x, y = g + (w + g) * (j % 3), 90 + (h + 66) * (j // 3)
        with Image.open(path) as frame:
            assert frame.size == (w, h)
            canvas.paste(frame, (x, y))
        d.text((x, y + h + 25), f"{j + 1:02}", font=font(22), fill="#ffcd75", anchor="lm")
        d.text((x + 45, y + h + 25), title, font=font(22), fill="#faf9f1", anchor="lm")
    canvas.save("out/overview.jpg", quality=94, subsampling=0)
finally:
    for f in files:
        f.unlink(missing_ok=True)
    if not any(Path(".tmp").iterdir()):
        Path(".tmp").rmdir()
