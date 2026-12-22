"""本番サイズの表情・過去章との比較、試写MP4から各カット3コマを点検。"""

import argparse
import json
import subprocess

from PIL import Image, ImageDraw

from check_p07 import sample, sheet, stills
from compose import SMALL, frame_path, picture
from parts import OUT
from timeline import load_shots

QA = OUT / "qa_p08"
FACES = [
    ("glance", "母の視線"),
    ("written", "顔に書いてある"),
    ("how", "照れ"),
    ("invite", "お昼、いっしょに？"),
    ("betray", "うらぎり者ー！"),
    ("thumb", "よかったな"),
    ("chime", "チャイム"),
    ("giggle", "くすくす"),
    ("practice", "練習中"),
    ("really", "ほんと？"),
    ("stare", "じっと見る"),
    ("rosy", "赤くなる"),
    ("true", "ほんとみたい"),
    ("cheating", "首をかしげる"),
    ("cough", "むせる"),
    ("pale", "青ざめる"),
    ("huh", "目が点"),
    ("above", "金の光"),
    ("scarlet", "そんなに！？"),
    ("panic", "ちょっと待って！"),
    ("hide", "両手でかくす"),
    ("peek", "もう一度"),
    ("secret", "ないしょ"),
    ("howmany", "最後の笑顔"),
]
PAIRS = [
    ("s10_112", "again", "台所の朝"),
    ("p06_s03_0036", "good", "あなたの笑顔"),
    ("p06_s46_0068", "rosy", "あなたの目もと"),
    ("p07_s46_0055", "above", "まどかの瞳"),
    ("p07_s49_0082", "secret", "まどかの笑顔"),
    ("p07_s21_0064", "thumb", "大地の笑顔"),
]


def faces(table):
    for f, text in FACES:
        s = table[f]
        n = sample(s, 0.22 if f in ("secret", "scarlet", "chime") else 0.76)
        yield f"{s.name[-3:]}　{text}", picture(s, n)


def compare(table):
    for stem, f, text in PAIRS:
        path = OUT / ("stills" if stem.startswith("p") else "") / (stem + ".png")
        with Image.open(path) as im:
            yield stem.split("_0")[0] + "　" + text, im.convert("RGB")
        s = table[f]
        yield s.name + "　" + text, picture(s, sample(s))


def preview(shots):
    movie = OUT / "p08_preview.mp4"
    info = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-of", "json", "-show_streams", movie]
        )
    )
    v, a = info["streams"]
    count = 0
    targets = {}
    for s in shots:
        for k in (0.12, 0.5, 0.88):
            targets[count + round((s.frames // 2 - 1) * k)] = s.name
        count += s.frames // 2
        if s.actor:
            for n in range(1, s.frames + 1, 2):
                path = frame_path(s, n, True)
                assert (
                    path.is_file()
                    and json.loads(path.with_suffix(".json").read_text())["timing"]
                    == s.timing
                ), path
    targets[count - 1] = "END"
    assert (v["width"], v["height"]) == SMALL and v["r_frame_rate"] == "12/1"
    assert (
        int(v["nb_frames"]) == count
        and a["sample_rate"] == "48000"
        and a["channels"] == 2
    )
    assert all(abs(float(x["duration"]) - count / 12) < 0.025 for x in (v, a))
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        movie,
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-",
    ]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for i in range(count):
            data = proc.stdout.read(480 * 270 * 3)
            if i in targets:
                yield (
                    f"{targets[i]}   {i / 12:.2f}s",
                    Image.frombytes("RGB", SMALL, data),
                )
    assert proc.returncode == 0
    print(count, "frames", len(targets), "samples", v["duration"], a["duration"])


def grid(entries, name, cols):
    for i, (text, im) in enumerate(entries):
        if i % (cols * 6) == 0:
            page = Image.new("RGB", (cols * 320, 1200), "#14162c")
        x, y = i % cols * 320, (i // cols % 6) * 200
        page.paste(im.resize((320, 180)), (x, y))
        ImageDraw.Draw(page).text((x + 6, y + 181), text, "#fff2dd")
        if (i + 1) % (cols * 6) == 0:
            page.save(QA / f"{name}{i // (cols * 6)}.jpg", quality=93)
    if (i + 1) % (cols * 6):
        page.save(QA / f"{name}{i // (cols * 6)}.jpg", quality=93)
    print(name, i + 1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true")
    args = ap.parse_args()
    QA.mkdir(exist_ok=True)
    shots = load_shots("p08")
    table = {s.fx: s for s in shots}
    grid(stills(shots), "stills", 4)
    sheet(
        faces(table), 4, 6, 512, "第8章　後日談　　　表情", OUT / "p08_face_check.png"
    )
    sheet(
        compare(table),
        2,
        6,
        672,
        "第1・6・7章　　　　　　　　　　　　　　第8章",
        OUT / "p08_look_compare.png",
    )
    if args.preview:
        grid(preview(shots), "flow", 6)
