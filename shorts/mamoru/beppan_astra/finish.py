"""映像はコマ数、音はサンプル数で長さをそろえる。"""
import subprocess

from sound import WORK, FPS, SR, TOTAL_FRAMES

OUT = WORK / "out"
FULL = OUT / "MM-005_astra.mp4"
SMALL = OUT / "MM-005_astra_720p.mp4"
END = round(58.8*FPS)


def run(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def main():
    title = OUT/"title.mp4"
    main_video = OUT/"main.mp4"
    def frames(path):
        return int(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
                                            "-show_entries","stream=nb_frames","-of","csv=p=0",path]))
    start = frames(title)
    n = END - start
    assert frames(main_video) == TOTAL_FRAMES
    speed = TOTAL_FRAMES / n
    print(f"Title {start} frames. Main {TOTAL_FRAMES} to {n} at {speed:.6f}x", flush=True)

    # 速度変更は本編だけ。AAC の末尾の空白が入らないよう、元の WAV を使う。
    graph = (
        f"[0:v]setpts=PTS-STARTPTS,setsar=1[head];"
        f"[1:v]settb=AVTB,setpts=PTS*{n}/{TOTAL_FRAMES},fps={FPS},setsar=1[body];"
        "[head][body]concat=n=2:v=1:a=0[v];"
        f"[2:a]aresample={SR},atrim=end_sample={start*SR//FPS},asetpts=PTS-STARTPTS[intro];"
        f"[3:a]atempo={speed},volume=0.3dB,apad,atrim=end_sample={n*SR//FPS},asetpts=PTS-STARTPTS[main];"
        "[intro][main]concat=n=2:v=0:a=1,alimiter=limit=0.89:level=0:latency=1[a]"
    )
    run("-i",title,"-i",main_video,"-i",OUT/"title.mp4.wav","-i",OUT/"main.wav",
        "-filter_complex",graph,"-map","[v]","-map","[a]","-r",str(FPS),
        "-c:v","libx264","-preset","fast","-crf","22","-pix_fmt","yuv420p",
        "-c:a","aac","-b:a","192k","-movflags","+faststart", FULL)
    assert frames(FULL) == END
    run("-i",FULL,"-vf","scale=720:1280:flags=lanczos","-c:v","libx264","-crf","28",
        "-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",SMALL)
    assert frames(SMALL) == END


if __name__ == "__main__":
    main()
