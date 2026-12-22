"""Render inspection output. No calls to the narration code."""

from reel import W, SHOTS, indices
from olive import read_mask, measure, reference
from encode import encode, graded, read
from overlay import font
from PIL import Image, ImageDraw
import cv2, json, sys
import numpy as np

SHIRT = "inside hero fasten stat brace release low handle support aid verge call porch catch hug".split()
CHANGED = [n for n in SHOTS if n in SHIRT + ["roll", "wreck", "engine"]]
DIR = W / "review5"


def still(n):
    return W / f"look5_{n}.jpg"


def data(rgb, n, k):
    values = measure(rgb, read_mask(DIR / n, k))
    if n in SHIRT and values is None:
        raise ValueError(f"No illuminated shirt area in {n} {k}")
    if values:
        _, L, a, b, h, c = values
        for angle in (0, 180):
            ref = reference(angle)
            if abs(h - ref[3]) > 12 or c > 1.3 * ref[4]:
                raise ValueError((n, k, values))
    return values


def grain(rgb):
    # The upper 10% stays clear of hair throughout both shots. High frequencies
    # here are an upper bound on background grain, including real detail.
    y = cv2.cvtColor(rgb[:192], cv2.COLOR_RGB2GRAY).astype("f")
    return float(np.abs(y - cv2.GaussianBlur(y, (0, 0), 1.6)).mean())


def write(n, clip):
    folder = DIR / n
    first, mid, last = indices(n)[0]
    stats = {}

    def save(k, rgb):
        if mid != k:
            return
        Image.fromarray(rgb).save(still(n), quality=97, subsampling=0)
        pic = cv2.imread(str(still(n)))[:, :, ::-1]
        stats["jpeg"] = data(pic, n, k)
        if n in ("catch", "hug"):
            stats["old_bg"] = grain(cv2.imread(str(W / f"look3_{n}_02.jpg"))[:, :, ::-1])
            stats["new_bg"] = grain(pic)
        print(n, mid, stats["jpeg"], flush=True)

    if clip:
        prev = None

        def inspect(k, rgb):
            nonlocal prev
            stats.setdefault("frames", {})[k] = data(rgb, n, k)
            stats.setdefault("background", []).append(grain(rgb))
            tile = cv2.resize(rgb, (180, 320), interpolation=cv2.INTER_AREA)
            if prev is not None:
                delta = float(cv2.absdiff(tile, prev).mean())
                assert delta > 0
                stats.setdefault("changes", []).append(delta)
            prev = tile

        encode(n, range(first, last + 1), folder, W / f"{n}5.mp4", False, save, inspect)
    else:
        save(mid, graded(n, mid, read(folder, mid), folder))
    (DIR / f"{n}.json").write_text(json.dumps(stats, indent=1))


def sheet():
    w, h = 344, 620
    page = Image.new("RGB", (w * 6 + 20, 3 * h + 112), "#0b111a")
    d = ImageDraw.Draw(page)
    d.text((23, 18), "BUS  /  001       LIGHT & COLOUR     05", font=font(36), fill="#f3e3c5")
    d.text(
        (page.width - 26, 26),
        "24 FPS     /     CLEAN FRAMES",
        anchor="ra",
        font=font(24),
        fill="#9ab2ca",
    )
    out = ["cut\tframe\tpixels\tL*\ta*\tb*\th(deg)\tC*"]
    for angle in (0, 180):
        out.append(
            f"reference_{angle:03d}\t-\t-\t" + "\t".join(f"{v:.3f}" for v in reference(angle))
        )
    for name in SHOTS:
        if name not in CHANGED:
            out.append(f"{name}\t-\tno Mike")
    for i, n in enumerate(CHANGED):
        x, y = 20 + (i % 6) * w, 90 + (i // 6) * h
        _, mid, _ = indices(n)[0]
        with Image.open(still(n)) as pic:
            assert pic.size == (1080, 1920)
            page.paste(pic.resize((324, 576), Image.Resampling.LANCZOS), (x, y))
        d.text((x, y + 582), n.upper(), font=font(23), fill="#fff0ca")
        v = json.loads((DIR / f"{n}.json").read_text())["jpeg"]
        if v:
            label = f"h {v[4]:.1f}°   C {v[5]:.1f}"
            out.append(f"{n}\t{mid}\t{v[0]}\t" + "\t".join(f"{val:.3f}" for val in v[1:]))
        else:
            label = f"F {mid:04d}"
            out.append(f"{n}\t{mid}\tno cloth")
        d.text((x + 324, y + 585), label, font=font(19), anchor="ra", fill="#acc7d7")
    page.save(W / "contact5.jpg", quality=95, subsampling=0)
    (W / "olive5.tsv").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    for cmd in sys.argv[1:]:
        if cmd == "sheet":
            sheet()
        elif cmd == "stills":
            for n in CHANGED:
                if n not in ("hug", "catch"):
                    write(n, False)
        else:
            write(cmd, cmd in ("hug", "catch"))
