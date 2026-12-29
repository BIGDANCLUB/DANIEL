import numpy as np
from PIL import Image
import face
src=np.array(Image.open('../ref/orig_faces.png').convert('RGB'))[:,:,0].astype('f')
def bilinear(x,y):
 a=x.astype(int);b=y.astype(int);u=x-a;v=y-b
 return (src[b,a]*(1-u)+src[b,a+1]*u)*(1-v)+(src[b+1,a]*(1-u)+src[b+1,a+1]*u)*v
deg=np.arange(-90,91,dtype=float)
r=np.arange(38.,117.,.125)[None,:]
ang=np.radians(deg[:,None])
x=317+r*np.sin(ang)
y=295+r*np.cos(ang)
d=bilinear(x,y)
ii=np.argmax(d<145,axis=1)
idx=ii[:,None]+np.arange(-2,17)
mini=np.take_along_axis(d,idx,axis=1)
extremes=ii+np.argmin(mini,axis=1)-2
rows=np.arange(len(deg))
pts=np.array([x[rows,extremes],y[rows,extremes]]).T
if __name__=='__main__':
 for i in range(0,91,3):
    l=pts[90-i]; t=pts[90+i];print(i,round(317-l[0],1),round(l[1],1),round(t[0]-317,1),round(t[1],1),round(face.profile((l[1]+t[1])/2)[0],1))
