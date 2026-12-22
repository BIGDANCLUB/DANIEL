"""原寸で影・窓・白線・山の斜面を比較。前後は近いのに1コマだけ変化する画素を数える。"""
from review_tokaido import *
cv2.setNumThreads(2)
cases=[
    (0,21,[('山の地形',638,215,846,326),('市街と柱の上端',846,415,968,562),('海岸線',825,549,913,637)]),
    (1,175.2,[('窓',645,150,763,239),('影',324,753,395,845),('ロータリーの白線',635,646,783,785)]),
    (2,237.35,[('窓',425,187,508,319),('影',829,644,950,786),('屋上の駐車区画',182,458,299,531)]),
    (3,502.1,[('山側の斜面',24,410,190,575),('砂浜・海岸',736,592,947,766)])]
out=[];gallery=[]
for k,t,parts in cases:
    a,b=RANGES[k]
    v=cv2.VideoCapture(str(OUT/'parts'/f'range_{a:07.2f}_{b:07.2f}.mp4'))
    start=round((t-a)*fps)
    v.set(cv2.CAP_PROP_POS_FRAMES,start)
    series=[]
    for i in range(120):
        ok,img=v.read();assert ok
        series.append([img[y:u,x:z].copy() for name,x,y,z,u in parts])
    v.release()
    for j,(name,x,y,z,u) in enumerate(parts):
        a1=np.stack([cv2.cvtColor(r[j],cv2.COLOR_BGR2GRAY) for r in series]).astype(np.int16)
        pulse=(abs(a1[2:]-a1[:-2])<=8)&(abs(a1[2:]-a1[1:-1])>32)&(abs(a1[:-2]-a1[1:-1])>32)
        peak=max([int(cv2.connectedComponentsWithStats(m.astype('B'),8)[2][1:,4].max()) for m in pulse if m.any()] or [0])
        out.append(dict(start=t,zone=name,xyxy=[x,y,z,u],frames=120,count=int(pulse.sum()),pixels=pulse.size,ratio=float(pulse.mean()*100),largest=peak))
        print(t,name,round(pulse.mean()*100,6),peak)
        pix=np.argmax(pulse.sum((1,2)))
        ims=[series[q][j] for q in [pix,pix+1,pix+2]]
        red=ims[1].copy();red[cv2.dilate(pulse[pix].astype('B'),np.ones((3,3),'B'))!=0]=[0,0,255]
        strip=np.hstack([cv2.resize(q,(331,184),interpolation=cv2.INTER_NEAREST) for q in ims+[red]])
        cv2.putText(strip,'%.3fs'%(a+(start+pix+1)/fps),(8,24),cv2.FONT_HERSHEY_DUPLEX,.65,(220,255,255),1,cv2.LINE_AA)
        gallery.append(strip)
save('patches.json',out)
cv2.imwrite(str(DEST/'patches.jpg'),np.vstack(gallery),[cv2.IMWRITE_JPEG_QUALITY,94])
