"""字幕を、右のボタンに重ならない幅（safe.json の width）の1〜2行に分ける。2行の字の大きさはそろえる。"""
import json
from pathlib import Path
from PIL import ImageFont
SAFE = json.loads((Path(__file__).parent / "safe.json").read_text())
HAND = json.loads((Path(__file__).parent / "caplines.json").read_text())   # 切れ目を人が決めた字幕
def halves(cap, hot, face):
    font = ImageFont.truetype(face, 90); wide = lambda t: font.getlength(t); W = SAFE["width"]; cap = HAND.get(cap, cap)
    if "／" in cap and max(map(wide, cap.split("／"))) <= W * 1.03 or cap.replace("／", "") in {v.replace("／", "") for v in HAND.values()}: return cap.split("／")
    full = cap.replace("／", "")
    if wide(full) <= W * 1.03: return [full]
    cut = [i + 1 for i in range(1, len(full) - 2) if full[i] in "、。！？…〜" and full[i + 1] not in "、。！？…〜"]
    cut = [i for i in cut if not (hot and full.find(hot) < i < full.find(hot) + len(hot))]
    if not cut: return [full]
    i = min(cut, key=lambda i: max(wide(full[:i]), wide(full[i:])))
    return [full[:i], full[i:]]
def scale(parts, face): return min(1, SAFE["width"] / max(ImageFont.truetype(face, 90).getlength(t) for t in parts))
