"""Render and inspect the two final shots only, with the current word timings."""

from reel import W, SHOTS, indices
from pathlib import Path
import math, sys, json
import cv2
from PIL import Image, ImageDraw
from encode import encode, check
from overlay import captions, font

D = W / "review6" / "forward"
CUTS = ("catch", "hug")
cols = [
    "shot",
    "frame",
    "time_s",
    "left_knee_deg",
    "right_knee_deg",
    "pelvis_m",
    "spine_from_vertical_deg",
    "forward_lean_deg",
    "emily_back_deg",
    "left_ankle_x_m",
    "left_ankle_y_m",
    "left_ankle_z_m",
    "right_ankle_x_m",
    "right_ankle_y_m",
    "right_ankle_z_m",
    "emily_left_toe_m",
    "emily_right_toe_m",
]


def keys(n):
    a, _, b = indices(n)[0]
    return range(a, b + 1)


def measure(n, k, dt):
    from stage import bpy, V
    from acting import update, part

    update()
    s = bpy.context.scene
    m, e = [next(r for r in s.objects if r.get("actor") == name) for name in ("mike", "emily")]

    def pos(b, r=m):
        return r.matrix_world @ r.pose.bones[b].head

    def knee(side):
        p = pos(side + "Leg")
        hip = pos(side + "UpLeg") - p
        foot = pos(side + "Foot") - p
        assert hip.cross(foot).y < 0
        return math.degrees(hip.angle(foot))

    def toe(name):
        o = part(e, name).evaluated_get(bpy.context.evaluated_depsgraph_get())
        return min((o.matrix_world @ v.co).z for v in o.data.vertices)

    v = pos("Neck") - pos("Hips")
    back = pos("Neck", e) - pos("Hips", e)
    row = [
        n,
        k,
        k / 24,
        knee("Left"),
        knee("Right"),
        pos("Hips").z,
        math.degrees(v.angle(V((0, 0, 1)))),
        math.degrees(math.atan2(v.x, v.z)),
        math.degrees(math.atan2(back.x, back.z)),
        *pos("LeftFoot"),
        *pos("RightFoot"),
        toe("Fore sole.001"),
        toe("Fore sole"),
    ]
    assert min(row[3:5]) >= 172 and row[8] <= 15, row
    (D / f"{k}.json").write_text(json.dumps(row))


def posture():
    rows = [json.loads((D / f"{k}.json").read_text()) for n in CUTS for k in keys(n)]
    for i in (3, 4, 5, 6, 7, 8, 14, 15, 16):
        a = [r[i] for r in rows]
        print(cols[i], min(a), max(a), max(a) - min(a))
        if i == 5:
            assert max(a) - min(a) <= 0.015
    for i in range(9, 15):
        assert max(r[i] for r in rows) - min(r[i] for r in rows) < 0.0001
    (W / "posture6.tsv").write_text(
        "\t".join(cols)
        + "\n"
        + "".join("\t".join([r[0], str(r[1]), *(f"{v:.6f}" for v in r[2:])]) + "\n" for r in rows)
    )


def inspect():
    sheet = Image.new("RGB", (1670, 4 * 526 + 100), "#101721")
    d = ImageDraw.Draw(sheet)
    for j, n in enumerate(CUTS):
        frames = keys(n)
        samples = [frames[round(x * (len(frames) - 1) / 9)] for x in range(10)]
        d.text((16, j * 1100 + 8), n.upper() + "    /    24 FPS", font=font(26), fill="#ffe6ae")

        def sample(k, img):
            if k not in samples:
                return
            index = samples.index(k)
            x = 16 + (index % 5) * 331
            y = j * 1100 + 46 + (index // 5) * 525
            im = Image.fromarray(img)
            im = im.resize((279, 496), Image.Resampling.LANCZOS)
            sheet.paste(im, (x + 17, y))
            d.text((x + 17, y + 497), f"{n}   {k}", font=font(18), fill="#d2e2f1")

        check(W / f"{n}6.mp4", frames, sample)
    sheet.save(W / "contact6.jpg", quality=96, subsampling=0)


if __name__ == "__main__":
    D.mkdir(exist_ok=True, parents=True)
    for arg in sys.argv[1:]:
        if arg == "check":
            posture()
            inspect()
        elif arg.startswith("encode-"):
            n = arg[7:]
            assert n in CUTS
            encode(n, keys(n), D / n, W / f"{n}6.mp4", labels=False)
        else:
            from plates import draw

            n, *only = arg.split(",")
            assert n in CUTS
            draw(n, list(map(int, only)) if only else list(keys(n)), D / n, measure)
