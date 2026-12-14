"""Paired full-resolution crops from the two 1080p deliveries."""

import subprocess
from birds import OUT, Image, ImageDraw, title, CREAM, TEAL

# Frame numbers are zero-based. Both columns use identical crop windows.
DETAILS = [
    (2760, "HATCH", (229, 787, 851, 1123)),
    (3705, "SAFE", (229, 639, 851, 1112)),
    (390, "SHRINK", (283, 225, 1080, 615)),
    (610, "RAIN", (144, 427, 1080, 775)),
    (900, "EXTEND", (285, 373, 1013, 809)),
    (1062, "NEST", (37, 213, 1043, 1239)),
    (1290, "SUN", (0, 376, 664, 789)),
    (1410, "HOT", (0, 838, 681, 1233)),
    (1680, "VENTING", (93, 832, 853, 1510)),
]


def crops(name):
    ordered = sorted(DETAILS)
    filt = "select=" + "+".join(f"eq(n\\,{i})" for i, _, _ in ordered)
    command = [
        "ffmpeg",
        "-v",
        "error",
        "-threads",
        "2",
        "-i",
        str(OUT / name),
        "-an",
        "-vf",
        filt,
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ]
    frames = {}
    with subprocess.Popen(command, stdout=subprocess.PIPE) as proc:
        for i, _, box in ordered:
            raw = proc.stdout.read(1080 * 1920 * 3)
            frames[i] = Image.frombytes("RGB", (1080, 1920), raw).crop(box)
        assert not proc.stdout.read() and proc.wait() == 0
    return frames


def main():
    old, new = crops("BH-004_v1.mp4"), crops("BH-004.mp4")
    w = 912
    heights = [round(w * old[i].height / old[i].width) for i, _, _ in DETAILS]
    canvas = Image.new(
        "RGB", (2 * w + 96, sum(heights) + len(heights) * 84 + 155), CREAM
    )
    d = ImageDraw.Draw(canvas)
    title(d, 36, 61, 54, "BH-004    /    Picture revisions", TEAL, "lm")
    title(d, canvas.width - 36, 61, 29, "1080p    /    30 fps", TEAL, "rm")
    d.line((36, 112, canvas.width - 36, 112), fill=TEAL, width=3)
    y = 114
    for (i, label, _), h in zip(DETAILS, heights):
        title(d, 36, y + 44, 33, label, TEAL, "lm")
        title(d, 260, y + 44, 25, f"{i/30:.2f} s     /     frame {i}", TEAL, "lm", 700)
        for x, version, media in [(36, "BEFORE", old), (w + 60, "AFTER", new)]:
            title(
                d, x + w, y + 44, 28, version, "#624951" if media is old else TEAL, "rm"
            )
            canvas.paste(media[i].resize((w, h), Image.Resampling.LANCZOS), (x, y + 76))
        y += h + 84
    canvas.save(OUT / "bh_fix_sheet.jpg", quality=95, subsampling=0)


if __name__ == "__main__":
    main()
