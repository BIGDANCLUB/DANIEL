"""シークや地区再ロード前後の画素差を、同一時刻の実キャプチャで調べる。"""
from review_tokaido import *
import base64
def check():
    ts=[float(x) for x in sys.argv[1:]] or [180,229.417,240,720]
    refs={};trace=[];points=set()
    for j in range(2):
        with browser() as c:
            for k in range(4):
                seq=ts if (j*4+k)%2==0 else ts[::-1]
                for s in ([139,271,18] if k%2==0 else [505,1100,335]):
                    c.eval(f'renderAt({s})')
                for t in seq:
                    png=c.shot(t,'png')
                    code=hashlib.sha256(png).hexdigest()
                    a=cv2.imdecode(np.frombuffer(png,'B'),cv2.IMREAD_COLOR)
                    if t not in refs:cv2.imwrite(str(DEST/f'pixel_{t:.5f}.png'),a)
                    ref=refs.setdefault(t,a)
                    d=cv2.absdiff(ref,a)
                    coords=np.column_stack(np.where(d.max(2)>0))
                    hits=[(int(x),int(y),ref[y,x].tolist(),a[y,x].tolist()) for y,x in coords[:10]]
                    if hits:
                        points.update((x,y) for x,y,_,_ in hits)
                        print('差',j,k,t,code[:8],len(coords),int(d.max()),hits[:3],flush=True)
                    trace.append(dict(run=j,trial=k,t=t,code=code,pixels=len(coords),maximum=int(d.max()),samples=hits))
    save('pixels.json',trace)
    print('試行',len(trace),'差分位置',len(points),'コード',[(t,sorted({r['code'][:8] for r in trace if r['t']==t})) for t in ts])
if __name__=='__main__':check()
