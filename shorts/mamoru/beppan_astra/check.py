"""完成した MP4 から音量と長さを調べ、目で確認するための一覧を作る。"""
import json
import re
import subprocess

from PIL import Image, ImageDraw
from finish import FULL, SMALL, END, OUT
from sound import SCENES, FPS, TOTAL_FRAMES, WORK


def probe(path):
    info = subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",path])
    data = json.loads(info)
    v, a = data["streams"]
    secs = float(data["format"]["duration"])
    print(path.name, v["width"], v["height"], v["r_frame_rate"], v["nb_frames"], secs, a["codec_name"])
    assert v["r_frame_rate"] == "30/1" and a["codec_name"] == "aac"
    assert (v["width"], v["height"]) == ((1080,1920) if path == FULL else (720,1280))
    assert int(v["nb_frames"]) == END and 58.5 <= secs <= 59
    return a


def loudness(path, start, end):
    stats = subprocess.run(["ffmpeg","-nostats","-i",path,"-vn","-af",
                            f"atrim=start={start}:end={end},asetpts=PTS-STARTPTS,ebur128=peak=true",
                            "-f","null","-"], stderr=subprocess.PIPE, text=True, check=True).stderr
    result = stats.split("Summary:")[-1]
    level = float(re.search(r"I:\s+(-?[\d.]+) LUFS", result)[1])
    print(f"{start:g}–{end:g}s  {level} LUFS", result.split("True peak:")[-1].strip())
    return level


def sheets(path, start):
    # 1秒ごと。全カットの頭と終わり、巻き戻し、バッグを丸で示す瞬間も追加。
    step = (END-start)/TOTAL_FRAMES
    frames = set(range(0, END, FPS)) | {start-1, END-1}
    for name, scene in SCENES.items():
        if name == "hook":
            continue
        first = start+round(scene["frame"]*step)
        frames.update([first+1, first-2])
    frames.update(round(t*FPS) for t in (6.43,7.19,14.40,18.97,19.43,23.21,26.03,34.64,36.73,44.93,49.5,57.18,58.21))
    frames = sorted(i for i in frames if 0<=i<END)
    select = "+".join(f"eq(n\\,{f})" for f in frames)
    w,h = 270,480
    cmd = ["ffmpeg","-v","error","-i",path,"-vf",f"select='{select}',scale={w}:{h}:flags=lanczos",
           "-vsync","0","-pix_fmt","rgb24","-f","rawvideo","-"]
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as ff:
        for j,i in enumerate(frames):
            if j%15 == 0:
                sheet = Image.new("RGB",(5*(w+3),3*(h+22)), "#182133")
            im = Image.frombytes("RGB", (w,h), ff.stdout.read(w*h*3))
            x, y = (j%5)*(w+3), (j%15//5)*(h+22)
            sheet.paste(im,(x,y))
            ImageDraw.Draw(sheet).text((x+4,y+h+3), f"{i/FPS:.2f}s   #{i}", fill="white")
            if j%15==14 or j==len(frames)-1:
                sheet.save(WORK/f"{path.stem}-check-{j//15}.jpg", quality=94)
    assert not ff.returncode
    print("Frames in sheets:",len(frames))


if __name__ == "__main__":
    start = int(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
                                         "-show_entries","stream=nb_frames","-of","csv=p=0",OUT/"title.mp4"]))
    for path in FULL, SMALL:
        probe(path)
        for a,b in [(0,start/FPS),(start/FPS, END/FPS),(0,END/FPS)]:
            loudness(path,a,b)
        sheets(path,start)
