"""第5章の静止画・字幕を調べ、撮影した顔と試写から一覧を作る。"""

import argparse
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

from compose import caption, frame_path, label
from festival_fx import picture
from parts import BOY, FPS, GIRL, OUT
from parts.p05 import K
from timeline import load_shots

# 画角が違うカットでも頭の大きさが揃うよう、3Dの投影位置と画幅から切り出す。
FACES = [
    (GIRL, "blue", "ふだんの笑顔", 0.76),
    (GIRL, "hug", "にっこり", 0.76),
    (GIRL, "stiff", "かたまる", 0.76),
    (GIRL, "mask", "返事の前", 0.22),
    (GIRL, "forced", "作り笑顔", 0.76),
    (GIRL, "pale", "青ざめる", 0.76),
    (GIRL, "innocent", "うつむく", 0.76),
    (GIRL, "panic5", "あわてて赤面", 0.22),
    (GIRL, "widen", "おどろく", 0.22),
    (GIRL, "noticed", "ほほが染まる", 0.76),
    (GIRL, "tears", "涙が光る", 0.76),
    (GIRL, "thanks", "ありがとう", 0.76),
    (K, "senior", "白い歯", 0.76),
    (K, "whisper", "小声", 0.76),
    (K, "crack", "凍った笑顔", 0.76),
    (K, "tsk", "舌打ち", 0.22),
    (BOY, "minusword", "おどろき", 0.76),
    (BOY, "invisible", "迷い", 0.76),
    (BOY, "shout", "ちがいます！", 0.22),
    (BOY, "mystery", "照れ", 0.76),
]


def check_stills(shots):
    for s in shots:
        for _, _, _, words in s.captions:
            for line in words.splitlines():
                for small in (False, True):
                    im = caption(line, "white", small)
                    left, top, right, bottom = im.getbbox()
                    if not (
                        0 < left < right < im.width and 0 < top < bottom < im.height
                    ):
                        raise ValueError(f"{s.name} 字幕の枠を確認してください")
        for k in (0.22, 0.76):
            n = round(s.frames * k)
            path = frame_path(s, n, False)
            track = json.loads(path.with_suffix(".json").read_text())
            if track["timing"] != s.timing:
                raise ValueError(f"{s.name} の再撮影が必要です")
            with Image.open(OUT / "stills" / f"{s.name}_{n:04}.png") as im:
                if im.size != (1920, 1080):
                    raise ValueError(im.filename)
                im.verify()
    print(len(shots) * 2, "stills", sum(len(s.captions) for s in shots), "captions")


def faces(shots):
    table = {s.fx: s for s in shots}
    sheet = Image.new("RGB", (2112, 102 + 466 * (len(FACES) // 4) + 18), "#222033")
    d = ImageDraw.Draw(sheet)
    label(d, 32, 52, "第5章　マイナスの先輩", 41, "#fff4d8", anchor="lm")
    label(d, 2078, 52, "まどか　／　九条　／　あなた", 30, "#ffdb94", anchor="rm")
    for i, (who, fx, title, k) in enumerate(FACES):
        s = table[fx]
        n = round(s.frames * k)
        path = frame_path(s, n, False)
        track = json.loads(path.with_suffix(".json").read_text())
        with Image.open(path) as src:
            im = picture(src.copy(), s, (n - 1) / FPS, (n - 1) / (s.frames - 1), track)
        x, y = track["marks"][who]["face"]
        scale = im.width / track["width"]
        w = min(1376, round(1.94 * scale * (1.075 if who == K else 1)))
        h = round(w * 0.78)
        left = round(x * im.width - w / 2)
        top = min(im.height - h, max(0, round(y * im.height - h * 0.62)))
        crop = im.crop((left, top, left + w, top + h))
        col, row = 24 + 520 * (i % 4), 102 + 466 * (i // 4)
        sheet.paste(crop.resize((504, 393), Image.Resampling.LANCZOS), (col, row))
        color = {GIRL: "#ffdaea", K: "#ffdb94", BOY: "#bfe6ff"}[who]
        label(d, col + 3, row + 424, title, 28, color, anchor="lm")
        label(d, col + 501, row + 424, s.name.split("_")[1], 22, "#b1aaca", anchor="rm")
    sheet.save(OUT / "p05_face_check.png")


def flow(shots, folder: Path):
    """実際にエンコードした MP4 から各カットの前・中・後と最終コマを抜く。"""
    path = OUT / "p05_preview.mp4"
    info = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-of", "json", "-show_streams", str(path)]
        )
    )
    v, a = info["streams"]
    count = sum(s.frames for s in shots) // 2
    if not (
        v["width"] == 480
        and v["height"] == 270
        and int(v["nb_frames"]) == count
        and a["sample_rate"] == "48000"
        and a["channels"] == 2
        and all(
            abs(float(stream["duration"]) - count / 12) < 0.025 for stream in (v, a)
        )
    ):
        raise ValueError(info)
    folder.mkdir(exist_ok=True)
    index = {}
    start = 0
    for s in shots:
        for k in (0.12, 0.5, 0.88):
            index[start + round((s.frames // 2 - 1) * k)] = s.name
        start += s.frames // 2
    index[count - 1] = "END"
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
    j = 0
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for n in range(count):
            data = proc.stdout.read(480 * 270 * 3)
            if n not in index:
                continue
            if not j % 36:
                page = Image.new("RGB", (6 * 246, 6 * 157), "#1a1725")
            im = Image.frombytes("RGB", (480, 270), data)
            x, y = 246 * (j % 6), 157 * (j % 36 // 6)
            page.paste(im.resize((240, 135)), (x, y))
            ImageDraw.Draw(page).text(
                (x + 2, y + 135), f"{index[n]}   {n / 12:.2f}s", fill="#fff6d5"
            )
            if j % 36 == 35 or n == count - 1:
                page.save(folder / f"flow{j // 36}.jpg", quality=94)
            j += 1
    if proc.returncode:
        raise subprocess.CalledProcessError(proc.returncode, cmd)
    print(count, "frames", j, "samples", v["duration"], a["duration"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    shots = load_shots("p05")
    check_stills(shots)
    faces(shots)
    if args.preview:
        flow(shots, OUT / "qa_p05")
