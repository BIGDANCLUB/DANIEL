from body import *
from PIL import Image
zones={'mike':[(632,272,50,27),(512,457,45,27),(755,457,45,27),(632,678,43,20),(632,487,21,12)],
       'emily':[(631,261,55,28),(523,454,34,23),(745,454,34,23),(635,638,33,14),(635,481,18,12)]}
def measure(n,img,offset=0):
    a=np.asarray(img).astype(float)
    return np.round([a[y-h:y+h,x-w-offset:x+w-offset,:3].mean((0,1)) for x,y,w,h in zones[n]],1)
def pair(n):
    ref=Image.open(ROOT/'turn'/f'{n}_face_front.png')
    model=Image.open(TMP/f'{n}_front.jpg')
    return measure(n,ref),measure(n,model,(1254-model.width)//2)
if __name__=='__main__':
    for n in zones:
        r,m=pair(n)
        print(n,np.c_[r,m,m-r])
        a=np.array(Image.open(ROOT/'turn'/f'{n}_face_front.png'))
        for x,y in ([(710,154),(540,105),(400,245),(672,76)] if n=='mike' else [(654,161),(407,223),(355,723),(627,81)]):
            pix=a[y-24:y+24,x-24:x+24,:3].reshape(-1,3)
            print(x,y,np.percentile(pix,[20,50,85],axis=0).round(0).tolist())
