"""Compare hand-recorded strokes to actual simplified mesh boundary segments.
Run from hair/ with nice -n 10 python3 -B measure.py [short revision label].
"""
import os,sys
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import csv,hashlib,time
import cv2
import numpy as np
from curves import vec,screen,parse,arc,depth
import lines as L
import sheets as model

cv2.setNumThreads(1)
HERE=Path(__file__).resolve().parent
OUT=HERE/'out'
# origin, size (original pixels), analysis magnification
PLATES={'F':(121,0,390,470,4),'T':(177,0,211,431,5),
        'S':(656,0,224,438,5),'B':(1150,0,204,431,5)}
def dense(line,spacing):
    s=arc(line)
    q=np.arange(0,s[-1]+spacing*.1,spacing)
    return np.stack([np.interp(q,s,column) for column in line.T],1)
def actual_outline(view,to_local,shape):
    # All faces, including free strands. Use the external contour of the union
    # so a valley cannot masquerade as a silhouette measurement.
    mask=np.zeros(shape,np.uint8)
    for m in model.PARTS.values():
        p=to_local(screen(m.p.reshape(-1,3),view))
        f=m.faces()
        for tri in p[f[:,[0,1,2,0,2,3]].reshape(-1,3)]:
            cv2.fillConvexPoly(mask,tri,255)
    contours,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    edge=np.zeros_like(mask)
    cv2.drawContours(edge,contours,-1,255,1)
    return edge
def valley_lines(view):
    # Give a shared line to just one panel. Keep the matching drawing/view
    # for every valley; error is measured against that edge alone.
    used=set()
    for v,raw,curve,name in model.STROKES:
        if v!=view or raw in used:continue
        used.add(raw)
        pts=parse(raw)
        if view=='S' and len(pts[0])==3:
            pts=[(w,9+(h-9)*L.CAM['B'][2]/L.CAM['S'][2]) for x,h,w in pts if len((x,h,w))==3]
        orig=vec([p[:2] for p in pts])
        yield orig,screen(curve,v),name
def measure(view,write):
    x,y,w,h,s=PLATES[view]
    k=L.CAM[view][2]
    def coord(p):
        return np.rint((p-vec([x,y])+.5)*s-.5).astype(np.int32)
    ref=cv2.imread(str(HERE/'../ref'/('orig_faces.png' if view=='F' else 'orig_turnaround.png')))
    panel=cv2.resize(ref[y:y+h,x:x+w],(w*s,h*s),interpolation=cv2.INTER_CUBIC)
    panel=cv2.addWeighted(panel,.48,np.full_like(panel,246),.52,0)
    blue=(253,103,12)
    red=(40,48,248)
    def draw(p,col,width):
        cv2.polylines(panel,[coord(p)],False,col,width,cv2.LINE_AA)
    edge=actual_outline(view,coord,panel.shape[:2])
    dist=cv2.distanceTransform(255-edge,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)
    contour=[]
    for stroke in L.OUTLINE[view]:
        q=vec(parse(stroke))
        draw(q,blue,5)
        u,v=coord(dense(q,.42/k)).T
        contour.extend(dist[v,u]*k/s)
    grooves=[]
    detail={}
    for q,p,name in valley_lines(view):
        a=dense(q,.48/k)
        b=dense(p,.21/k)
        # Nearest point on the corresponding projected mesh edge. Block
        # distance queries to bound memory on long locks.
        d=np.concatenate([np.sqrt(((r[:,None,:]-b)**2).sum(-1).min(1)) for r in np.array_split(a,len(a)//64+1)])*k
        grooves.extend(d)
        detail.setdefault(name,[]).append(round(float(np.mean(d)),2))
        draw(q,blue,4)
        low,high=q[:,1].min(),q[:,1].max()
        draw(b[(b[:,1]>=low)&(b[:,1]<=high)],red,2)
    panel[cv2.dilate(edge,np.ones((2,2),np.uint8))>0]=red
    v1=float(np.mean(contour))
    v2=float(np.mean(grooves)) if grooves else None
    if write:
        label={'F':'Front  /  face','T':'Front  /  length','S':'Profile','B':'Back'}[view]
        cap=np.full((91,panel.shape[1],3),250,np.uint8)
        cv2.putText(cap,label,(23,36),cv2.FONT_HERSHEY_SIMPLEX,1.03,(60,42,27),2,cv2.LINE_AA)
        score='Outline %.2f mm'%v1+('    Valleys %.2f mm'%v2 if grooves else '')
        cv2.putText(cap,score,(23,73),cv2.FONT_HERSHEY_SIMPLEX,.86,(100,73,54),2,cv2.LINE_AA)
        for i,(txt,col) in enumerate([('INK',blue),('MESH',red)]):
            cv2.putText(cap,txt,(cap.shape[1]-258+i*109,54),cv2.FONT_HERSHEY_SIMPLEX,.91,col,2,cv2.LINE_AA)
        panel=np.vstack([cap,panel])
        cv2.imwrite(str(OUT/('overlay_'+view+'.jpg')),panel,[cv2.IMWRITE_JPEG_QUALITY,96])
    return v1,v2,detail,panel
def run(tag='',write=True):
    start=time.monotonic()
    model.make()
    result={}
    images=[]
    for view in PLATES:
        a,b,d,panel=measure(view,write)
        result[view+'_edge']=round(a,3)
        if b is not None:result[view+'_valley']=round(b,3)
        if d:print(view,sorted(d.items(),key=lambda v:max(v[1]),reverse=True)[:6])
        images.append(cv2.resize(panel,(int(990*panel.shape[1]/panel.shape[0]),990),interpolation=cv2.INTER_AREA))
    result['edge_mean']=round(float(np.mean([v for k,v in result.items() if k.endswith('_edge')])),3)
    result['valley_mean']=round(float(np.mean([v for k,v in result.items() if k.endswith('_valley')])),3)
    result['quads']=sum(p.counts for p in model.PARTS.values())
    result['parts']=len(model.PARTS)
    result['max_fit']=round(model.Fair.maximum,4)
    result['mesh']=hashlib.sha256(b''.join(p.p.tobytes() for p in model.PARTS.values())).hexdigest()[:10]
    print(result,round(time.monotonic()-start,2),'s')
    if write:
        cv2.imwrite(str(OUT/'overlay.jpg'),np.hstack(images),[cv2.IMWRITE_JPEG_QUALITY,95])
    if tag:
        path=OUT/'iterations.csv'
        with path.open('a',newline='') as f:
            w=csv.writer(f)
            if f.tell()==0:w.writerow(['revision',*result])
            w.writerow([tag,*result.values()])
    return result
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else '')
