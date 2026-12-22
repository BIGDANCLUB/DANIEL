"""試写を全コマ復号。前後との差と、中央だけ輝度が反転する画素を別々に数える。"""
import json
import subprocess
import cv2
import numpy as np
from review_v5 import OUT, TL, write

def motion(a,b):
    path=OUT/'parts'/f'range_{a:07.2f}_{b:07.2f}.mp4'
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
        'stream=codec_type,codec_name,width,height,r_frame_rate','-of','json',str(path)]))['streams']
    fps=TL['fps']
    assert any(s.get('width')==1920 and s['height']==1080 and s['r_frame_rate']==f'{fps}/1' for s in info)
    assert any(s['codec_name']=='aac' for s in info)
    v=cv2.VideoCapture(str(path))
    rois={'地図・街':(0,180,1059,850)} if b<900 else {'カード右上':(1152,0,1920,486)}
    if a==82:
        rois.update({'窓':(773,482,850,600),'白線・横断歩道':(364,412,449,508),
                     'ビルの影':(651,535,754,653),'レール':(451,665,523,742)})
    green=[]
    i=0
    aa=prev=None
    rows=[]
    while True:
        ok,bgr=v.read()
        if not ok:break
        if a==628.8:
            # 引き出し線・駅名から離れた同じ150列。白い流動点が通過しても黄緑が残るか。
            blue,g,r=cv2.split(bgr[366:420,683:833].astype(np.int16))
            lime=(g>165)&(g-r>26)&(r>105)&(r-blue>35)
            green.append([round(a+i/fps,5),int(lime.sum()),int(np.any(lime,axis=0).sum())])
        now=cv2.cvtColor(bgr,cv2.COLOR_BGR2GRAY)
        if prev is not None:
            gap=cv2.absdiff(prev,now)
            if aa is not None:
                peak=cv2.bitwise_and(cv2.compare(gap,32,cv2.CMP_GT),cv2.compare(lastgap,32,cv2.CMP_GT))
                peak=cv2.bitwise_and(peak,cv2.compare(cv2.absdiff(aa,now),8,cv2.CMP_LE))
            for name,(x,y,r,u) in rois.items():
                diff=gap[y:u,x:r]
                spike=None if aa is None else cv2.countNonZero(peak[y:u,x:r])
                rows.append([a,round(a+i/fps,5),name,round(cv2.mean(gap)[0],5),
                             round(cv2.mean(diff)[0],5),cv2.countNonZero(diff),spike,diff.size])
            lastgap=gap
        aa,prev=prev,now
        i+=1
    v.release()
    if green:
        write('shibuya.csv',['秒','黄緑の画素数','黄緑を含む列数（150列中）'],green)
        print('山手線の黄緑 最小画素数・列数',*[min(r[j] for r in green) for j in (1,2)])
    assert i==round((b-a)*fps),(i,b-a)
    summary=[]
    for region in rois:
        samples=[r for r in rows if r[2]==region]
        totals=sum(s[6] for s in samples[1:])
        frac=totals/((len(samples)-1)*samples[0][-1])*100
        col=[s[4] for s in samples]
        tail=samples[-fps:]
        summary.append([a,b,i,region,*[round(p,5) for p in [np.mean(col),np.percentile(col,95),max(col)]],
                       samples[col.index(max(col))][1],sum(s[3]==0 for s in samples),sum(s[5]>0 for s in tail),
                       samples[-1][5],totals,round(frac,6)])
    return rows,summary

if __name__=='__main__':
    frames=[]
    stats=[]
    for a,b in [(60.6,66.6),(82,86),(237.9,242.4),(628.8,632.8),(820.5,829.5),(900.8,TL['duration'])]:
        r,s=motion(a,b)
        frames+=r
        stats+=s
        for row in s:print(*row)
    write('motion.csv',['始点','終点','コマ','範囲','差平均','差P95','差最大','最大時刻',
          '全画面静止回数','末尾60回の変化回数','最終変化画素','単発反転画素の合計','単発反転率(%)'],stats)
    write('motion_frames.csv',['始点','秒','範囲','全画面の差','範囲内の差','変化画素',
          '直前のコマの単発反転画素','範囲の画素数'],frames)
