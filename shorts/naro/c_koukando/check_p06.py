"""第6章。合成前の顔、字幕入りの静止画と実際にエンコードした試写を比較する。"""

import argparse
import json
import subprocess

import numpy as np
from PIL import Image, ImageDraw

from check_p05 import check_stills
from compose import frame_path, label
from keepsake_fx import picture
from parts import BOY, FPS, GIRL, OUT
from parts.p06 import LAD, LASS
from timeline import load_shots

QA = OUT / "qa_p06"
FACES = [
    (GIRL, "cool", "てれ笑い", 0.76),
    (GIRL, "lonely", "さびしい笑顔", 0.76),
    (GIRL, "silent", "なつかしむ", 0.76),
    (GIRL, "clumsy", "目をそらす", 0.76),
    (GIRL, "dots6", "目が点", 0.22),
    (GIRL, "red", "ぼっと赤面", 0.76),
    (GIRL, "giggle", "笑いだす", 0.76),
    (GIRL, "treasure", "星を胸に", 0.76),
    (LASS, "crying", "おかあさん", 0.76),
    (LASS, "reflection", "ひとみの星", 0.22),
    (LASS, "firstsmile", "はじめての笑顔", 0.76),
    (LASS, "pretty6", "きれい", 0.22),
    (LAD, "crouch", "心配", 0.76),
    (LAD, "promise", "だいじょうぶ", 0.22),
    (LAD, "wonderboy", "花火", 0.76),
    (LAD, "inaudible", "聞こえない名前", 0.22),
    (BOY, "fluster", "照れる", 0.76),
    (BOY, "remember", "思い出す", 0.22),
    (BOY, "chuckle", "笑いだす", 0.76),
    (BOY, "neverlost", "迷わないように", 0.22),
]


def faces(shots):
    table = {s.fx: s for s in shots}
    sheet = Image.new("RGB", (2112, 2450), "#211f32")
    pen = ImageDraw.Draw(sheet)
    label(pen, 32, 52, "第6章　星のキーホルダー", 41, "#fff4d8", anchor="lm")
    label(
        pen, 2078, 52, "まどか　／　小さい二人　／　あなた", 30, "#ffdb94", anchor="rm"
    )
    for i, (who, fx, title, k) in enumerate(FACES):
        s = table[fx]
        n = round(s.frames * k)
        path = frame_path(s, n, False)
        track = json.loads(path.with_suffix(".json").read_text())
        with Image.open(path) as src:
            im = picture(
                src.copy(),
                s,
                (n - 1) / FPS,
                (n - 1) / (s.frames - 1),
                track,
                show_score=False,
            )
        mark = track["marks"][who]
        x = (mark["face"][0] + mark["top"][0]) / 2
        w = round((2.54 if fx == "treasure" else 2.18) * im.width / track["width"])
        w = min(w, int(im.height / 0.78))
        h = round(0.78 * w)
        left = max(0, min(im.width - w, round(x * im.width - 0.5 * w)))
        top = max(0, min(im.height - h, round(mark["top"][1] * im.height - 0.08 * h)))
        crop = im.crop((left, top, left + w, top + h))
        col, row = 24 + 520 * (i % 4), 102 + 466 * (i // 4)
        sheet.paste(crop.resize((504, 393), Image.Resampling.LANCZOS), (col, row))
        label(
            pen,
            col + 3,
            row + 424,
            title,
            28,
            "#ffdaea" if who in (GIRL, LASS) else "#bfe6ff",
            anchor="lm",
        )
        label(
            pen, col + 501, row + 424, s.name.split("_")[1], 22, "#b1aaca", anchor="rm"
        )
    sheet.save(OUT / "p06_face_check.png")


# 仮尺のフルHD用。カット、コマ、口の中心、前髪、画面右の袖を480×270座標で指定。
PAIRS = [
    (
        ("p04_s25", 15, (249, 182), (258, 84), (329, 240)),
        ("p06_s04", 21, (243, 189), (248, 93), (327, 247)),
    ),
    (
        ("p05_s11", 17, (245, 171), (254, 77), (314, 231)),
        ("p06_s02", 64, (271, 196), (277, 102), (337, 247)),
    ),
    (
        ("p04_s95", 18, (234, 181), (219, 82), (273, 242)),
        ("p06_s03", 11, (228, 189), (216, 90), (269, 248)),
    ),
    (
        ("p05_s03", 14, (241, 171), (223, 80), (279, 230)),
        ("p06_s06", 20, (228, 178), (215, 88), (262, 234)),
    ),
]


def colors(im, mouth, hair, sleeve):
    def sample(x, y, w, h):
        rect = (x - w, y - h, x + w, y + h)
        return np.asarray(im.crop(tuple(v * 4 for v in rect))).mean(axis=(0, 1))

    x, y = mouth
    skin = (sample(x - 18, y, 6, 5) + sample(x + 18, y, 6, 5)) / 2
    return np.array([skin, sample(*hair, 32, 23), sample(*sleeve, 7, 12)])


def compare():
    """字幕で袖が隠れないよう、光と数字を合成した直後に採色する。"""
    import committee_fx
    import festival_fx

    effects = {"p04": committee_fx.picture, "p05": festival_fx.picture, "p06": picture}
    shots = {s.name: s for part in effects for s in load_shots(part)}
    sheet = Image.new("RGB", (1632, 2790), "#1c1b2b")
    pen = ImageDraw.Draw(sheet)
    label(pen, 32, 50, "委員会室　人物の色と画角", 40, "#fff1d5", anchor="lm")
    label(
        pen,
        1600,
        52,
        "フルHDから同じ縮尺で切り出し　／　字幕なし　／　sRGB",
        23,
        "#c6c4dd",
        anchor="rm",
    )
    for j, title in enumerate(["第4章・第5章", "第6章　星のキーホルダー"]):
        label(pen, 32 + 800 * j, 116, title, 29, "#ffd591", anchor="lm")
    results = []
    for i, pair in enumerate(PAIRS):
        who = "まどか" if i < 2 else "主人公"
        for j, (name, n, mouth, hair, sleeve) in enumerate(pair):
            s = shots[name]
            path = frame_path(s, n, False)
            track = json.loads(path.with_suffix(".json").read_text())
            if track["timing"] != s.timing:
                raise ValueError(f"{name} の尺と比較位置を確認してください")
            with Image.open(path) as src:
                im = effects[s.part](
                    src.copy(), s, (n - 1) / FPS, (n - 1) / (s.frames - 1), track
                )
            rgb = colors(im, mouth, hair, sleeve)
            results.append(rgb)
            x, y = 32 + j * 800, 154 + i * 658
            mid = 4 * hair[0]
            crop = im.crop((mid - 768, 0, mid + 768, 1080))
            sheet.paste(crop.resize((768, 540), Image.Resampling.LANCZOS), (x, y))
            label(
                pen, x, y + 571, who, 26, "#ffd8db" if i < 2 else "#bcdcff", anchor="lm"
            )
            label(
                pen, x + 768, y + 571, f"{name}   #{n:04}", 22, "#c6c4dd", anchor="rm"
            )
            for k, (title, col) in enumerate(zip(("肌", "髪", "服"), rgb)):
                a = x + 261 * k
                color = tuple(map(round, col))
                pen.rounded_rectangle((a, y + 602, a + 30, y + 632), 5, color)
                label(
                    pen,
                    a + 42,
                    y + 617,
                    title + "  " + "  ".join(map(str, color)),
                    21,
                    "#f5f1eb",
                    anchor="lm",
                )
    sheet.save(OUT / "p06_look_compare.png")
    for who, group in zip(("まどか", "主人公"), np.split(np.array(results), 2)):
        left, right = group[::2], group[1::2]
        print(who, "肌・髪・服")
        print("p04/05", left.mean(axis=0).round(1))
        print("p06", right.mean(axis=0).round(1))
        print("平均絶対差", np.abs(right - left).mean(axis=(0, 2)).round(1))


def grid(samples, prefix, cols, rows):
    w, h = 320, 180
    for i, (text, im) in enumerate(samples):
        if i % (cols * rows) == 0:
            page = Image.new("RGB", (w * cols, (h + 20) * rows), "#221c2e")
        x, y = i % cols * w, (i // cols % rows) * (h + 20)
        page.paste(im.resize((w, h)), (x, y))
        ImageDraw.Draw(page).text((x + 5, y + h), text, "#fff2dd")
        if (i + 1) % (cols * rows) == 0:
            page.save(QA / f"{prefix}{i // (cols * rows)}.jpg", quality=94)
    if (i + 1) % (cols * rows):
        page.save(QA / f"{prefix}{i // (cols * rows)}.jpg", quality=94)


def stills(shots):
    for s in shots:
        for k in (0.22, 0.76):
            n = round(s.frames * k)
            with Image.open(OUT / "stills" / f"{s.name}_{n:04}.png") as im:
                yield f"{s.name}  {s.fx}  #{n}", im


def flow(shots):
    path = OUT / "p06_preview.mp4"
    info = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-of", "json", "-show_streams", str(path)]
        )
    )
    v, a = info["streams"]
    targets = {}
    count = 0
    for s in shots:
        for k in (0.12, 0.5, 0.88):
            targets[count + round((s.frames // 2 - 1) * k)] = s.name
        count += s.frames // 2
    targets[count - 1] = "END"
    if not (
        v["width"] == 480
        and v["height"] == 270
        and v["r_frame_rate"] == "12/1"
        and int(v["nb_frames"]) == count
        and a["sample_rate"] == "48000"
        and a["channels"] == 2
        and all(abs(float(st["duration"]) - count / 12) < 0.025 for st in (v, a))
    ):
        raise ValueError(info)
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(path),
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-",
    ]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for n in range(count):
            data = proc.stdout.read(480 * 270 * 3)
            if n in targets:
                yield (
                    f"{targets[n]}   {n / 12:.2f}s",
                    Image.frombytes("RGB", (480, 270), data),
                )
    if proc.returncode:
        raise subprocess.CalledProcessError(proc.returncode, cmd)
    print(count, "frames", len(targets), "samples", v["duration"], a["duration"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    parser.add_argument(
        "--compare", action="store_true", help="仮尺の委員会室4組で色を比較"
    )
    args = parser.parse_args()
    QA.mkdir(exist_ok=True)
    shots = load_shots("p06")
    check_stills(shots)
    faces(shots)
    grid(stills(shots), "stills", 4, 7)
    if args.compare:
        compare()
    if args.preview:
        grid(flow(shots), "flow", 6, 6)
