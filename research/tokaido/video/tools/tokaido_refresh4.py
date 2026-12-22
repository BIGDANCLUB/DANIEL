"""描画中の変更に対応して、指定枚数までを独立した --still で撮り直す。"""
from tokaido_cuts import *
from tokaido_gallery4 import make
def refresh(n):
    status=read('capture.json')
    assert status['complete']>=status['start']
    times=status['times'][:n]
    t0=time.time()
    subprocess.run([sys.executable,'-X','utf8',str(ROOT/'tools/render.py'),'--still',*map(str,times)],stdout=subprocess.DEVNULL,check=True)
    status.setdefault('updates',[]).append(dict(start=t0,times=times))
    save('capture.json',status)
    sys.argv.append('sheets')
    stills3(read('shots.json'),'all')
    make()
if __name__=='__main__':
    refresh(int(sys.argv[1]))
