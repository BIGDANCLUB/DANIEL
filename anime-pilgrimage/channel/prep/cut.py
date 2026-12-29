"""cut.py in_prefix out.png [scale]: keeps the square of the map and paints its cut sides (earth layers)"""
import sys,json
from PIL import Image,ImageDraw,ImageFilter,ImageChops
p,o=sys.argv[1:3]; im=Image.open(p+'.png').convert('RGB'); W,H=im.size; sd=json.load(open(p+'.json')); K=2; q=lambda pts:[(x*W*K,y*H*K) for x,y in pts]
top=Image.new('L',(W*K,H*K)); ImageDraw.Draw(top).polygon(sum((q(s['top'])[:-1] for s in sd),[]),fill=255)
area=lambda pts:sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(pts,pts[1:]+pts[:1]))
sign=1 if area(sum((s['top'][:-1] for s in sd),[]))>0 else -1
cv=Image.new('RGBA',(W*K,H*K)); d=ImageDraw.Draw(cv)
for i,s in enumerate(sd):
    a,b=s['top'][0],s['top'][-1]; quad=[a,b,s['base'][1],s['base'][0]]
    if area(quad)*sign>0: continue                          # a side that faces away
    sh=1 if i%2 else .74
    for f0,f1,c in ((0,.10,(92,140,70)),(.10,.55,(176,124,78)),(.55,1,(128,84,54))):
        n=len(s['top']); base=[tuple(s['base'][0][k]+(s['base'][1][k]-s['base'][0][k])*j/(n-1) for k in (0,1)) for j in range(n)]
        L=lambda f:[tuple(t[k]+(u[k]-t[k])*f for k in (0,1)) for t,u in zip(s['top'],base)]
        d.polygon(q(L(f0)+L(f1)[::-1]),fill=tuple(int(v*sh) for v in c)+(255,))
cv=cv.resize((W,H),Image.LANCZOS); t=im.convert('RGBA'); t.putalpha(top.resize((W,H),Image.LANCZOS)); cv.alpha_composite(t); cv.crop(cv.getbbox()).save(o); print(cv.getbbox())
