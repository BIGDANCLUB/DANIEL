import sys,cv2,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parent.parent/'out'
fs=sorted((R/'stills').glob('t_*.png'));a,b=map(int,sys.argv[1:3])
im=[cv2.resize(cv2.imread(str(f)),(960,540),interpolation=cv2.INTER_AREA) for f in fs[a:b]]
if len(im)%2:im.append(im[0]*0)
cv2.imwrite(str(R/f'sheet_{a}.jpg'),np.vstack([np.hstack(im[i:i+2]) for i in range(0,len(im),2)]))
print([f.name for f in fs])
