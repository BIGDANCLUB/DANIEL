import math,io,urllib.request,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
Z=15
def xy(lat,lon):
    n=2**Z;return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
x0,y0=map(int,xy(35.641,139.866)); x1,y1=map(int,xy(35.618,139.900))
L={'1961-69':('ort_old10','png'),'1974-78':('gazo1','jpg'),'1979-83':('gazo2','jpg'),'1984-86':('gazo3','jpg'),'1988-90':('gazo4','jpg'),'2004-':('airphoto','png'),'2009':('nendophoto2009','png'),'2019':('nendophoto2019','png'),'latest':('seamlessphoto','jpg')}
def get(a):
    k,l,e,x,y=a
    try: return k,x,y,Image.open(io.BytesIO(urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/{l}/{Z}/{x}/{y}.{e}',timeout=12).read())).convert('RGB')
    except Exception as ex: return k,x,y,None
jobs=[(k,l,e,x,y) for k,(l,e) in L.items() for x in range(x0,x1+1) for y in range(y0,y1+1)]
W,H=(x1-x0+1)*256,(y1-y0+1)*256
im={k:Image.new('RGB',(W,H),(200,0,200)) for k in L};n={k:0 for k in L}
with ThreadPoolExecutor(6) as p:
    for k,x,y,t in p.map(get,jobs):
        if t: im[k].paste(t,((x-x0)*256,(y-y0)*256));n[k]+=1
print(W,H,len(jobs)//len(L),n)
s=Image.new('RGB',(3*480,3*int(480*H/W)))
for i,(k,v) in enumerate(im.items()):
    v.save(f'aerial/{k}.png');t=v.resize((480,int(480*H/W)));ImageDraw.Draw(t).text((8,8),k,fill='yellow',stroke_width=2,stroke_fill='black');s.paste(t,(i%3*480,i//3*t.height))
s.save('aerial/sheet.jpg')
