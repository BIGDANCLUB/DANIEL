"""画面上で1コマだけ反転する画素を局所表示。前・中・後と該当画素を拡大して保存。"""
from review_v5 import OUT, DEST, write
import cv2
import numpy as np

limits=[(364,412,449,508),(651,535,754,653),(451,665,523,742),(773,482,850,600)]
stream=cv2.VideoCapture(str(OUT/'parts/range_0082.00_0086.00.mp4'))
prev=aa=None
frames=0
candidates=[[] for i in limits]
while True:
    ok,bgr=stream.read()
    if not ok:break
    patches=[bgr[y:v,x:u].copy() for x,y,u,v in limits]
    if aa is not None:
        for i,trio in enumerate(zip(aa,prev,patches)):
            a,b,c=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in trio]
            mark=(cv2.absdiff(a,b)>32)&(cv2.absdiff(c,b)>32)&(cv2.absdiff(a,c)<=8)
            n=np.count_nonzero(mark)
            if n:
                _,_,sizes,_=cv2.connectedComponentsWithStats(mark.astype('uint8'))
                mask=trio[1].copy()
                mask[mark]=(30,45,255)
                panel=np.concatenate([*trio,mask],axis=1)
                candidates[i].append((n,frames-1,sizes[1:,cv2.CC_STAT_AREA].max(),panel))
    aa,prev=prev,patches
    frames+=1
stream.release()
rows=[]
output=[]
for region,cases in zip(['白線と横断歩道','ビルの影','レール','窓'],candidates):
    if not cases:continue
    cases.sort(key=lambda e:-e[0])
    print(region,'反転を検出したコマ',len(cases),'最大連結画素',max(c[2] for c in cases))
    for j,(n,f,s,panel) in enumerate(cases):
        t=82+f/60
        rows.append([region,round(t,5),n,s])
        if j<3:
            head=np.full((panel.shape[0]+25,420,3),19,dtype='uint8')
            head[25:,:panel.shape[1]]=panel
            cv2.putText(head,f'{t:.3f} s     {n} px    max {s} px',(8,18),cv2.FONT_HERSHEY_SIMPLEX,.48,(241,241,241))
            output.append(head)
write('flashes.csv',['領域','秒','単発反転画素','最大連結画素'],rows)
if output:
    cv2.imwrite(str(DEST/'flashes.png'),cv2.resize(np.vstack(output),None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST))
