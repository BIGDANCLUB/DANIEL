"""GRADE=paper python3 -B compose.py ../../../_work/frames ../../../_work/out/main.mp4"""
from functools import lru_cache
import os
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps
from sound import HERE, SCENES, FPS, PAUSE, mix
from script import REWIND_Q

sys.path.insert(0, str(HERE.parent/"drive"))
import title

W, H = 1080, 1920
CAP_SIZE = 100
FONT = HERE.parents[1]/"fonts/MPLUSRounded1c-ExtraBold.ttf"
TOP_A = ("～もしも", "別班に尾行されたら～")
TOP_B = ("～どうすれば", "達人から逃げ切れる？～")
INK = (16, 16, 22)
WHITE = (255, 255, 255)
YELLOW = (255, 226, 91)
RED = (242, 55, 48)
CLOSE = {"relief", "home", "point", "call", "safe", "advice"}
IMPORTANT = {"かなりの達人だ", "交代してた", "家がバレる！", "すぐ110番", "一人で出ない"}
CLUES = {"黄色いバッグ？", "同じ人だ", "助けてください」", "逃げ切れた", "黄色いバッグ", "助けを呼んでね"}
LUT = [min(255, round(255*gain*(v/255)**.91)) for gain in (.98, 1., 1.04) for v in range(256)]


@lru_cache(None)
def font(size):
    return ImageFont.truetype(str(FONT), size)


@lru_cache(None)
def bar(lines):
    # 3・4話と同じ、2行の帯と上下の金線。
    layer = Image.new("RGBA", (W, 192), (16, 16, 20, 155))
    d = ImageDraw.Draw(layer)
    for y in [0, 186]:
        d.rectangle((0, y, W, y+5), fill=(242, 196, 48, 225))
    for i, text in enumerate(lines):
        d.text((540, 54+i*84), text, anchor="mm", font=font(72), fill=WHITE,
               stroke_width=5, stroke_fill=INK)
    return layer


@lru_cache(None)
def caption(s):
    # 全行とも100pxを維持。危険を伝える赤には明るい細縁を加える。
    layer = Image.new("RGBA", (W, 152))
    d = ImageDraw.Draw(layer)
    f = font(CAP_SIZE)
    assert f.getlength(s) <= W-80, s
    d.text((543, 82), s, anchor="mm", font=f, fill=INK, stroke_width=10, stroke_fill=(0,0,0,155))
    d.text((540, 76), s, anchor="mm", font=f, fill=YELLOW if s in CLUES else WHITE,
           stroke_width=8, stroke_fill=INK)
    if s in IMPORTANT:
        d.text((540, 76), s, anchor="mm", font=f, fill=RED, stroke_width=2, stroke_fill=(255,239,207))
    return layer


@lru_cache(None)
def note(s):
    f = font(52)
    w = round(f.getlength(s))+106
    g = Image.new("RGBA", (w, 94))
    d = ImageDraw.Draw(g)
    d.rounded_rectangle((5, 6, w-1, 92), 13, fill=(18,12,28,130))
    d.rounded_rectangle((0, 0, w-6, 85), 13, fill=(255,246,221), outline=INK, width=4)
    d.ellipse((23,30,49,56), fill=(198,45,38))
    d.text((w//2+13, 41), s, font=f, fill=INK, anchor="mm")
    return g


def add_words(im, scene, i):
    tm = SCENES[scene]
    if tm["frame"] < SCENES["safe"]["frame"]:
        b = bar(TOP_A if tm["frame"] < SCENES["rewind"]["frame"] else TOP_B)
        im.paste(b, (0, 200), b)
    t = i/FPS
    # 場面が替わると直前の字幕も終わる。次の音の約1コマ前に切り替え。
    words = [s for start,s in tm["caps"] if t+.03 >= start]
    if words:
        sub = caption(words[-1])
        y = 1410 if scene in CLOSE or scene == "detail" and len(words)<3 else 1500
        im.paste(sub, (0, y-76), sub)
    memo = None
    if scene == "station" and t < tm["caps"][2][0]:
        memo = "東京・駅前の商店街"
    if scene == "shelter" and t < tm["caps"][3][0]:
        memo = "店員さんのそばへ"
    if scene == "call":
        memo = "何があったか・今いる場所"
    if memo:
        strip = note(memo)
        im.paste(strip, ((W-strip.width)//2, 1610), strip)
    return im


def frame(root, name, i):
    path = root/name/f"f_{i+1:04d}.png"
    with Image.open(path) as src:
        im = src.convert("RGB")
    if os.environ.get("GRADE") == "paper":
        return im.point(LUT)
    return im


@lru_cache(None)
def question(i, backwards):
    layer = Image.new("RGBA", (W, 555))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((484, 79, 596, 154), 18, fill=INK, outline=WHITE, width=3)
    for x in (515, 541):
        if backwards:
            d.polygon([(x,117),(x+24,99),(x+24,135)],fill=WHITE)
        else:
            d.rectangle((x+7,98,x+17,136),fill=WHITE)
    for k, (s, y, color) in enumerate([(REWIND_Q[:5], 277, (239,221,83)),
                                       (REWIND_Q[5:], 443, (220,58,48))]):
        u = min(1, (i-k*3+1)/5)
        if u<=0:
            continue
        size = 148
        while title.head_width(s, size)>898:
            size -= 4
        title.heavy(layer, 540, y, s, round(size*(1.10-.10*u)), color, seed=k+5)
    return layer


def rewind(root, i):
    before = SCENES["rewind"]["frame"]
    run = (i-round(PAUSE*FPS))/(SCENES["rewind"]["nf"]-1-round(PAUSE*FPS))
    index = round((before-1)*(1-max(0, run)))
    scene = next(s for s in reversed(SCENES) if SCENES[s]["frame"] <= index)
    image = frame(root, scene, index-SCENES[scene]["frame"])
    # 問いの下に画面を収める。巻き戻し中も顔と文字を重ねない。
    im = image.resize((729,1296), Image.Resampling.LANCZOS)
    grey = ImageOps.colorize(ImageOps.grayscale(im), "#394358", "#f1f7ff")
    im = Image.blend(im, grey, .79)
    out = Image.new("RGB", (W,H), "#323945")
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((164,545,916,1864), 24, fill=WHITE)
    out.paste(im, (176,557))
    for y in range(558+i%6,1850,6):
        ImageDraw.Draw(out,"RGBA").line((176,y,904,y), fill=(25,36,50,25))
    q = question(min(i,9), run>0)
    out.paste(q,(0,0),q)
    return out


def video(root):
    for sc, tm in SCENES.items():
        if sc == "hook":
            continue
        for i in range(tm["nf"]):
            if sc == "rewind":
                yield rewind(root, i)
            else:
                yield add_words(frame(root, sc, i), sc, i)
        print("done", sc, flush=True)


def main(root, path):
    audio = path.with_suffix(".wav")
    mix(audio)
    # 追加の連番画像を作らず、直接エンコーダーに渡す。
    cmd = ["ffmpeg","-y","-v","error","-f","rawvideo","-pixel_format","rgb24",
           "-video_size","1080x1920","-framerate","30","-i","-","-i",audio,
           "-c:v","libx264","-crf","16","-preset","veryfast","-pix_fmt","yuv420p",
           "-c:a","aac","-b:a","192k",path]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for im in video(root):
            proc.stdin.write(im.tobytes())
    if proc.returncode:
        raise subprocess.CalledProcessError(proc.returncode, cmd)


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
