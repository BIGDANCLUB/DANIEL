import math,io,urllib.request,json
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
Z=17;n=2**Z
xy=lambda lat,lon:((lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n)
x0,y0=map(int,xy(35.6395,139.8705));x1,y1=map(int,xy(35.6195,139.8935))
def get(a):
    k,l,x,y=a
    for _ in range(3):
        try:return k,x,y,Image.open(io.BytesIO(urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/{l}/{Z}/{x}/{y}.jpg',timeout=12).read())).convert('RGB')
        except Exception:pass
    return k,x,y,None
L={'1974':'gazo1','1979':'gazo2','1984':'gazo3','1988':'gazo4','latest':'seamlessphoto'}
im={k:Image.new('RGB',((x1-x0+1)*256,(y1-y0+1)*256)) for k in L};miss={k:0 for k in L}
with ThreadPoolExecutor(8) as p:
    for k,x,y,t in p.map(get,[(k,l,x,y) for k,l in L.items() for x in range(x0,x1+1) for y in range(y0,y1+1)]):
        if t:im[k].paste(t,((x-x0)*256,(y-y0)*256))
        else:miss[k]+=1
for k,v in im.items():v.save(f'aerial/hi_{k}.jpg',quality=92)
json.dump(dict(Z=Z,x0=x0,y0=y0,x1=x1+1,y1=y1+1),open('aerial/hi.json','w'));print(im['latest'].size,'missing',miss)
