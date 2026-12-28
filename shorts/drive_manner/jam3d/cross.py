"""DM-018. Build the static street with bpy. Run with python cross.py."""
import os
import sys
import json
import struct
import tempfile
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO, BytesIO
from collections import defaultdict

HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE.parent/'oneway3d'))
import bpy
import geometry
from geometry import palette, photo, pic, original, cv2, noise
from mesh import (S, V, X,Y,Z, Random, np, mat, surface, add, box, cyl, sheet, panel, node, pose, beam, tube,
                  pi, sin, cos, tau, rx, ry, rz, lathe, ell, torus, rgb, unit, flatten, export, occlusion)
from plants import branch_atlas, tree, hedge
from pavement import cover, drains
from street import pole, vending
import bicycle
from neighborhood import ac
import blocks
from PIL import Image, ImageDraw, ImageFont

out=HERE/'out'
out.mkdir(exist_ok=True)
rng=Random(1823)
U=rng.uniform
placements=defaultdict(list)
def tag(x,z):
    return 'Near_' if -30<=x<=75 and abs(z)<30 else 'Far_'

def place(key,x,y,z,yaw=0,s=1):
    placements[key].append((x,y,z,yaw,s))

def build_scene(samples):
    """Create mesh data and linked objects in Blender. Keep the same PBR/UV writer as DM005."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.threads_mode='FIXED'
    scene.render.threads=2
    # Pack related untextured metal finishes into a single draw call.
    batches=defaultdict(list)
    for (key,m),chunks in S.objects.items():
        if m in ('Metal','Grate','Zinc','Iron','Rail','Ivory','Pole','Black','Trim','White','Rubber','Caution','Brushed','Tread','Frame','Bronze','Reflector'):
            tint=V(S.materials[m]['pbrMetallicRoughness']['baseColorFactor'][:3])
            chunks=[(p,n,f,u,c*tint,u2) for p,n,f,u,c,u2 in chunks]
            m='Paint'
        batches[key,m].extend(chunks)
    S.objects.clear()
    parts=defaultdict(dict)
    for (key,m),chunks in batches.items():
        parts[key][m]=flatten(chunks)
        chunks.clear()
    if samples:
        bake={}
        for i,(key,parts_by_material) in enumerate(parts.items()):
            if key.startswith('Far_'):continue
            for m,group in parts_by_material.items():
                p,n,f,u,c,u2=group
                bake[key,m]=(p+np.array([0,100+i*60,0],"f") if key in placements else p,n,f,u,c,u2)
        occlusion(bake,samples)
    names={}
    for key,groups in parts.items():
        mesh=bpy.data.meshes.new(key)
        pts=[]; faces=[]; count=0; slots=[]
        for j,(m,(p,n,f,u,c,u2)) in enumerate(groups.items()):
            pts.append(p)
            faces.append(f+count)
            count+=len(p)
            slots.append(np.full(len(f),j,dtype='i'))
            mesh.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        # Y-up to Blender's Z-up right-handed space.
        xyz=np.concatenate(pts)[:,[0,2,1]]
        xyz[:,1]*=-1
        fs=np.concatenate(faces)
        mesh.vertices.add(count)
        mesh.vertices.foreach_set('co',xyz.ravel())
        mesh.loops.add(fs.size)
        mesh.loops.foreach_set('vertex_index',fs.ravel())
        mesh.polygons.add(len(fs))
        mesh.polygons.foreach_set('loop_start',np.arange(0,fs.size,3,dtype='i'))
        mesh.polygons.foreach_set('material_index',np.concatenate(slots))
        for name,channel,kind,prop in [('normal_dm',1,'FLOAT_VECTOR','vector'),('uv_dm',3,'FLOAT2','vector'),('color_dm',4,'FLOAT_VECTOR','vector'),('uv2_dm',5,'FLOAT2','vector')]:
            values=[a[channel] if a[channel] is not None else np.zeros_like(a[3]) for a in groups.values()]
            mesh.attributes.new(name,kind,'POINT').data.foreach_set(prop,np.concatenate(values).ravel())
        mesh.update(calc_edges=True)
        if mesh.validate(verbose=False):raise ValueError(key)
        for i,(x,y,z,yaw,s) in enumerate(placements.get(key,[(0,0,0,0,1)])):
            name=tag(x,z)+key+'_'+str(i) if key in placements else key
            ob=bpy.data.objects.new(name,mesh)
            scene.collection.objects.link(ob)
            ob.location=(x,-z,y)
            ob.rotation_euler.z=yaw
            ob.scale=(s,s,s)
            names.setdefault(key,[]).append(ob)
    bpy.context.view_layer.update()
    # Export each bpy mesh once, with vertex-aligned attributes and custom foliage normals.
    S.pivots.clear()
    S.parents.clear()
    for key,groups in parts.items():
        mesh=names[key][0].data
        pts=np.empty((len(mesh.vertices),3),'f')
        mesh.vertices.foreach_get('co',pts.ravel())
        pts[:,1]*=-1
        pts=pts[:,[0,2,1]]
        fs=np.empty((len(mesh.polygons),3),'i')
        mesh.loops.foreach_get('vertex_index',fs.ravel())
        def attr(name,size):
            a=np.empty((len(pts),size),'f')
            mesh.attributes[name].data.foreach_get('vector',a.ravel())
            return a
        norms=attr('normal_dm',3);colors=attr('color_dm',3)
        uv=attr('uv_dm',2);uv2=attr('uv2_dm',2)
        a=b=0
        for m,(p,n,f,u,c,u2) in groups.items():
            sl=slice(a,a+len(p))
            S.objects[key,m].append((pts[sl],norms[sl],fs[b:b+len(f)]-a,uv[sl],colors[sl],None if u2 is None else uv2[sl]))
            a+=len(p);b+=len(f)
        groups.clear()
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        path=Path(tmp)/'cross.glb'
        with redirect_stdout(StringIO()):export(path)
        data=path.read_bytes()
        end=20+int.from_bytes(data[12:16],'little')
        doc=json.loads(data[20:end])
        doc['asset']['generator']='DM-018 / Blender '+bpy.app.version_string+' + town3d'
        nodes=[]
        for d in doc['nodes']:
            key=d['name']
            for ob in names[key]:
                x,z,y=ob.location
                q=ob.rotation_euler.to_quaternion()
                nodes.append(dict(name=ob.name,mesh=d['mesh'],translation=[x,y,-z],rotation=[q.x,q.z,-q.y,q.w],scale=list(ob.scale)))
            doc['meshes'][d['mesh']]['name']=names[key][0].name
        doc['nodes']=nodes
        doc['scenes'][0]['nodes']=list(range(len(nodes)))
        tris=[sum(doc['accessors'][p['indices']]['count']//3 for p in m['primitives']) for m in doc['meshes']]
        total=sum(tris[d['mesh']] for d in nodes)
        j=json.dumps(doc,separators=(',',':')).encode()
        j+=b' '*(-len(j)%4)
        size=20+len(j)+len(data)-end
        print(len(nodes),'objects',len(tris),'meshes',len(doc['materials']),'materials',sum(tris),'unique triangles',total,'triangles',size,'bytes')
        print(sorted([(t,k,len(names[k])) for t,k in zip(tris,names)],reverse=True)[:24])
        assert total<=1800000 and size<=60000000 and len(doc['materials'])<=60
        assert all(d['name'].startswith(('Near_','Far_')) for d in nodes)
        with path.open('wb') as fp:
            fp.write(struct.pack('<4sIIII',b'glTF',2,size,len(j),0x4E4F534A))
            fp.write(j);fp.write(data[end:])
        path.replace(out/'cross.glb')

def materials():
    palette()
    photo('Brick','brick_wall_09',2.77,'fff9ee',.48,1024)
    branch_atlas()
    blocks.storefronts()
    mat('Glass','b9d4dd',.12,.46,alpha=.21,both=True)
    mat('Bulb','ffedd1',.32,em='ffeaad')
    for i,m in enumerate(['Vending','Cash']+['Drink'+str(i) for i in range(7)]):
        mat(m,['f8ecd8','386049','9a7656','ff9a60','eec774','83b652','7db9d9','f1f0ee','dbd77a'][i])
    # A continuous aggregate field. Tyre paths and repairs are positioned in world metres.
    g=np.random.default_rng(180)
    w=4096
    def grain(tex,n):
        a=original(tex,size=n).mean(2,dtype='f')
        return np.tile(a-a.mean(),(w//n,w//n))
    asphalt=83+grain('clean_asphalt',1024)*.94+grain('asphalt_04',2048)*.43+grain('asphalt_02',512)*.32
    for k,l,v in [(6,7,2.5),(82,101,2.4),(434,740,3.)]:
        asphalt+=noise(g,w,w,k,l)*v
    for i in range(90):
        p=np.cumsum(g.normal([U(-3,3),U(-4,4)],3,(rng.randrange(6,73),2)),axis=0)+g.random(2)*w
        cv2.polylines(asphalt,[np.int32(p)],False,U(28,60),rng.choice([1,2]))
    pic('Aggregate',asphalt[:,:,None]*np.array([.986,1.,1.032],'f'),92)
    arm=original('clean_asphalt','arm').copy()
    arm[:,:,2]=0
    mat('Asphalt',diff='Aggregate',nor=pic('Chippings',original('clean_asphalt','nor_gl',2048)),arm=pic('Roughness',arm),second=True,strength=.77,ao=0,cast=False,rough=.96)
    n=1024
    wear=noise(g,n,n,2)*.71+noise(g,n,n,1)*.55+noise(g,n,n,22)*.4
    a=original('clean_asphalt').mean(2)
    paint=np.where(wear<-1.61,95+wear*8,202+wear*14+(a-a.mean())*.94)
    mat('Marking',diff=pic('Road paint',paint[:,:,None]*[1.02,1,.954]),nor='Chippings',strength=.41,rough=.8,tile=1.6,cast=False,ao=0)
    a=original('concrete_floor_01').mean(2)
    tile=(a-a.mean())[:,:,None]*.47+[181,172,157]
    for i in range(16):
        for j in range(9):
            x=j*128-64*(i%2);y=i*64
            tile[y:y+63,max(0,x):x+127]+=g.normal(0,8)+g.normal(0,4,3)
            cv2.rectangle(tile,(x,y),(x+127,y+63),(94,89,79),1)
            cv2.line(tile,(x+1,y+1),(x+126,y+1),(211,204,185))
    mat('Sidewalk',diff=pic('Running bond',tile,95),nor='Cement normal',strength=.29,rough=.88,tile=2.88)
    grass=noise(g,n,n,1)*11+noise(g,n,n,5)*6+noise(g,n,n,67)*8
    mat('Grass',diff=pic('Turf',grass[:,:,None]+[106,133,60]),rough=.92,tile=5)
    mat('Soil',diff=pic('Loam',grass[:,:,None]*1.42+[85,60,39]),nor='Chippings',rough=1,tile=.91)
    shop_signs()

def shop_signs():
    for i,(label,bg,fg) in enumerate([('珈琲と焼菓子','244341','ffdea6'),('洋菓子店','f0debb','79341d'),('手打ちそば','462f27','fff4dc'),('クリーニング','204c72','fcf8e4'),('花と緑の店','ece6d6','37604b'),('中華食堂','932c21','fff0c2')]):
        im=Image.new('RGB',(1024,128),'#'+bg)
        draw=ImageDraw.Draw(im)
        font=ImageFont.truetype('/usr/share/fonts/opentype/noto/Noto'+('Serif' if i in [0,2,4] else 'Sans')+'CJK-Bold.ttc',89,index=0)
        for j,c in enumerate(label):
            draw.text((512+(j-(len(label)-1)/2)*113,60),c,font=font,anchor='mm',fill='#'+fg)
        for x in [20,878]:
            for y in [58,68]:draw.line((x,y,x+125,y),'#'+fg,2)
        pic('Marks'+str(i),im,96)

# Surface profiles taper to the level junction table at each mouth.
def height(x,z):
    fade=np.clip((abs(x)-7.4)/4,0,1)*np.where(z>0,np.clip((abs(x-46)-5)/4,0,1),1)
    return -.022*np.maximum(0,(abs(z)-5.9)/1.4)**2*fade

def crossfall(x,z,axis):
    width=2.35 if axis else 4
    return -.016*np.clip((abs(x-axis)/width-.7)/.30,0,1)**2*np.clip((abs(z)-10.7)/4,0,1)

def pavement(x,z,axis=None):
    along,across=(x,z) if axis is None else (z,x-axis)
    y=height(x,z) if axis is None else crossfall(x,z,axis)
    fade=(np.clip((abs(x)-4)/10,0,1) if axis is None else np.clip((abs(z)-7.3)/5,0,1))
    col=.958+.056*np.cos(.42*x+.92*z)+.039*np.sin(.23*x-.31*z)
    lanes=[-5.25,-1.75,1.75,5.25] if axis is None else ([0] if axis else [-1.75,1.75])
    for j,lane in enumerate(lanes):
        drift=.049*np.sin(.45*along+j*3)+.032*np.cos(.167*along)
        a=across-lane+drift
        col-=fade*.075*np.exp(-(a/.53)**2)
        for side in [-1,1]:
            b=a+side*.713
            col-=fade*(.225+.064*np.sin(along*.258+j))*np.exp(-(b/.305)**2)
    if axis is None:
        for s in [-1,1]:
            col-=np.exp(-((x-12*s)/3.4)**2)*(z*s>0)*.09
    surface('Asphalt',np.stack([x,y,z],2),np.stack([.89*x+.46*z,.89*z-.46*x],2)/23.5,
            uv2=np.stack([x,z],2)/2.76,c=col[:,:,None]*[1,.999,.991])

def stripe(x,z,w,d,axis=None,c=1):
    a,b=np.meshgrid(np.linspace(x-w/2,x+w/2,2 if w<1 else max(4,int(w/2)+1)),
                    np.linspace(z+d/2,z-d/2,2 if d<1 else max(4,int(d/2)+1)))
    y=height(a,b) if axis is None else crossfall(a,b,axis)
    surface('Marking',np.stack([a,y+.004,b],2),np.stack([a,b],2)/1.6,c=c)

def arrow(x,z,yaw):
    with pose((x,.004,z),ry(yaw)):
        a=V([[-.098,0,-2.21],[-.098,0,.42],[-.345,0,.15],[0,0,2.21],[.345,0,.15],[.098,0,.42],[.098,0,-2.21]])
        add('Marking',a,Y,[[0,1,5],[0,5,6],[1,2,3],[1,3,5],[3,4,5]],a[:,[0,2]]/1.6)

def road():
    with node('Far_Base'):
        box('Cement',0,-.19,0,780,.26,620,c=.53)
    for a,b in [(-245,-30),(-30,75),(75,253)]:
        with node(tag((a+b)/2,0)+'Road'+str(a)):
            step=1 if a==-30 else 3
            x,z=np.meshgrid(np.linspace(a,b,round((b-a)/step)+1),np.linspace(7.3,-7.3,85))
            pavement(x,z)
    for axis in (0,46):
        for s in ([1] if axis else [-1,1]):
            for a,b in [(7.3,30),(30,174)]:
                w=5.3 if axis else 7.5
                with node(tag(axis,a*s)+'Crossroad'+str((axis,s,a))):
                    x,z=np.meshgrid(np.linspace(axis-w,axis+w,65),np.linspace(max(a*s,b*s),min(a*s,b*s),24 if a<30 else 50))
                    pavement(x,z,axis)
    with node('Near_RoadPaint'):
        for s in [-1,1]:
            stripe(11*s,3.65*s,.42,6.7)
            stripe(-1.9*s,11.6*s,3.4,.42,0)
            for j in range(-8,9):stripe(s*8.4,j*.832,3,.432)
            for j in range(-4,5):stripe(j*.843,s*9.4,.442,2.6,0)
            for j in [16.5,35.5,65,99,141]:
                for lane in [1.75,5.25]:arrow(j*s,lane*s,-s*pi/2)
            for j in [17,40,76]:arrow(-1.75*s,j*s,pi if s==1 else 0)
            for d in [-1,1]:
                stripe(s*116,.135*d,209.5,.13,c='ffbf4f')
                stripe(3.52*d,s*79,.123,134,0)
                for a,b in ([(11.4,40.85),(51.15,209)] if d==s==1 else [(11.4,209)]):
                    stripe(s*(a+b)/2,d*6.79,b-a,.14)
            stripe(0,79*s,.15,134,0)
            for j in range(14,212,8):
                for d in [-1,1]:stripe(j*s,3.5*d,4,.15)
        stripe(46,7.75,3.64,.38,46)
        for z in (14,26,46):arrow(46,z,pi)
    with node('Manhole'):cover(0,0)
    with node('Grating'):drains(0,0)
    for x,z in [(-6.21,4.53),(.82,15.98),(-1.13,-13.8),(10.63,-1.02),(21.3,2.9),(41.24,5.44),(46.63,11.42),(-24.2,-6.04),(57.52,-2.58),(72,6.2),(4.24,-3.33),(-.73,36.3),(33,-4.78)]:
        place('Manhole',x,0,z,U(0,pi))
    with node('Near_Repairs'):
        for x,z,w,d in [(18.55,-4.51,3.17,1.41),(-3.6,-1.3,1.21,1.6),(41.14,5.26,2.36,1.76),(29,1.18,.65,3.55),(-14.9,4.56,1.33,1.53),(55,-2.52,3.5,1.15),(46.37,15.3,1.4,3.32),(1.2,22,1.4,2.36)]:
            p=V([[-w/2,0,d/2],[w/2,0,d/2],[w/2,0,-d/2],[-w/2,0,-d/2]])
            p+=np.random.default_rng(round(100+x)).uniform(-.06,.06,p.shape)*[1,0,1]+[x,.0017,z]
            add('Asphalt',p,Y,[[0,1,2],[0,2,3]],p[:,[0,2]]/18,c=U(.55,.76),uv2=p[:,[0,2]]/2.1)
            tube('Tar',np.vstack([p,p[:1]])-[0,.007,0],.010,5)
        for _ in range(33):
            x=U(-31,74);z=U(-5,5)
            a=U(-pi,pi)
            for k in range(rng.randint(6,17)):
                b=a+U(-.72,.72)
                x1=x+.17*cos(b);z1=z+.17*sin(b)
                if abs(z1)>5.8:break
                sheet('Tar',((x+x1)/2,.0023,(z+z1)/2),V([x1-x,0,z1-z])*1.04,V([sin(b),0,-cos(b)])*U(.007,.024))
                x,z=x1,z1

def paving(x,y,z,rev=False):
    surface('Sidewalk',np.stack([x,y,z],2),np.stack([x,z],2)/2.88,rev=rev)

def walk(lo,hi,edge,sign,vertical=False):
    # Long straight borders. First axis follows street, second runs inwards.
    main=not vertical
    def level(u):
        t=10.7 if main else 12
        if vertical and abs(edge)>20:return np.full_like(u,.13)
        return .031+.099*np.clip((abs(u)-t+.7)/1.34,0,1)
    def pos(a,b,h):
        return np.stack([a,h,b] if main else [b,h,a],-1)
    rev=(sign>0)==main
    n=round(hi-lo)
    a=np.linspace(lo,hi,n+1)
    # The alley corner is smaller. Crop just the last row of paving at each tangent.
    u,v=np.meshgrid(a,[.19,.6,1.6,2.42,3.4] if main else [.19,.6,1.6,2.8,4.3])
    if main and sign>0:
        v[-1]=np.minimum(3.4,2.5+np.maximum(0,abs(a-46)-4.85))
    h=level(u)+(.13-level(u))*np.clip((v-.6)/2.2,0,1)
    p=pos(u,edge+sign*v,h)
    paving(p[:,:,0],p[:,:,1],p[:,:,2],rev)
    a=u[0]
    def row(t,y):return pos(a,np.full_like(a,edge+sign*t),a*0+y)
    curb=level(a)
    rows=[row(-.25,.005),row(0,.005),row(0,curb-.018),row(.021,curb+.002),row(.19,curb+.002),row(.19,curb)]
    for i in range(len(rows)-1):
        surface('Cement',rows[i:i+2],rev=rev,c=[.61,.75,.93,1,.72][i])
    for i,t in enumerate(a[1:-1]):
        if not -72<t<118:continue
        if i%10==4:
            x,_,z=pos(t,edge-sign*.127,0)
            place('Grating',x,.005,z,pi/2 if main else 0)
        else:
            sheet('Grate',pos(t,edge-sign*.127,.006),X*(.009 if main else .218),-Z*(.218 if main else .009))
        if level(t)>.129:
            sheet('Grate',pos(t,edge+sign*.106,.1335),X*(.008 if main else .16),-Z*(.16 if main else .008),c=.9)

def corner(cx,cz,s,t,r,low):
    a=np.linspace(0,pi/2,37)
    y=.031 if low else .13
    def row(q,h):return np.stack([cx-s*(r-q)*np.sin(a),a*0+h,cz-t*(r-q)*np.cos(a)],1)
    rows=[row(-.25,.005),row(0,.005),row(0,y-.018),row(.021,y+.002),row(.19,y+.002),row(.19,y)]
    for i in range(len(rows)-1):
        surface('Cement',rows[i:i+2],rev=s*t<0,c=[.61,.75,.93,1,.72][i])
    p=np.vstack([rows[-1],[cx,.13,cz]])
    f=np.array([[i,i+1,len(a)] for i in range(len(a)-1)])
    add('Sidewalk',p,Y,f if s*t>0 else f[:,::-1],p[:,[0,2]]/2.88)
    for i in range(3,36,5):
        tube('Grate',[rows[j][i]+Y*.001 for j in (3,4)],.004,4)
    # The two strips meet at the square behind the fan.

def footways():
    for t in (-1,1):
        for s in (-1,1):
            with node('Near_Walk'+str((s,t))):
                walk(*sorted([7.4*s,(41.15 if t==s==1 else (75 if s==1 else -30))]),7.3*t,t)
                walk(*sorted([10.7*t,30*t]),4*s,s,True)
                corner(7.4*s,10.7*t,s,t,3.4,True)
            with node('Far_Walk'+str((s,t))):
                walk(*sorted([75 if s==1 else -30,224*s]),7.3*t,t)
                walk(*sorted([30*t,160*t]),4*s,s,True)
    with node('Near_Alley'):
        walk(50.85,75,7.3,1)
        for s in (-1,1):
            walk(9.8,30,46+s*2.35,s,True)
            corner(46+s*4.85,9.8,s,1,2.5,False)
    with node('Far_Alley'):
        for s in (-1,1):walk(30,154,46+s*2.35,s,True)
    with node('Near_Sockets'):
        for x,z in [(-10.2,8.03),(10.2,-8.03),(5,10.2),(-5,-10.2)]:
            cyl('Cement',x,.066,z,.313,.11,32,c=.84)
    with node('Tactile'):
        box('Paint',0,.005,0,.294,.012,.294,c='c8892c')
        for v in [-.102,-.034,.034,.102]:
            for u in [-.102,-.034,.034,.102]:
                cyl('Paint',u,.012,v,.017,.008,6,c='ffce58')
    with node('Guidance'):
        for i in range(4):
            box('Paint',.3*i-.45,.004,0,.296,.011,.3,c='d39735')
            for j in [-.105,-.035,.035,.105]:box('Paint',.3*i-.45,.011,j,.271,.006,.031,c='f8c458')
    for t in [-1,1]:
        for s in [-1,1]:
            for j in range(8):
                x=7.55+j*.30
                place('Tactile',x*s,.031,t*7.78)
            for j in range(6):
                z=9.29+j*.3
                x=4.455+max(0,10.7-z)**2*.165
                if s==t and 9.92<z<10.54: x=4.425
                place('Tactile',s*x,.042 if z<10.7 else .031,t*z)
            for k in range(70):
                x=(11.9+k*1.2)*s
                if t>0 and 40<x<52:continue
                place('Guidance',x,.13,t*9.85)
            for k in range(22):place('Guidance',s*6.27,.13,t*(13.6+1.2*k),pi/2)

def bloom(kind,color):
    from plants import blade
    h=[.42,.33,.49,.43,.52][kind]*U(.93,1.1)
    tip=V([U(-.069,.069),h,U(-.048,.048)])
    axis=V([Y*-.014,tip*.28-X*.023,tip*.74+Z*.022,tip])
    tube('Stem',axis,[.005,.004,.0032,.0026],6,c=U(.62,1.15))
    for j in range(12):
        u=j*.063+.031
        p=V([np.interp(u,[0,.28,.74,1],v) for v in axis.T])
        l=U(.11,.17)*(1-u*.81)
        blade(p,j*2.4,l,U(.012,.032)*(1-.54*u),l*U(.72,1.57),l*U(.6,1.15),rgb(rng.choice(['578939','488234','699832','405f21','729435']))*(.67+u))
    n=[9,16,7,12,6][kind]
    with pose(tip,rx(U(-.56,.58))@rz(U(-.46,.4))):
        if kind==4:
            tube('Stem',[Y*-.01,Y*.115],.002,5)
            for i in range(35):
                with pose(Y*i*.0032,ry(2.40*i)@rz(.28+.02*i)):
                    ell('Petal',.014,0,0,.015,.008,.009,6,3,c=rgb(color)*U(.72,1.18))
            return
        for j in range(n):
            with pose(r=ry(tau*j/n+U(-.06,.06))@rz(U(-.15,.15))):
                u,v=np.meshgrid(np.linspace(-1,1,5),[0,.23,.61,.88,1])
                rad=[.077,.065,.068,.081][kind]*U(.93,1.08)
                x=.009+rad*(v-v**4*(.1*u**2+.025*np.cos(6*u)))
                z=u*rad*(.072+np.sin(v*2.79)**.64)*[.4,.197,.56,.31][kind]
                y=rad*(v*[.39,.16,.28,.33][kind]+v*v*[.11,-.14,.32,-.39][kind]+.088*u*u*v+.043*np.sin(j+u*6)*v)
                tint=(.43+.64*np.sqrt(v)+.15*np.cos(u*4+j))[:,:,None]*rgb(color)+v[:,:,None]**4*[.085,.053,.043]
                surface('Petal',np.stack([x,y,z],2),c=tint)
        ell('Petal',0,.006,0,.019,.013,.019,12,5,c=['ef9b0e','ec9d0d','482317','6a3510'][kind])
        for i in range(23):
            a=2.4*i;r=.018*(i/23)**.5
            ell('Petal',r*cos(a),.019-.008*(r/.018)**2,r*sin(a),.0029,.0036,.0029,4,2,c=rng.choice(['ffc637','ffdd62','ffa31d']) if kind<2 or i>16 else '8e4d16')

def garden():
    colors=['fa4379','fff6db','ed3224','ffad09','7956cc','f99ed5','ffdb3b','fd6440','ff8127','a57bfa']
    for i,color in enumerate(colors):
        with node('Flower'+str(i)):bloom(i%5,color)
    with node('Near_Garden',(18.6,.13,8.75)):
        box('Block',0,.19,0,5.33,.375,1.23,c='a77a60')
        box('Soil',0,.363,0,5.15,.043,1.06)
        for s in [-1,1]:
            for j in range(18):
                box('Cement',(j-8.5)*.3,.385,s*.586,.296,.08,.128,.008,c=rng.choice(['f5ccb1','e9be94','e7b289']))
            for j in range(4):box('Cement',s*2.636,.385,(j-1.5)*.26,.128,.08,.256,.008,c='f2c797')
            for k in range(4):
                for j in range(21+k%2):
                    box('Plaster',(j-10-.5*(k%2))*.242,.046+k*.087,s*.619,.237,.082,.025,c=rng.choice(['bb6746','c58460','ca8655','ab5a39','b97855']),off=(U(0,1),U(0,1)))
        for j in range(120):
            ell('Cement',U(-2.55,2.55),.387,U(-.52,.52),U(.009,.03),.012,.014,5,2,c='ad8c68')
    for i in range(28):
        for j in range(6):
            x=16.16+i*.178+.078*(j%2)+U(-.046,.046)
            z=8.31+.175*j+U(-.048,.048)
            k=rng.choice(([1,6,3,5],[2,7,8,1],[0,5,3,6],[4,9,0,2])[(i//5+j//3)%4])
            place('Flower'+str(k),x,.51,z,U(0,tau),U(.64,.96)+.055*j)
    with node('Planting'):
        box('Soil',0,.033,0,2.06,.08,1.1)
        for s in [-1,1]:
            box('Cement',0,.065,s*.59,2.26,.14,.09,c=.83)
            box('Cement',s*1.08,.065,0,.093,.14,1.1)
            hedge(s*.73,.056,0,.38,.74,.49,103+s)
    for i,(broad,seed) in enumerate([(.98,562),(.47,155),(1.24,793),(.76,83),(.98,41),(.63,677)]):
        with node('Tree'+str(i)):tree(0,0,0,5.75,seed,broad,i>=4)
    for x in [-121,-106,-92,-80,-68,-52,-39,-28,-15,24,36,54,67,79,95,108,128,138,154,165]:
        place('Planting',x,.13,8.57)
        place('Tree'+str(rng.randrange(4 if abs(x)<80 else 6)),x,.2,8.57,U(0,tau),U(.88,1.17))
    with node('Hedge'):hedge(0,0,0,3.14,.64,.83,167)
    with node('Verge'):
        for i in range(130):
            x=U(-1.58,1.58);z=U(-.115,.115)
            for k in range(3):
                p=V([x,0,z])
                d=V([U(-.05,.05),U(.058,.16),U(-.065,.065)])
                add('Leaf',[p-X*.008,p+X*.008,p+d],Y,[[0,1,2]],c=rng.choice(['657f26','899f3a','acb840']))
    for lo,hi in [(-52,-8.3),(8.3,131)]:
        for j in range(round((hi-lo)/3.2)):
            x=lo+j*3.2+1.6
            if j%7!=2:place('Hedge',x,.13,-11.54,pi*(j%2))
            if -36<x<86:place('Verge',x,.13,-10.96,pi*(j%2))
        for j in range(3):
            for x in np.arange(lo+3,hi-1,6.7):
                k=rng.randrange(4) if j==0 else rng.randrange(4,6)
                place('Tree'+str(k),x+U(-1.7,1.7),.125,-13.7-8.7*j+U(-1,1),U(0,tau),U(.64,.776))
        with node(tag((lo+hi)/2,-15)+'Park'+str(lo)):
            x,z=np.meshgrid(np.linspace(lo,hi,round(hi-lo)),np.linspace(-10.7,-34.6,25))
            c=.82+.13*np.sin(.52*x+z*.94)+.122*np.cos(.8*x+z*.19)
            surface('Grass',np.stack([x,x*0+.13,z],2),np.stack([x,z],2)/4.52,c=c[:,:,None]*[1.,1.,1.])
            for y,d in [(-17.85,2.3),(-26.5,1.6)]:
                box('Cement',(lo+hi)/2,.115,y,hi-lo,.05,d,c='f4e1bc')
            for a in np.arange(lo+8,hi-1,22.4):
                box('Cement',a,.112,-22.65,1.8,.048,23.9,c='eee0c8')

def roof(w,d,h,k):
    # Service runs, access ladder, ventilation stacks and a tank on a steel cradle.
    with pose((0,h+.106,0)):
        for j in range(2):
            a=-w*.38+j*.19
            tube('Zinc',[(a,0,-1.96),(a,.18,-2.32),(a,.18,-d*.64),(.14*w,.18,-d*.64)],.065,8)
            for z in [-2.64,-3.93,-5.12]:box('Cement',a,.06,z,.29,.12,.15)
        for j in range(3):
            a=-w*.28+j*.53
            cyl('Zinc',a,.39,-d+.91,.091,.84,10)
            cyl('Metal',a,.82,-d+.91,.16,.13,10,c='9fa2a0')
        if k%3:
            panel('Iron',.22*w,.87,-d*.66+1.532,.91,1.73)
            panel('Metal',.22*w,.85,-d*.66+1.544,.84,1.68,c='929389')
            box('Iron',w*.22,1.76,-d*.66+1.72,1.1,.08,.48)
            for i in [-1,1]:
                cyl('Zinc',w*.22+.91+.22*i,1.23,-d*.66+1.685,.028,2.48,8)
            for j in range(8):box('Zinc',w*.22+.91,.21+.29*j,-d*.66+1.685,.47,.034,.03)
        if k%2==0:
            with pose((-w*.209,0,-d*.53)):
                for s in [-1,1]:
                    for t in [-1,1]:box('Iron',.64*s,.35,.64*t,.069,.7,.069)
                    beam('Grate',(-.64,0,s*.64),(.64,.68,s*.64),.041)
                box('Grate',0,.68,0,1.68,.105,1.68)
                cyl('Ivory',0,1.49,0,.74,1.51,24)
                for y in [.76,1.48,2.21]:cyl('Zinc',0,y,0,.76,.069,24)
                cyl('Grate',0,2.28,0,.28,.09,18)
                tube('Zinc',[(.42,2.23,0),(.42,2.46,0),(.91,2.46,0),(.91,0,0)],.041,8)
        else:
            for j in range(3):
                with pose((-w*.23,.43,-3.19-j*1.58),rx(-.31)):
                    box('Grate',0,0,0,w*.352,.054,1.39)
                    for n in range(5):
                        box('Tint',w*.069*(n-2),.035,0,w*.067,.02,1.355,c='5680ad')
                for t in [-1,1]:box('Zinc',-w*.23+w*.142*t,.28,-3.56-j*1.58,.064,.56,.061)

def retail(w,d,f,k):
    blocks.shop(w,d,f,k,True)
    roof(w,d,3.8+3.01*f,k)
    if k%3==2:
        for j in range(f):
            y=4.43+3.01*j
            for u in range(3):
                x=w*(u-1)/3
                box('Cement',x,y-.13,.78,w/3-.012,.15,.92)
                box('Metal',x,y+.34,1.158,w/3-.021,.94,.115,c=rng.choice(['e0dcca','bfc4bb','c9b8a7']))
                for dy in [.86,1.02]:box('Iron',x,y+dy,1.15,w/3-.009,.047,.047)
                for t in [-1,1]:
                    box('Zinc',x+t*w*.153,y+.93,1.15,.032,.22,.033)
                    box('Plaster',x+t*w*.163,y+1.18,.715,.049,2.36,1.04,c='c5c3b9')
                if u==1 or j%2:ac(x,y+.13,.704)
                else:hedge(x,.81+y,1.11,1.25,.085,.25,k+u+j)
    for s in [-1,1]:
        with pose((s*(w/2+.014),0,-1.59),ry(s*pi/2)):
            for i in range(2):
                a=i*.229
                tube('Zinc',[(a,.1,.073),(a,3.28,.073),(a+.12,3.6,.073),(a+.12,3.8+f*3,.073)],.053,7)
            for j in range(f+1):box('Iron',.218,1.54+3*j,.058,.47,.061,.117)
            for j in range(3):
                box('Ivory',-.473,1.01+j*.27,.102,.34,.246,.22)
                box('Grate',-.473,1.02+j*.27,.226,.18,.087,.05)
        for j in range(f):
            if k%3!=2:
                for x in [s*w*.21]:
                    box('Glass',x,5.12+j*3.01,.249,w*.372,1.41,.012)

def background():
    # One detailed storey in the atlas for distant elevations.
    a=np.full((384,768,3),209,np.uint8)
    for j in range(3):
        x=29+256*j
        cv2.rectangle(a,(x,75),(x+195,265),(61,65,68),-1)
        for n in range(2):
            u=x+7+n*94
            for i in range(170):
                q=U(.97,1.03)*(1-i*.0028)
                a[i+82,u:u+89]=V(rng.choice([[89,121,141],[111,132,144]]))*q
            a[82:252,u:u+14]=[172,172,163]
            if j==1:a[82:161:2,u:u+89]=[194,193,184]
        a[264:272,x-8:x+202]=[241,237,221]
    a[-18:]=[128,126,121];a[-8:]=[227,223,216]
    mat('Distant',diff=pic('Distant windows',a),rough=.58)
    for k in range(15):
        w,d,h=11.1,10.1,3.03*(2+(k*7)%6)
        with node('Block'+str(k)):
            skin=rgb(blocks.plasters[k%7])
            for s in [-1,1]:
                for x,z,yaw,b in [(0,s*d/2,(1-s)*pi/2,w),(s*w/2,0,s*pi/2,d)]:
                    with pose((x,0,z),ry(yaw)):
                        panel('Distant',0,h/2,0,b,h,c=skin,uv=[[0,h/3.03],[2,h/3.03],[2,0],[0,0]])
            box('Cement',0,h,0,w+.22,.24,d+.22)
            box('Plaster',-2,h+.83,-1.3,3.7,1.64,3.4,c=skin)
            box('Grate',-2,h+1.69,-1.3,3.81,.12,3.5)
            for j in range(3):box('Ivory',1.1+j*1.32,h+.46,-2.7,1,.71,.88)
            if k%3==1:
                for j in range(round(h/3.03)):
                    box('Plaster',0,.59+3.03*j,5.71,w,1.17,.13,c=skin)
                    box('Cement',0,.1+3.03*j,5.37,w,.2,.78)
                for x in [-5.48,0,5.48]:box('Plaster',x,h/2,5.38,.14,h,.75,c=skin)
    for t in [-1,1]:
        for j in range(14):
            z=t*(16.6+11.3*j)
            for s in [-1,1]:
                for i in range(18):
                    x=s*(14.28+11.99*i)
                    if t>0 and ((j==0 and -80<x<130) or (i in [2,3] and s>0 and j<12)):continue
                    if t<0 and j<2 and -51<x<138:continue
                    if j>5 and i>8 and j%2==1:continue
                    place('Block'+str(rng.randrange(15)),x,.1,z+U(-.29,.29),pi if t==1 else 0,U(.94,1.022))
    for x,z,yaw in [(0,-169,0),(0,169,pi),(46,167,pi),(239,0,-pi/2),(-232,0,pi/2)]:
        for i in [-1,0,1]:place('Block'+str(3+i),x+12*i*cos(yaw),0,z-12*i*sin(yaw),yaw)

def district():
    # Block infill below the kerb slabs. It ends short of the roadways.
    with node('Far_Foundations'):
        for a,b,t in [(-227,-7.4,-1),(7.4,225,-1),(-227,-7.4,1),(7.4,41.5,1),(50.5,225,1)]:
            box('Cement',(a+b)/2,.022,t*85.49,b-a,.198,149.62,c=.855)
    background()
    for a,b,keys in [(-78,-7.95,[4,7,1,6,8,3,2]),(7.95,41.52,[1,6,5]),(50.52,125,[4,8,3,0,7,5,10])]:
        step=(b-a)/len(keys)
        for i,k in enumerate(keys):
            x=a+step*(i+.5)
            with node(tag(x,12)+'Arcade'+str(round(x)),(x,.121,12.31+U(-.12,.27)),ry(pi)):
                w=step-.44
                d=U(8.16,9.45)
                f=[2,1,5,3,2,3,2,4,6,3,1][k]
                if -39<x<78:retail(w,d,f,k)
                else:blocks.shop(w,d,f,k,False)
    for s in (-1,1):
        for i in range(11):
            z=27.24+11.3*i
            x=46+s*5.11
            with node(tag(x,z)+'Lane'+str((s,i)),(x,.121,z),ry(-s*pi/2)):
                if i<3:
                    blocks.shop(10.65,8.1,i%2+1,(i+3*s)%11,False)
                    for k in range(2):ac(-3.6+k*1.17,.363,.47)
                else:
                    place('Block'+str(i%3),x+s*4.7,.12,z,-s*pi/2,.91)
                box('Block',3,.54,1.87,4.84,1.08,.18,step=1.)
                box('Cement',3,1.098,1.87,4.9,.065,.24)
                hedge(3,0,1.51,4,.41,1.36,i+220)


def furniture():
    with node('Bench'):
        for x in [-.71,.71]:
            for z in [-.176,.176]:
                cyl('Zinc',x,.033,z,.072,.067,10)
            tube('Iron',[(x,0,.185),(x,.372,.16),(x,.364,-.176),(x,0,-.18)],.03)
            tube('Iron',[(x,.364,-.176),(x,.89,-.299)],.031)
            tube('Iron',[(x,.439,.136),(x,.615,.11),(x,.615,-.23)],.022)
        for j in range(5):box('OakDark',0,.411,j*.091-.165,1.81,.068,.082,.006,c=U(.85,1))
        for j in range(3):
            with pose((0,.573+j*.124,-.184-.03*j),rx(-.226)):
                box('OakDark',0,0,0,1.81,.11,.054,.006)
                for x in [-.71,.71]:box('Zinc',x,0,.029,.018,.018,.006)
    with node('Guard'):
        for x in [-1.187,1.187]:
            cyl('Cement',x,.035,0,.083,.073,10)
            cyl('Grate',x,.397,0,.047,.794,10)
            cyl('Metal',x,.796,0,.054,.051,10,c='485257')
            cyl('Caution',x,.709,0,.048,.043,10)
        for y in [.228,.48,.773]:tube('Grate',[(-1.18,y,0),(1.18,y,0)],.029,8,c=.86)
        for x in [-.698,0,.698]:
            box('Zinc',x,.35,0,.024,.26,.024)
            box('Paint',x,.602,.03,.103,.045,.018,c='efb43f')
    with node('Bollard'):
        cyl('Cement',0,.048,0,.123,.1,14)
        lathe('Grate',0,0,0,[(.092,0),(.081,.238),(.064,.726),(.085,.751),(.083,.802),(.05,.83),(0,.84)],14)
        cyl('Paint',0,.697,0,.068,.053,14,c='f5bc50')
    with node('Streetlamp'):
        lathe('Iron',0,0,0,[(.178,0),(.173,.122),(.119,.16),(.105,.55),(.09,.65),(.065,6.55),(0,6.57)],12)
        for i in [-1,1]:
            for j in [-1,1]:cyl('Zinc',i*.098,.11,.098*j,.021,.072,6)
        for h in [.65,1.19,6.2,6.53]:cyl('Zinc',0,h,0,.102 if h<2 else .077,.052,12)
        tube('Grate',[(0,6.41,0),(0,6.74,.22),(0,6.97,.623),(0,7.051,1.58)],.055,9)
        tube('Grate',[(0,5.99,0),(0,6.99,.91)],.032,8)
        box('Grate',0,7.081,1.91,.433,.132,1.11,.052)
        box('Ivory',0,7.008,2.05,.345,.052,.75,.02)
        box('Lamp',0,6.982,2.08,.288,.024,.625,.008)
    with node('StopPost'):
        cyl('Cement',0,.086,0,.233,.18,18)
        cyl('Rail',0,1.36,0,.048,2.64,12)
        for y in [.2,.26,1.83,1.96,2.08]:cyl('Paint',0,y,0,.051,.036,12,c='1a6373')
        with pose((0,2.45,0),rx(pi/2)):
            cyl('Paint',0,0,0,.376,.101,42,c='115861')
            cyl('Rail',0,.054,0,.331,.012,42)
        box('Paint',0,2.48,.071,.342,.326,.031,.015,c='115861')
        box('Rail',0,2.526,.093,.288,.132,.016)
        for x in [-.115,.115]:
            box('Paint',x,2.308,.075,.062,.094,.034,c='115861')
            box('Rail',x,2.385,.093,.046,.046,.013)
        box('Grate',0,1.324,.071,.512,.864,.092)
        panel('Rail',0,1.324,.121,.473,.825)
        for i in range(16):
            box('Paint',0,1.705-.048*i,.126,.43,.01 if i%7 else .038,.005,c='2d646a' if i%7 else 'cc633c')
        for i in range(5):box('Zinc',-.18+.082*i,1.293,.127,.007,.711,.004)
    with node('Shelter'):
        for x in [-2.11,2.11]:
            box('Zinc',x,1.235,-.589,.103,2.47,.103)
            beam('Zinc',(x,1.93,-.589),(x,2.551,.32),.061)
        with pose((0,2.513,0),rx(-.079)):
            box('Grate',0,0,0,4.63,.093,1.83)
            box('Metal',0,.069,0,4.68,.068,1.88,c='306166')
            for j in range(6):box('Zinc',-.4*5+j*.8,-.059,0,.054,.074,1.82)
        for y in [.52,2.22]:box('Zinc',0,y,-.596,4.19,.05,.05)
        panel('Glass',0,1.362,-.594,4.119,1.7)
        box('Paint',0,1.13,-.585,4.16,.082,.02,c='427a77')
    with node('Recycle'):
        for x in [-.85,.85]:
            for z in [-.373,.373]:box('Grate',x,.58,z,.051,1.16,.05)
        for j in range(3):
            x=(j-1)*.59
            box('Paint',x,.438,0,.53,.83,.657,.034,c=['678882','8296a4','abb89b'][j])
            box('Grate',x,.86,0,.55,.073,.681,.023)
            panel('Rail',x,.655,.335,.32,.146)
            box('Black',x,.77,.341,.191,.038,.028)
        for y in [.13,.934]:box('Zinc',0,y,.392,1.81,.05,.047)
        for i in range(23):box('Metal',-.816+i*.074,.521,.392,.009,.82,.009,c='899e9d')
        box('Zinc',0,1.177,0,1.924,.069,1.046)
    with node('Drinks'):vending(0,0)
    with node('Cycle'):
        bicycle.mat=lambda m,*a,**kw:None if m in S.materials else mat(m,*a,**kw)
        bicycle.cycle()
        tube('Brushed',[(.064,.324,-.51),(.207,.011,-.6),(.24,.011,-.6)],.013)
    for key,m in list(S.objects):
        if key in ('Crank','Front','Back'):
            S.objects['Cycle',m].extend(S.objects.pop((key,m)))
    for x in [-80,-47,-21,13.5,32,58.7,85,110,144]:
        place('Streetlamp',x,.13,8.04,pi)
    for s in [-1,1]:
        for z in [18,41,68,91]:place('Streetlamp',s*4.67,.13,s*z,-s*pi/2)
        for j in range(23):
            x=(13.17+j*2.61)*s
            if j%6!=3:place('Guard',x,.13,-7.72)
        for j in range(16):
            if j%4!=3:place('Guard',s*4.48,.13,14.12+j*2.61,pi/2)
        for x in [11.7,14.88,22.15,27.56,39.68,52.02,62.4]:place('Bollard',s*x,.13,7.92)
    for x in [-31,-25,-18.2,27,29.6,38.36,56.63,61,63.65,70,73,76,84,89,92,104]:
        place('Guard',x,.13,7.73)
    for x in [-39,-24.6,-11.8,11.7,26,43.6,57.11,68.32,89.4,103]:
        place('Bench',x,.13,-10.22)
    place('Shelter',-34,.13,8.77,pi)
    place('Bench',-34,.13,8.89,pi)
    place('StopPost',-31.46,.13,8.64,-pi*.65)
    place('Shelter',49,.13,-9.02)
    place('Bench',49,.13,-9.07)
    place('StopPost',46.34,.13,-8.63,.7)
    for x,z,a in [(9.42,11.62,pi),(42.1,14.41,pi/2),(50.08,19.42,-pi/2),(-13.56,11.63,pi),(72,11.53,pi)]:
        place('Drinks',x,.121,z,a)
    for x,z,a in [(-17.7,10.84,1.63),(22.34,10.82,1.18),(31.93,8.96,1.34),(42.1,17.52,.21),(41.39,17.39,.24),(-12.19,-9.24,1.92),(53.31,10.94,1.6),(55.28,10.97,1.42)]:
        place('Cycle',x,.13 if z<10.7 else .121,z,a)
    for x,z,a in [(49.97,14.12,-pi/2),(-7.18,16,pi/2),(7.14,18,-pi/2),(-27.7,-10.02,0)]:
        place('Recycle',x,.13,z,a)

def electric():
    with node('Transformer'):pole(0,0,True)
    with node('Utility'):pole(0,0,False)
    def wire(a,b,r,drop):
        t=np.linspace(0,1,15)[:,None]
        tube('Black',V(a)*(1-t)+V(b)*t-Y*(4*drop*t*(1-t)),r,5,c=.78,caps=False)
    def run(pts,angle):
        for j,(x,z) in enumerate(pts):
            place('Utility' if j%3==1 else 'Transformer',x,.13,z,angle)
            with node(tag(x,z)+'Wires'+str((x,z))):
                if j:
                    px,pz=pts[j-1]
                    for y,d,r in [(11.54,-1.136,.013),(11.54,0,.012),(11.54,1.136,.013),(9.73,-.815,.016),(9.73,.815,.015),(7.66,0,.025),(6.8,-.427,.016),(6.8,.427,.017),(5.74,.17,.025)]:
                        offset=ry(angle)@Z*d
                        wire(V([px,y,pz])+offset,V([x,y,z])+offset,r,.39+y/42)
                if angle==pi and -73<x<113:
                    for k in range(2):
                        wire((x,6.83+k*.09,z),(x+1.44,4.42+k*.1,12.69),.011,.53)
    run([(x,9.28) for x in [-141,-121,-96,-74,-50,-27,-11.36,12.18,30.54,51.13,73.92,97,120,143,163]],pi)
    run([(5.49,z) for z in [14.14,34.2,55.14,75.26,96.17,116]],-pi/2)
    run([(43.29,z) for z in [12.45,31.91,52.73,71.66,92.06,113]],-pi/2)

def signs():
    def post(h):
        cyl('Cement',0,.095,0,.124,.184,14)
        cyl('Rail',0,h*.5+.11,0,.04,h+.211,14)
        for y in [-.139,.139]:box('Zinc',0,h+y,.045,.372,.028,.036)
    with node('NoParking'):
        post(2.5)
        with pose((0,2.5,.074),rx(pi/2)):
            for y,r,c in [(0,.323,'a9adad'),(.012,.316,'eeeeec'),(.018,.307,'c01b27'),(.023,.25,'095398')]:
                cyl('Paint',0,y,0,r,.013,48,c=c)
            with pose(r=ry(-pi/4)):box('Paint',0,.031,0,.547,.008,.064,c='cc1a27')
    for x,z,a in [(-22.1,7.86,1.32),(22.62,8.39,1.43),(57.64,7.94,1.44),(19.61,-7.91,-1.63),(-17.22,-7.91,-1.65),(5.09,16.86,2.9)]:
        place('NoParking',x,.13,z,a)
    with node('Near_AlleyMirror',(42.78,.13,9.43),ry(.36)):
        cyl('Paint',0,1.65,0,.068,3.3,12,c='e06b22')
        for i in [-1,1]:
            with pose((.44*i,3.21,0),ry(.56*i)@rx(pi/2-.21)):
                cyl('Paint',0,0,0,.407,.107,44,c='e36114')
                ell('Nickel',0,.052,0,.38,.063,.38,36,12)
                box('Grate',-.19*i,-.103,0,.51,.091,.08)
    with node('Near_AlleyStop',(48.98,.13,10.87)):
        post(2.51)
        for r,y,c in [(.463,.069,'969793'),(.456,.074,'ffffff'),(.42,.079,'c21b20')]:
            p=[[r*sin(t),2.51-r*cos(t),y] for t in [0,tau/3,2*tau/3]]
            add('Paint',p,Z,[[0,1,2] if y>.07 else [2,1,0]],c=c)
        im=Image.new('RGB',(384,128),'#c21b20')
        ImageDraw.Draw(im).text((192,60),'止まれ',anchor='mm',font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',110),fill='white')
        mat('StopSign',diff=pic('Stop sign',im))
        panel('StopSign',0,2.571,.082,.414,.138)

if __name__=='__main__':
    for fn in [materials,road,footways,garden,district,furniture,electric,signs]:
        print(fn.__name__,flush=True)
        fn()
    build_scene(12)
