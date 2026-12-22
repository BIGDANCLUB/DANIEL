"""Studio for the production checks. Load the actual packed collections."""
from studio import *
from pose import *
from PIL import Image,ImageDraw,ImageFont
def load(name,light=True):
    with bpy.data.libraries.load(str(OUT/(name+'.blend')),link=False) as (src,dst):
        dst.collections=[name]
    c=dst.collections[0]
    bpy.context.scene.collection.children.link(c)
    r=next(o for o in c.objects if o.type=='ARMATURE')
    lite(r,light)
    bpy.context.view_layer.update()
    return r

def ground(rig,height=.002):
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    low=100
    for ob in rig.children:
        if ob.type!='MESH' or ob.hide_render:continue
        o=ob.evaluated_get(deps)
        m=np.array(o.matrix_world)
        p=np.empty(len(o.data.vertices)*3,'f')
        o.data.vertices.foreach_get('co',p)
        if len(p):low=min(low,(p.reshape(-1,3)@m[2,:3]).min()+m[2,3])
    rig.location.z+=height-low
    bpy.context.view_layer.update()
def expression(rig,**amounts):
    blocks=part(rig,'Skin').data.shape_keys.key_blocks
    for k in list(blocks)[1:]:k.value=amounts.get(k.name,0)
    bpy.context.view_layer.update()

def floor():
    return geo('Sweep',np.array([[-1,-1,0],[1,-1,0],[1,1,0],[-1,1,0]])*750,[(0,1,2,3)],mat('Stone','d1d0d1',.88),bind=None)

def tile(items,cols,path,w,h):
    canvas=Image.new('RGB',(cols*w,math.ceil(len(items)/cols)*h),(156,157,161))
    d=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',round(w*.045))
    for j,(f,tag) in enumerate(items):
        p=(j%cols*w,j//cols*h)
        canvas.paste(Image.open(f).convert('RGB').resize((w,h),Image.Resampling.LANCZOS),p)
        if tag:
            q=p[0]+14,p[1]+10
            d.text(q,tag,font=font,fill=(246,245,244),stroke_width=1,stroke_fill=(83,79,75))
    canvas.save(path,quality=95,subsampling=0)
