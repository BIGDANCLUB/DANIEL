"""Turntables. Rasterize the evaluated mesh at every frame; relight from
visibility-tested samples taken in the soft-box studio by Cycles."""
from gallery import *
import subprocess,ctypes as ct
import cv2
cv2.setNumThreads(1)
from bake import raster

def geometry(root):
    dg=bpy.context.evaluated_depsgraph_get()
    verts=[];tris=[];offset=0
    for src in root.children:
        if src.hide_render:continue
        o=src.evaluated_get(dg)
        me=o.data
        if o.type=='CURVES':
            p=np.empty(len(me.points)*3,'f')
            me.position_data.foreach_get('vector',p)
            ids=np.array([c.first_point_index for c in me.curves])
            ns=np.diff(np.r_[ids,len(me.points)])
            # Conservatively rasterize the hair bundles. Pigment and highlights
            # come from the same Cycles curves used by the still cameras.
            for count in np.unique(ns):
                idx=ids[ns==count][::2,None]+np.arange(count)
                q=p.reshape(-1,3)[idx].astype(float)
                t=norm(np.gradient(q,axis=1))
                u=norm(np.cross(t,[1,0,0]))
                b=np.cross(t,u)
                a=np.linspace(0,2*pi,4,endpoint=False)[:,None]
                r=.00086*(1-.81*smooth((np.linspace(0,1,count)-.65)/.37))
                v=q[:,:,None,:]+(np.cos(a)*u[:,:,None,:]+np.sin(a)*b[:,:,None,:])*r[None,:,None,None]
                f=grids(count,4)[:,[0,1,2,2,3,0]].reshape(-1,3)
                f=(f[None,:,:]+np.arange(len(q))[:,None,None]*count*4).reshape(-1,3)
                verts.append(v.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3])
                tris.append(f+offset);offset+=v.size//3
        if o.type!='MESH':continue
        p=np.empty(len(me.vertices)*3,'f')
        me.vertices.foreach_get('co',p)
        m=np.array(o.matrix_world)
        verts.append(p.reshape(-1,3)@m[:3,:3].T+m[:3,3])
        me.calc_loop_triangles()
        f=np.empty(len(me.loop_triangles)*3,'i')
        me.loop_triangles.foreach_get('vertices',f)
        tris.append(f.reshape(-1,3)+offset)
        offset+=len(p)//3
    return np.vstack(verts).astype('f'),np.vstack(tris).astype('i')

def setup(name):
    s=reset();r=load(name)
    cam=studio()
    h=HEIGHT[name]/100
    span=2.19 if name=='mike' else 1.96
    y=-.04
    z=(h+.029)/2
    ground(r)
    return s,r,cam,span,y,z

def render_keys(name,start,stop,step=15):
    s,r,cam,span,y,z=setup(name)
    s.render.film_transparent=True
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    s.render.image_settings.compression=10
    s.render.use_persistent_data=True
    for i in range(start,stop,step):
        view(cam,z,span,i*1.5,y)
        render(TMP/f'{name}_key{i}.png',720,1280,4)

def frame(v,faces,span,angle,w,h):
    a=radians(angle)
    m=np.array([[cos(a),-sin(a),0],[0,0,-1],[sin(a),cos(a),0]],'f')
    p=(v@m.T)*(h/span)
    p[:,:2]+=[w/2-.5,h/2-.5]
    return raster(w,h,p,faces,True)
