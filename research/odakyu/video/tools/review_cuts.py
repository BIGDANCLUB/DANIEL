"""60秒ごとの接合点。前後5コマと、別の Chrome で境目から再開した PNG を比較する。"""
import hashlib
import cv2
import numpy as np
from review_v5 import TL, chrome, write

def digest(data):
    return hashlib.sha256(data).hexdigest()

def decode(data):
    return cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)

def mad(a, b):
    return round(sum(cv2.mean(cv2.absdiff(a, b))[:3])/3, 5)

if __name__=='__main__':
    fps=TL['fps']
    cuts=list(range(60,int(TL['duration']),60))
    samples={}
    with chrome() as c:
        for t in cuts:
            pngs=[c.shot(t+i/fps,'png') for i in range(-3,3)]
            frames=list(map(decode,pngs))
            delta=[mad(a,b) for a,b in zip(frames,frames[1:])]
            samples[t]=(pngs[3],delta)
    rows=[]
    with chrome() as c:
        for t in cuts[::-1]:
            png,delta=samples[t]
            fresh=c.shot(t,'png')
            diff=cv2.absdiff(decode(png),decode(fresh))
            changed=np.count_nonzero(np.any(diff,axis=2))
            ratio=delta[2]/max(.00001,np.median(delta[:2]+delta[3:]))
            rows.append([t,*delta,round(ratio,3),digest(png),digest(fresh),changed,diff.max()])
            print(t,delta,round(ratio,3),changed,diff.max(),flush=True)
    write('cuts.csv',['境界秒','直前2','直前1','境界の平均絶対差','直後1','直後2','周囲中央値との比',
          '連続描画PNGのSHA256','別起動PNGのSHA256','差のある画素','最大階調差'],reversed(rows))
