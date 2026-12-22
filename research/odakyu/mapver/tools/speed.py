"""1 コマの描画時間を、条件ごとに測る。python tools/speed.py <秒> <条件の URL…>"""
import sys,time
from render import *
x=float(sys.argv[1]);c=Chrome(1920,1080);u=serve()
try:
    for q in sys.argv[2:]:
        c.open(u+"?"+q+"&t="+str(x-.1));c.shot(x,"jpeg");t=time.time()
        for i in range(3):d=c.shot(x+(i+1)/30,"jpeg")
        print(x,q,"1コマ",round((time.time()-t)/3,2),"秒",flush=True);(OUT/f"stills/{q.replace('&','_')}_{x:.0f}.jpg").write_bytes(d)
finally:c.close()
