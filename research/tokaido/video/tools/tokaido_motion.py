"""試写 MP4 の瞬間的な明滅と、視点移動を追った三コマ差分。"""
import cv2
import numpy as np

class Temporal:
    def __init__(self):
        self.frames=[]
        self.values={k:[] for k in ['shadow','white','edge','all']}
        self.track_count=0
    def add(self,i,crop):
        if i%10>2:return
        if i%10==0:self.frames=[]
        self.frames.append(cv2.resize(crop,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        if len(self.frames)<3:return
        a,b,c=self.frames
        h,w=b.shape
        y,x=np.mgrid[10:h-10:8,10:w-10:8].astype('f')
        seed=np.stack((x,y),-1).reshape(-1,1,2)
        def follow(frame):
            p,s,e=cv2.calcOpticalFlowPyrLK(b,frame,seed,None,winSize=(13,13),maxLevel=3,
                criteria=(cv2.TERM_CRITERIA_COUNT|cv2.TERM_CRITERIA_EPS,12,.035))
            f=p[:,0,:]
            return p,(s[:,0]>0)&(f[:,0]>5)&(f[:,0]<w-6)&(f[:,1]>5)&(f[:,1]<h-6)
        p,ok=follow(a)
        q,stay=follow(c)
        # 対象物が撮影範囲を出る場合・カット・急旋回では同一地点の追跡にならない。
        valid=ok&stay&(np.linalg.norm((p+q-2*seed)[:,0,:],axis=1)<1.3)
        def sample(m,p):
            return cv2.remap(m,p,None,cv2.INTER_LINEAR).ravel().astype('f')
        def avg(frame,xy):return sample(cv2.blur(frame,(3,3)),xy)
        v=sample(b,seed)
        edge=sample(cv2.morphologyEx(b,cv2.MORPH_GRADIENT,np.ones((5,5),np.uint8)),seed)
        # 原寸で 6×6 画素相当の平均が前後の中間値から何階調離れたか。
        d=np.abs(avg(b,seed)-.5*(avg(a,p)+avg(c,q)))
        self.track_count+=len(v)
        for k,mask in [('shadow',v<65),('white',v>210),('edge',edge>118),('all',True)]:
            self.values[k].append(d[valid&mask])
    def report(self):
        def stats(segments):
            p=np.concatenate(segments)
            if not len(p):return None
            return dict(count=len(p),delta=np.percentile(p,[50,95,99,99.9]).round(2).tolist(),over32=round(100*float(np.mean(p>32)),5))
        return dict(candidates=self.track_count,**{k:stats(p) for k,p in self.values.items()})
