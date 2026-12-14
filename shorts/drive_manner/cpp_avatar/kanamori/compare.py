"""Mount the reference and the two GLB renders on identical scales. No retouching."""
from pathlib import Path
from functools import lru_cache
import sys
from PIL import Image, ImageDraw, ImageFont

OUT = Path("out/v2")
TMP = Path(".tmp/v2")
V1 = Path(".tmp/v1")
FONT = Path("/usr/share/fonts/opentype/noto")
NAVY = "#22283f"
RED = "#a52d40"
MUTED = "#59647d"
RULE = "#d9dce5"
PAPER = "#f2f3f7"
FILTER = Image.Resampling.LANCZOS

@lru_cache(None)
def font(px, weight="Medium", family="Sans"):
    return ImageFont.truetype(str(FONT / f"Noto{family}CJK-{weight}.ttc"), px, index=0)

def label(d, x, y, s, size, color=NAVY, weight="Medium", anchor="mm", family="Sans"):
    d.text((x, y), s, color, font(size, weight, family), anchor=anchor)

def title(page, caption, note):
    d = ImageDraw.Draw(page)
    d.rectangle((0,0,page.width,168), fill=NAVY)
    label(d, 66, 76, "水無瀬", 84, "white", "Bold", "lm", "Serif")
    d.rectangle((368,52,372,118), fill="#edbe77")
    label(d, 424, 80, caption, 58, "white", "Medium", "lm")
    label(d, page.width-66, 80, note, 44, "#e5e8f3", "Medium", "rm")
    return d

def read(file):
    return Image.open(file).convert("RGB")

def comparison():
    ref = read("ref_turnaround.webp")
    # Each strip covers exactly 180 x 200 or 376 x 1024 pixels on the drawing.
    # The 3-D renders have four extra drawing pixels of head/foot space.
    cw, fh, bh = 540, 600, 1471
    gap, margin = 36, 48
    top, mid = 368, 1000
    sheet = Image.new("RGB", (9*cw+2*gap+2*margin, mid+bh+56), PAPER)
    d = title(sheet, "原画と3Dモデルの比較", "上段　顔と髪　　　下段　全身")
    for group, (tag, name, cx) in enumerate([("front","正面",284),("side","側面",760),("back","背面",1253)]):
        left = margin + group*(cw*3+gap)
        xmid = left+cw*3//2
        d.rectangle((left,208,left+3*cw-1,mid+bh+12), fill="white")
        d.rectangle((left,208,left+3*cw-1,290), fill="#e1e5ee")
        label(d, xmid, 244, name, 52, NAVY, "Bold")
        for i, version in enumerate(("原画","v1","v2")):
            x = left+i*cw
            label(d, x+cw//2, 323, version, 46, (NAVY,MUTED,RED)[i], "Bold")
            if i == 0:
                face = ref.crop((cx-90,0,cx+90,200))
                full = ref.crop((cx-188,0,cx+188,1024))
            else:
                face = read((V1 if i == 1 else OUT) / f"face_{tag}.png")
                full = read((V1 / f"full_{tag}.png") if i == 1 else (OUT / f"{tag}.png"))
                s = full.height / 1032
                center = full.width/2
                full = full.resize((cw,bh), FILTER, (center-188*s,4*s,center+188*s,1028*s))
            sheet.paste(face.resize((cw,fh), FILTER), (x,top))
            sheet.paste(full.resize((cw,bh), FILTER), (x,mid))
            if i: d.line((x,308,x,mid+bh), fill=RULE, width=2)
        d.line((left,top+fh+7,left+cw*3-1,top+fh+7), fill=RULE, width=3)
    sheet.save("out/compare_v1_v2.jpg", quality=97, subsampling=0, optimize=True)
    # Make an embedded VRM thumbnail from the rendered model itself.
    portrait = read(OUT/"portrait.png")
    n = portrait.width
    portrait.crop((0,0,n,n)).resize((512,512), FILTER).save(TMP/"thumb.png")
    angle = Image.new("RGB",(2240,1516),PAPER)
    d = title(angle, "斜めから見た顔と髪", "同じ角度のGLB")
    for i, folder in enumerate((V1, OUT)):
        x = 28+1104*i
        label(d,x+540,223,('v1','v2')[i],56,(MUTED,RED)[i],"Bold")
        angle.paste(read(folder/"face_oblique.png"), (x,290))
    angle.save(OUT/"oblique_compare.jpg",quality=96,subsampling=0)

def expressions(mode):
    names = ["通常","まばたきの途中","まばたき","笑顔","怒り","悲しみ","驚き","リラックス",
             "あ","い","う","え","お","左を見る","下を見る","上を見る","ウインクと笑顔","右を見る ＋ あ"]
    # Indices match the values array in render.cjs.
    order = [0,1,2,3,4,5,6,7,16,13,14,15,8,9,10,11,12,17]
    page = Image.new("RGB",(3072,2070),PAPER)
    d = title(page, "表情と視線", "v2   /   "+mode.upper())
    for slot, index in enumerate(order):
        x,y = 36+504*(slot%6),210+620*(slot//6)
        page.paste(read(TMP / f"{mode}{index}.png"),(x,y))
        label(d,x+240,y+554,names[index],40)
    page.save(OUT/("expressions.jpg" if mode=="glb" else "vrm_expressions.jpg"), quality=96, subsampling=0)

if __name__ == "__main__":
    if sys.argv[1:] == ["vrm"]:
        expressions("vrm")
    else:
        comparison()
        expressions("glb")
