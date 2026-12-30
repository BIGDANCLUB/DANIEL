"""試しの画を4つに分けて同時に描き、1枚にまとめる。 shots.py 出力.jpg id:カメラ[:時刻] ..."""
import json,subprocess,sys,time
from PIL import Image
out,L=sys.argv[1],[a.split(':') for a in sys.argv[2:]]; L=[[a[0],a[1],float(a[2]) if len(a)>2 else .6,float(a[3]) if len(a)>3 else .5] for a in L]; t=time.time(); N=min(4,len(L)); parts=[L[i::N] for i in range(N)]
P=[subprocess.Popen(['node','probe.cjs','/announce3d/lab.mjs','shots',json.dumps({'list':p,'w':240,'h':325,'cols':len(p),'file':f'part{i}'})],stdout=open(f'.tmp/part{i}.log','w'),stderr=subprocess.STDOUT) for i,p in enumerate(parts)]
for i,p in enumerate(P):
    try: r=p.wait(timeout=max(1,280-(time.time()-t)))
    except subprocess.TimeoutExpired: p.kill(); r='timeout'
    print(i,r,round(time.time()-t,1),open(f'.tmp/part{i}.log').read()[-500:])
C=8; m=Image.new('RGB',(240*C,325*((len(L)+C-1)//C)))
for i,p in enumerate(parts):
    im=Image.open(f'.tmp/part{i}.jpg')
    for j in range(len(p)): k=i+j*N; m.paste(im.crop((j*240,0,j*240+240,325)),((k%C)*240,k//C*325))
m.save(out,quality=90)
