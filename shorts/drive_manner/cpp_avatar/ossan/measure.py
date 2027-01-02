"""Measure silhouette spans in the registered reference frames."""
import numpy as np
import cv2
from pathlib import Path
import json
ROOT=Path('../../art/sorikomi3d/real_spin')
def source(name):
    return cv2.imread(str(ROOT/(name+'.png')))[:,:,::-1].copy()
def measure(kind,step):
    table={}
    for a in range(0,360,step):
        im=source('%s/%03d'%(kind,a)).astype(float)
        m=(abs(im-im[0,0]).max(2)>29).astype('uint8')
        m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((4,4),np.uint8))
        runs={}
        for y in range(0,len(im),10):
            e=np.where(np.diff(np.r_[0,m[y],0]))[0]
            if e.size:runs[y]=e.tolist()
        table[a]=runs
    return table
if __name__=='__main__':
    data={'face':measure('face',30),'body':measure('body',45)}
    Path('out/review/measurements.json').write_text(json.dumps(data))
    for kind,views in data.items():
        for y in range(30,680 if kind=='face' else 1080,40):
            print(y,*(v.get(y,[]) for a,v in list(views.items())[:(7 if kind=='face' else 3)]))
