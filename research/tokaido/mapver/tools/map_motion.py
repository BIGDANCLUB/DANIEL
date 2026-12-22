"""指定した確認用MP4を全コマ読み、表示時刻・連続性・明るさ・一瞬の戻りを調べる。"""
import csv
import json
from pathlib import Path
import av
import cv2
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/"out"/"review1"
FPS=60
RANGES=[(0,12),(95,112),(188,224)]
# 3つの完成した部分動画から、動きの節目とその前後のコマを抜粋。
PROBES={
    0:[0,.3,.65,1.35,1.75,1.8,1.95,2.75,3.88,9+59/60,10,10.22],
    95:[99.95,100,100.3,100.55,100.8,101.8,109.95,110,110.35,110.8,111.78,111.8],
    188:[189.98,190,191.8,199.98,200.3,200.6,204.3,210.5,211.99,212.35,212.6,223+59/60],
}


def examine(a,b):
    src=ROOT/"out"/"parts"/f"range_{a:07.2f}_{b:07.2f}.mp4"
    stats=[]
    crops=[]
    select={round((t-a)*FPS) for t in PROBES[a]}
    back=prev=None
    with av.open(str(src)) as video:
        stream=video.streams.video[0]
        audio=video.streams.audio[0] if len(video.streams.audio) else None
        audio_length=round(float(audio.duration*audio.time_base),4) if audio and audio.duration else 0
        assert (stream.width,stream.height,stream.average_rate)==(1920,1080,FPS)
        stream.thread_type="AUTO"
        for i,f in enumerate(video.decode(stream)):
            assert abs(f.time-i/FPS)<1.e-6, (i,f.time)
            if i in select:
                tile=np.full((290,480,3),(31,25,18),np.uint8)
                tile[:270]=cv2.resize(f.to_ndarray(format="bgr24"), (480,270), interpolation=cv2.INTER_AREA)
                cv2.putText(tile,f"{a+i/FPS:.3f} s",(6,285),cv2.FONT_HERSHEY_DUPLEX,.5,(235,240,250),1,cv2.LINE_AA)
                crops.append(tile)
            # 変換せず輝度プレーンの全画素を使用。3コマ比較は縮小して符号化ノイズを抑える。
            p=f.planes[0]
            y=np.ndarray((1080,1920),dtype=np.uint8,buffer=p,strides=(p.line_size,1))
            luma,sdev=cv2.meanStdDev(y)
            small=cv2.resize(y,(480,270),interpolation=cv2.INTER_AREA)
            change=skip=shrink=0.
            if i:
                d=cv2.absdiff(y,prev)
                change=float(cv2.mean(d)[0])
                shrink=cv2.mean(cv2.absdiff(small,last))[0]
            if i>1:
                skip=cv2.mean(cv2.absdiff(small,back))[0]
            stats.append([a+i/FPS,float(luma.item()),float(sdev.item()),change,shrink,skip])
            back=last if i else None
            last=small
            prev=y.copy()
    assert len(stats)==(b-a)*FPS and len(crops)==12
    grid=np.vstack([np.hstack(crops[j:j+3]) for j in range(0,12,3)])
    cv2.imwrite(str(DEST/f"video_{a:03d}.jpg"),grid,[cv2.IMWRITE_JPEG_QUALITY,94])
    with (DEST/f"delta_{a:03d}.csv").open("w",encoding="utf-8",newline="") as fp:
        out=csv.writer(fp)
        out.writerow(["t","Y","sd","absDiff","quarterSize","quarterSkip"])
        out.writerows([[f"{v:.6f}" for v in row] for row in stats])
    t,y,sd,delta,step,skip=np.array(stats).T
    # 大きく変わった直後に元の絵へ戻る、1コマだけのちらつきを検出。
    flicker=(np.minimum(step[1:-1],step[2:])>1)&(skip[2:]<.5*np.minimum(step[1:-1],step[2:]))
    # 直前・直後より明暗が急変する箇所、5コマ幅の局所平均に対する停止・急な飛び。
    spikes=np.abs(y[1:-1]-(y[:-2]+y[2:])/2)
    med=np.median(np.lib.stride_tricks.sliding_window_view(delta[1:],5),axis=1)
    ratio=delta[3:-2]/np.maximum(.01,med)
    suspect=((ratio<.20)&(med>1))|((ratio>3.2)&(delta[3:-2]>3))
    def summary(data):
        return [round(float(v),4) for v in np.percentile(data,[0,50,100])]
    return dict(start=a,end=b,frames=len(stats),fps=FPS,audio_seconds=audio_length,Y=summary(y),sd=summary(sd),
                absDiff=summary(delta[1:]),maxAt=round(float(t[1+np.argmax(delta[1:])]),4),
                duplicates=t[1:][delta[1:]==0].tolist(),
                blank=t[(sd<8)|(y<22)|(y>232)].tolist(),
                flash=t[1:-1][flicker|(spikes>9)].round(4).tolist(),
                outliers=t[3:-2][suspect].round(4).tolist(),
                largestLightPulse=round(float(max(spikes)),3))


if __name__=="__main__":
    result=[]
    for a,b in RANGES:
        src=ROOT/"out"/"parts"/f"range_{a:07.2f}_{b:07.2f}.mp4"
        if src.is_file():
            row=examine(a,b)
            result.append(row)
            print(row,flush=True)
    (DEST/"motion.json").write_text(json.dumps(result,indent=2),encoding="utf8")
