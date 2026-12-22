"""Place the two Cycles portraits against the porch and typeset the banner."""

from pathlib import Path
import sys, os

sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops
import cv2
import numpy as np
from atmosphere import sat, smooth, rgb, grid, blur, smoke_trail

OUT = Path(__file__).resolve().parent
WORK = OUT.parents[2] / "_work/mike/channel"
sys.path.insert(0, str(OUT.parent / "bus"))
from overlay import font, Y, K

SAFE = (663, 551, 1898, 889)
DESKTOP = (0, 509, 2560, 932)
MOBILE = (507, 509, 2053, 932)
RESAMPLE = Image.Resampling.LANCZOS
TITLE = "MIKE ALWAYS COMES HOME"
TAGLINE = "Another day, another disaster."


def photo(a):
    return Image.fromarray((sat(a) * 255 + 0.5).astype("uint8"))


def bloom(a, power):
    bright = np.maximum(0, a - 0.67)
    return a + power * (1 - a) ** 0.75 * (
        blur(bright, 9) + 1.2 * blur(bright, 32) + 2.2 * blur(bright, 91)
    )


def line(s, w, h, small):
    # Typeset at high resolution and fit each outlined row to the available
    # space. Preserve the Figtree glyphs, weight and colours of the film.
    f = font(160 if small else 320)
    stroke = 15 if small else 30
    im = Image.new("RGBA", (round(f.getlength(s)) + 160, 512))
    d = ImageDraw.Draw(im)
    for y in (62, 50):
        d.text((74, y), s, font=f, fill=K, stroke_width=stroke, stroke_fill=K)
    if s.endswith("HOME"):
        d.text((74, 50), "COMES", font=f, fill="white")
        d.text((74 + f.getlength("COMES "), 50), "HOME", font=f, fill=Y)
    else:
        d.text((74, 50), s, font=f, fill="white")
    return im.crop(im.getbbox()).resize((w, h), RESAMPLE)


def title(im, alpha):
    labels = TITLE.split(" COMES ")
    rows = [labels[0], "COMES " + labels[1], TAGLINE]
    layer = Image.new("RGBA", im.size)
    for s, (y, w, h) in zip(rows, [(563, 666, 115), (684, 666, 115), (815, 609, 60)]):
        layer.alpha_composite(line(s, w, h, s == TAGLINE), (1011 - w // 2, y))
    a = layer.getchannel("A")
    l, t, r, b = a.getbbox()
    assert l >= SAFE[0] and t >= SAFE[1] and r <= SAFE[2] and b <= SAFE[3]
    print("Title bounds", a.getbbox())
    # Verify a margin around the actual lettering, including the outline.
    padded = Image.fromarray(cv2.dilate(np.asarray(a), np.ones((21, 21), "uint8")))
    assert ImageChops.multiply(padded, alpha).getextrema()[1] < 16, "Type too close to the couple"
    im.paste(
        (3, 5, 12),
        (0, 0, *im.size),
        a.filter(ImageFilter.GaussianBlur(8)).point(lambda v: v * 0.63),
    )
    im.paste(layer, mask=a)


def compose(full):
    def load(name, w, h):
        with Image.open(WORK / (("art_" if full else "test_") + name + ".png")) as im:
            return im.resize((w, h), RESAMPLE)

    porch = np.asarray(load("porch", 2560, 1440), dtype="f") / 255

    def portrait(name, w, h):
        frame = load(name, w, h)
        body = ImageEnhance.Color(frame.convert("RGB")).enhance(1.06)
        body = ImageEnhance.Contrast(body).enhance(1.065)
        if full:
            body = body.filter(ImageFilter.UnsharpMask(1.5, 36, 3))
        return body, frame.getchannel("A")

    # The defocused window is brighter behind dark hair, the warm wall
    # darker behind the blonde hair. Leave light above both silhouettes.
    x, y = grid(800, 800)
    light = blur(porch[335:1135, 1500:2300], 29)
    glow = np.exp(-((x - 0.19) ** 2 * 4.7 + (y - 0.17) ** 2 * 4.6))
    bg = (
        rgb(0.29, 0.115, 0.075)
        + light * rgb(0.41, 0.294, 0.23)
        + glow[..., None] * rgb(0.58, 0.47, 0.25)
    )
    icon = photo(bg)
    face, mask = portrait("icon", 800, 800)
    icon.paste(face, mask=mask)
    x, y = grid(2560, 1440)
    edge = 1 - 0.45 * ((x - 0.5) ** 2 + (y - 0.51) ** 2) - 0.33 * smooth(0.78, 1.03, y)
    bg = smoke_trail(porch)
    bg = bloom(bg, 0.89) * rgb(0.98, 0.88, 0.91)
    bg += rgb(0.105, 0.04, 0.006) * np.exp(-10 * (x - 0.79) ** 2 - 11 * (y - 0.54) ** 2)[..., None]
    bg = blur(bg, 6.1)
    shade = 1 - 0.57 * np.exp(-14 * (x - 0.37) ** 2 - 16 * (y - 0.51) ** 2)
    banner = photo(bg * (edge * shade)[..., None])
    body, mask = portrait("hug", 1312, 1440)
    alpha = Image.new("L", banner.size)
    x0 = 1680 - body.width // 2
    banner.paste(body, (x0, 0), mask)
    alpha.paste(mask, (x0, 0))
    print("Highest strand", alpha.getbbox()[1])
    assert alpha.getbbox()[1] >= SAFE[1]
    title(banner, alpha)
    return icon, banner
