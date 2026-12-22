"""Comparable silhouette widths. Compute intersections before rounding to pixels."""
from gallery import *
from fit import mask
import cv2
cv2.setNumThreads(1)
def groups(x,gap):
    return [g for g in np.split(x,np.where(np.diff(x)>gap)[0]+1) if len(g)>2]
@lru_cache(3)
def source(angle):
    a=mask(cv2.imread(str(SRC/f'mike_{angle:03}.png')))
    y,x=np.where(a)
    return a,y.max(),np.ptp(y)/188
def intervals(angle,z):
    m,b,s=source(angle)
    q=groups(np.flatnonzero(m[round(b-s*z)]),3)
    return [(x[0]/s,x[-1]/s) for x in q]
def surface(rig):
    dg=bpy.context.evaluated_depsgraph_get()
    meshes=[]
    for src in rig.children:
        if src.hide_render:continue
        o=src.evaluated_get(dg)
        if o.type=='CURVES':
            p=np.empty(len(o.data.points)*3,'f')
            o.data.position_data.foreach_get('vector',p)
            hair=p.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3]
        if o.type!='MESH':continue
        p=np.empty(len(o.data.vertices)*3,'f')
        o.data.vertices.foreach_get('co',p)
        mat=np.array(o.matrix_world)
        v=(p.reshape(-1,3)@mat[:3,:3].T+mat[:3,3])
        o.data.calc_loop_triangles()
        f=np.empty(len(o.data.loop_triangles)*3,'i')
        o.data.loop_triangles.foreach_get('vertices',f)
        meshes.append(v[f.reshape(-1,3)])
    tri=np.vstack(meshes)
    lo=tri[:,:,2].min()
    tri[:,:,2]-=lo
    tri*=188/(hair[:,2].max()-lo)
    return tri
def sections(tri,z,axis=0):
    a=tri[(tri[:,:,2].min(1)<=z)&(tri[:,:,2].max(1)>z)]
    b=np.roll(a,-1,axis=1)
    u=(z-a[:,:,2])/(b[:,:,2]-a[:,:,2]+1e-12)
    x=a[:,:,axis]+u*(b[:,:,axis]-a[:,:,axis])
    x[(u<0)|(u>1)]=np.nan
    pairs=np.c_[np.nanmin(x,1),np.nanmax(x,1)]
    out=[]
    for lo,hi in sorted(pairs.tolist()):
        if not np.isfinite(lo):continue
        if out and lo<=out[-1][1]+.12:out[-1][1]=max(out[-1][1],hi)
        else:out.append([lo,hi])
    return [p for p in out if p[1]-p[0]>.4]
def width(groups,key):
    a=np.ptp(np.array(groups),axis=1)
    if key=='arm':
        if len(a)!=3:raise ValueError(groups)
        return .5*(a[0]+a[-1])
    if key=='leg':return .5*(a[0]+a[-1])
    return a[len(a)//2]
def compare(t):
    rows=[]
    for angle in [0,180,90]:
        samples=[('上腕',130,'arm'),('前腕',118,'arm'),('胸幅',132,'body'),('太もも',79,'leg')] if angle!=90 else [('胸の厚み',142,'body')]
        for k,z,key in samples:
            a=width(intervals(angle,z),key)
            b=width(sections(t,z,int(angle==90)),key)
            row=f'|{angle}°|{k}|{z}|{a:.2f}|{b:.2f}|{100*(b/a-1):+.2f}%|'
            rows.append(row);print(row)
    return '\n'.join(rows)
def measure():
    reset();r=load('mike',False);t=surface(r)
    for z in (161,154,150,147,142,137,135,133,132,131,130,128,126,124,120,118,116,112,107,88,79,69):
        q=sections(t,z)
        print(z,' '.join('%.1f:%.1f'%(a,b) for a,b in q),np.round(sections(t,z,1),1).tolist())
    return compare(t)
if __name__=='__main__':
    (OUT/'girth.md').write_text('# Mike の設定画との水平断面比較\n\n衣装込みの全高を188 cmに正規化。腕と太ももは左右平均。詳しい条件は [報告書](REPORT.md) を参照。\n\n|角度|部位|高さ cm|設定画 cm|今回 cm|差|\n|---|---|---:|---:|---:|---:|\n'+measure()+'\n')
