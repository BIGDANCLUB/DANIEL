"""DM-022. Geometry in metres, Y up. Blender pipeline adapted from hoso3d/build.py."""

import os, sys, json, struct
from pathlib import Path

sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent
os.chdir(here)
for folder in (".tmp", "out"):
    Path(folder).mkdir(exist_ok=True)
for k in ("HOME", "TMP", "TEMP", "TMPDIR", "XDG_CACHE_HOME"):
    os.environ[k] = str(here / ".tmp")
os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", OMP_THREAD_LIMIT="1")
import bpy
sys.path.insert(0,str(here.parent/'hoso3d'))
from common import (S,V,X,Y,Z,np,pi,tau,sin,cos,Random,rx,ry,rz,pose,node,
    mat,box,beam,panel,surface,lathe,ell,cyl,torus,tube,disc,ring,pot,ink,
    basics,photo,font,flatten,occlusion,Image,ImageDraw,rgb)
from mesh import sheet,quad,add
TMP=here/".tmp"


def axes(p):
    return np.asarray(p)[..., [0, 2, 1]] * [1, -1, 1]


def scene(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups = {k: flatten(chunks) for k, chunks in S.objects.items()}
    S.objects.clear()
    count=sum(len(b[2]) for b in groups.values())
    print(count,"triangles",flush=True)
    assert count<=500000
    # A shorter occlusion radius keeps the food highlights clean.
    for food in (True,False):
        batches={}
        for (o,m),(p,n,f,u,c,_) in groups.items():
            if (o in ("Ramen","EmptyBowl","Steam"))==food:
                batches[o,m]=(p*8 if food else p,n,f,u,c,None)
        if batches: occlusion(batches,40 if food else 20)
    palette = {k: bpy.data.materials.new(k) for k in S.materials}
    objects = {}
    for o in ["World", *S.pivots]:
        parts = [(m, b) for (obj, m), b in groups.items() if obj == o]
        mesh = None
        pivot = S.pivots.get(o, V([0, 0, 0]))
        if parts:
            mesh = bpy.data.meshes.new(o)
            pos, norm, faces, uv, col, slots = [], [], [], [], [], []
            offset = 0
            for j, (m, (p, n, f, u, c, _)) in enumerate(parts):
                mesh.materials.append(palette[m])
                pos.append(p - pivot)
                norm.append(n)
                faces.append(f + offset)
                offset += len(p)
                uv.append(u * [1, -1] + [0, 1])
                col.append(np.clip(c, 0, 1))
                slots.append(np.full(len(f), j, "i"))
            tris = np.concatenate(faces)
            mesh.from_pydata(axes(np.concatenate(pos)).tolist(), [], tris.tolist(), shade_flat=False)
            mesh.polygons.foreach_set("material_index", np.concatenate(slots))
            if any(S.bind[k] for k, b in parts):
                uvmap = mesh.uv_layers.new(name="UVMap")
                uvmap.data.foreach_set("uv", np.concatenate(uv)[tris].astype("f").ravel())
            colors = mesh.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
            rgba = np.ones((offset, 4), "f")
            rgba[:, :3] = np.concatenate(col)
            colors.data.foreach_set("color", rgba.ravel())
            mesh.update()
            mesh.normals_split_custom_set_from_vertices(axes(np.concatenate(norm)).tolist())
        ob = objects[o] = bpy.data.objects.new(o, mesh)
        bpy.context.collection.objects.link(ob)
        parent = S.parents.get(o)
        if parent:
            ob.parent = objects[parent]
        ob.location = axes(pivot - S.pivots.get(parent, 0))
    file = TMP / (name + ".glb")
    bpy.ops.export_scene.gltf(
        filepath=str(file),
        export_format="GLB",
        export_yup=True,
        export_animations=False,
        export_lights=False,
        export_cameras=False,
        export_vertex_color="ACTIVE",
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
    )
    package(file)


def package(path):
    """Keep Blender's accessors, transforms and hierarchy. Bind town3d PBR and pack vertex tints."""
    raw = path.read_bytes()
    end = 20 + int.from_bytes(raw[12:16], "little")
    doc = json.loads(raw[20:end])
    src = raw[end + 8 :]
    buf = bytearray()
    views, acc, tex, ext = [], [], {}, set()

    def append(b, **kw):
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(b), **kw))
        buf.extend(b)
        buf.extend(bytes(-len(buf) % 4))
        return len(views) - 1

    for i, material in enumerate(doc["materials"]):
        m = material["name"]
        doc["materials"][i] = S.materials[m]
        ext.update(S.materials[m].get("extensions", {}))
        for loc, key in S.bind[m]:
            if key not in tex:
                tex[key] = len(tex)
                b = S.maps[key]
                doc.setdefault("images", []).append(
                    dict(
                        name=key,
                        bufferView=append(b),
                        mimeType="image/png" if b.startswith(b"\x89PNG") else "image/jpeg",
                    )
                )
                doc.setdefault("textures", []).append(dict(source=tex[key]))
            loc["index"] = tex[key]
    if ext:
        doc["extensionsUsed"] = sorted(ext)
    linked = {}
    for mesh in doc["meshes"]:
        for prim in mesh["primitives"]:
            attrs = prim["attributes"]
            assert "COLOR_0" in attrs
            if not S.bind[doc["materials"][prim["material"]]["name"]]:
                attrs.pop("TEXCOORD_0", None)
            for obj, k in [(prim, "indices")] + [(attrs, k) for k in attrs]:
                index = obj[k]
                if index not in linked:
                    item = doc["accessors"][index].copy()
                    v = doc["bufferViews"][item["bufferView"]]
                    start = v.get("byteOffset", 0)
                    b = src[start : start + v["byteLength"]]
                    assert not item.get("byteOffset") and "byteStride" not in v
                    if k == "COLOR_0":
                        t = item["componentType"]
                        col = (
                            np.frombuffer(b, {5126: "<f4", 5123: "<u2", 5121: "u1"}[t])
                            / {5126: 1, 5123: 65535, 5121: 255}[t]
                        )
                        b = (col.clip(0, 1) * 255).round().astype("u1").tobytes()
                        item.update(componentType=5121, normalized=True)
                    item["bufferView"] = append(b, target=34963 if k == "indices" else 34962)
                    linked[index] = len(acc)
                    acc.append(item)
                obj[k] = linked[index]
    doc.update(accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(buf))])
    j = json.dumps(doc, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    size = 28 + len(j) + len(buf)
    print(path.name, size, "bytes", flush=True)
    assert size <= 30000000
    path.write_bytes(
        struct.pack("<4sIIII", b"glTF", 2, size, len(j), 0x4E4F534A)
        + j
        + struct.pack("<II", len(buf), 0x004E4942)
        + buf
    )
    path.replace(here / "out" / path.name)


wood='Wood'
dark='3d2924'
red='b82017'
cream='ffedc1'
rim='253339'
M='Enamel'
N='Nickel'
C='Stone'
rng=Random(22)
def materials():
    basics()
    for name,src,side,tile,rough in [
        ('Asphalt','clean_asphalt',1024,5,.86),('Lot','asphalt_02',768,5,.86),
        (C,'concrete_floor_01',512,2,.78),('Masonry','concrete_block_wall',512,2,.9),
        ('Roof','grey_roof_tiles',512,2.2,.7),('Floor','wooden_floor_02',768,3,.47),
        (wood,'oak_wood_planks',768,2.5,.47),('Bar','lacquered_cherry_wood',1024,2,.32),
        ('Lime','white_plaster_02',512,2,.8),('Brick','brick_wall_09',512,3,.7)]:
        photo(name,src,side,tile,rough)
    mat('Pane','bcdde0',.11,.23,alpha=.16,both=True)
    mat('Skyglass',rough=.23,metal=.33)
    mat('Lamp',em='ffd597',glow=2.0)
    mat('Silk',rough=.86,em='a81603')
    mat('China',rough=.19,coat=.38)
    mat('Broth',rough=.105,coat=.7,cr=.085)
    mat('Deli',rough=.39)
    mat('Seaweed',rough=.55,both=True)
    mat('Paint',rough=.79)
    signs()

def lettering(im,text,rect,col,weight="Black",outline=0):
    x,y,w,h=rect
    d=ImageDraw.Draw(im)
    f=font(100,weight)
    a,b,c,e=d.textbbox((0,0),text,font=f)
    f=font(max(1,round(100*min(w/(c-a),h/(e-b)))),weight)
    a,b,c,e=d.textbbox((0,0),text,font=f)
    d.text((x-(a+c)/2,y-(b+e)/2),text,font=f,fill='#'+col,stroke_width=outline,stroke_fill='#fff6ce')

def card(name,w,h,lines,bg='fff2cc',border='a82a14',**kw):
    im=Image.new('RGB',(w,h),'#'+bg)
    d=ImageDraw.Draw(im)
    if border:
        for a,t in [(9,6),(21,2)]:d.rectangle((a,a,w-a-1,h-a-1),None,'#'+border,t)
    for line,x,y,b,k,col in lines:
        lettering(im,line,(x*w,y*h,b*w,k*h),col)
    ink(name,im,**kw)

def signs():
    card('Hinata',2048,396,[('麺屋',.176,.5,.215,.58,red),('ひなた',.63,.5,.599,.76,dark)],'ffdda0',dark,em='6b512e')
    card('Lunch',896,580,[('ランチ',.5,.285,.67,.32,red),('11時〜14時',.5,.7,.89,.33,dark)])
    card('Price',896,560,[('ラーメン',.5,.29,.78,.32,dark),('1,000円',.5,.69,.85,.37,red)])
    for key,t,bg,fg in [('Open','営業中',red,cream),('Closed','準備中','172f40',cream)]:
        card(key,768,312,[(t,.5,.5,.83,.64,fg)],bg,fg)
    card('Ban',1024,700,[('右折での入店',.5,.26,.89,.28,'131b29'),('禁止',.5,.684,.72,.455,'dc0011')],'fffefd','da0012')
    card('Parking',320,320,[('P',.5,.5,.6,.68,'ffffff')],'164880','ffffff')
    card('Special',480,896,[('麺',.5,.26,.73,.38,dark),('屋',.5,.71,.73,.38,dark)],'ffe7b7',red)
    for i,(t,col) in enumerate([('青果','246b52'),('クリーニング','13688b'),('喫茶','82391a'),('生花','bd5063'),('米穀','434376')]):
        card('Shop'+str(i),768,164,[(t,.5,.5,.8,.68,'fff7db')],col,None)
    for i,t in enumerate('ひなた'):
        im=Image.new('RGB',(384,432),'#aa1814')
        d=ImageDraw.Draw(im)
        for y in [18,26,395,409]:d.line((0,y,384,y),'#f2b86e',3)
        lettering(im,t,(192,214,285,272),cream)
        ink('Cloth'+str(i),im)
    im=Image.new('RGB',(384,768),'#ea2a0d')
    for j,t in enumerate('らあめん'):
        lettering(im,t,(192,137+j*166,176,137),'211615',outline=5)
    ink('Lantern',im,em='aa431a')
    dial=Image.new('RGB',(768,768),'#fffae8')
    d=ImageDraw.Draw(dial)
    for i in range(60):
        a=tau*i/60
        def at(r):return (384+r*sin(a),384-r*cos(a))
        d.line([at(358),at(326 if i%5==0 else 341)],'#22221e',10 if i%5==0 else 4)
        if i%5==0: lettering(dial,str(i//5 or 12),(*at(267),127,73),'222321')
    ink('Dial',dial)
    # Japanese regulatory sign 312. White outer keyline, arrow under the red band.
    im=Image.new('RGB',(1200,1200),'white')
    d=ImageDraw.Draw(im)
    for r,col in [(580,'#dc0020'),(480,'white')]:
        d.ellipse((600-r,600-r,600+r,600+r),col)
    d.polygon([(360,938),(360,365),(687,365),(687,235),(990,437),(687,639),(687,509),(504,509),(504,938)],'#004da8')
    d.line((226,226,974,974),'#dc0020',100)
    ink('Cross312',im.resize((768,768),Image.Resampling.LANCZOS),ao=0)

def roundprint(name,r,z):
    ang=np.arange(65)*tau/64
    pts=np.column_stack((np.cos(ang),np.sin(ang)))
    add(name,np.column_stack((r*pts,np.full(len(pts),z))),Z,[(0,i,i+1) for i in range(1,63)],pts*[.5,-.5]+.5)

def board(name,x,y,z,w,h,color=dark,d=.06):
    box(M,x,y,z,w+.04,h+.04,d,.008,color)
    panel(name,x,y,z+d/2+.0015,w,h)

def traffic():
    with node('NoCrossing312',(.35,2.72,-3.43),ry(-pi/2+.12)):
        cyl('Powder coat',0,-1.18,-.107,.038,2.884,20,'eceee6')
        cyl(C,0,-2.55,-.107,.106,.15,16)
        for y in [-.137,.137]:
            box(N,0,y,-.054,.462,.036,.059)
            cyl(N,0,y,-.107,.045,.042)
        disc(N,0,0,-.014,.303,.03,n=64)
        roundprint('Cross312',.3,.002)
    with node('EntryBan',(-.12,0,6.04),ry(-2.24)):
        for x in [-.84,.84]:
            cyl('Powder coat',x,1.06,-.071,.046,2.12,12,'545963')
            cyl(C,x,.15,-.071,.12,.3,12)
        board('Ban',0,1.643,0,2.29,1.565,rim)
    with node('ParkingSign',(8.88,0,5.85),ry(2.66)):
        cyl(N,0,1.21,-.106,.051,2.42)
        cyl(C,0,.14,-.106,.125,.28)
        board('Parking',0,2.23,0,.78,.78,rim,.13)
        with pose((0,0,-.135),ry(pi)):panel('Parking',0,2.23,-.067,.78,.78)

def road():
    # One continuous asphalt surface. Flush across the drive, radiused corners at the lane.
    with node('MainRoad'):
        sheet('Asphalt',(0,0,0),320*X,-6*Z,(160,6))
        for i in range(-16,16):
            box('Paint',i*10+5,.0018,0,5,.004,.12,c='f0eee1')
        for s,lo,hi in [(-1,-10.05,-.75),(1,1.3,7.7)]:
            for a,b in [(-160,lo),(hi,160)]:
                box('Paint',(a+b)*.5,.0018,s*2.876,b-a,.004,.09,c='e5e5db')
                if s==1:
                    sidewalk(a,b,s)
        for x in range(-152,160,16):
            for s in [-1,1]:
                if abs(x-4*s)<7:continue
                box(N,x,.003,2.68*s,.47,.008,.248,c='555c59')
                for i in range(12):box(M,x-.204+i*.037,.008,2.68*s,.021,.004,.20,c='1d282d')
        for x in range(-140,150,29):
            cyl('Powder coat',x,.001,1.83,.306,.006,32,'424948')
            torus(M,x,.005,1.83,.27,.007,32,4,'24292a')
            for i in range(-4,5):
                box(M,x,.005,1.83+.055*i,2*(.062-(.055*i)**2)**.5,.004,.008,c='313937')
    with node('SideRoad'):
        sheet('Asphalt',(-5.4,0,-24),6*X,-42*Z,(6,25))
        for s in [-1,1]:
            a,b=(-160,-10.05) if s==-1 else (-.75,160)
            sidewalk(a,b,-1)
            # Corner centres +/-4.65, -4.65. Each radial band has continuous UVs.
            x=-5.4+s*4.65
            with pose((x,0,-4.65)):
                t=np.linspace(0,pi/2,13)
                for r1,r2,y,m in [(0,1.49,.11,C),(1.49,1.65,.128,C),(1.65,2.34,0,'Asphalt')]:
                    p=V([[[-s*r*sin(v),y,r*cos(v)] for v in t] for r in [r1,r2]])
                    if m=='Asphalt':
                        p[1]=p[0]*(1/np.maximum(np.sin(t),np.cos(t)))[:,None]
                    surface(m,p,uv=p[:,:,[0,2]]/S.tiles[m],rev=s<0,norm=Y)
                for r,y in [(1.49,.11),(1.65,-.02)]:
                    p=V([[[-s*r*sin(v),k,r*cos(v)] for v in t] for k in [y,.128]])
                    surface(C,p,rev=(s>0)==(r>1.5))
            box(C,x-s*.825,.045,-4.925,1.65,.13,.55)
            box(C,-5.4+s*3.825,.045,-25.1,1.65,.13,39.8)
            box(C,-5.4+s*3.08,.054,-24.825,.16,.148,40.35)
            box('Paint',-5.4+s*2.87,.002,-25,.089,.004,40,c='edece2')
    with node('ParkingLot'):
        sheet(C,(4.5,0,4.1),6.4*X,-2.2*Z,(8,3))
        sheet('Lot',(4.5,0,10.85),20.2*X,-11.3*Z,(28,16))
        for s in [-1,1]:
            x=4.5+s*6.55
            for j in range(4):
                box('Paint',x,.002,6.4+2.8*j,5.5,.005,.103,c='fffdf4')
            for j in range(3):
                z=7.8+2.8*j
                for offset in [-.78,.78]:
                    box(C,x+s*1.88,.052,z+offset,.17,.104,.62,.022)
                    box(M,x+s*1.88,.105,z+offset,.107,.006,.2,c='ffbf3b')
            box('Paint',4.5+s*9.3,.002,10.6,.098,.005,8.3,c='fffdf4')
            box('Masonry',4.5+s*10,.35,10.85,.2,.7,11.3)
            box(C,4.5+s*10,.74,10.85,.24,.08,11.3)
            box(C,4.5+s*6.65,.075,5.31,6.5,.15,.21)
        box(C,4.5,.061,15.73,11,.122,1.54,.016)
    box(C,0,-.19,0,365,.3,126,c='aaaba2')

def sidewalk(a,b,s):
    x=(a+b)/2
    box(C,x,.045,s*4.1,b-a,.13,2.2,step=3)
    box(C,x,.054,s*3.08,b-a,.148,.16)
    for i in range(int(a)+1,int(b),2):
        box(M,i,.129,s*3.08,.012,.003,.157,c='777876')
        box(M,i,.111,s*4.18,.009,.003,2.03,c='99978f')

def garden(x,z,size):
    # Branches bearing irregular bunches of foliage.
    with pose((x,0,z),scale=size):
        tube(wood,[(0,0,0),(.05,1,.035),(0,2,0)], [.11,.075,.045],7,'756151')
        for j in range(6):
            a=j*2.4
            p=V([.62*sin(a),1.75+.16*j,.62*cos(a)])
            beam(wood,(0,.94+j*.13,0),p,.065,c='684831')
            for k in range(3):
                q=p+[rng.uniform(-.36,.36),k*.41,rng.uniform(-.32,.32)]
                r=rng.uniform(.48,.83)
                ell('Leaf',*q,r,r*.93,r*.88,7,4,rng.choice(['517832','809838','729448','406537','94aa43']))

def building(x,z,w,facing,storey,kind):
    # Street frontage is local +Z. Base of all plots lines up with the pavement.
    with pose((x,0,z),ry(facing)):
        h=storey*2.94+.21
        shop=kind>=0
        tile=not shop and storey<=2
        wall=rng.choice(['Lime','Lime','Lime','Brick'])
        paint=rng.choice(['f2e5cc','cec4a9','a7bcc3','ebeee9','e1cfb5','bab3a6'])
        trim=rng.choice(['454849','463936','434e53','615e57'])
        box(C,0,.03,-6,w,.16,12)
        f=w-rng.uniform(1.3,2.05)
        box(wall,0,h/2+.1,-6.2,f,h,8.6,c=paint)
        box(C,0,.26,-6.17,f+.07,.36,8.62)
        if tile:
            slope=.34
            for s in [-1,1]:
                with pose((0,h+.76,-6.2+s*2.39),rx(s*slope)):
                    box('Roof',0,0,0,f+.85,.22,5.15,c=rng.choice(['626971','656d79','706e6b']) if s==1 else '686a71')
                    box(M,0,-.057,2.54*s,f+.89,.19,.12,c=trim)
                with pose((s*f/2,h,-6.2),ry(s*pi/2)):
                    add(wall,[[-4.3,0,0],[4.3,0,0],[0,1.59,0]],Z,[0,1,2],[[0,0],[3,0],[1.5,1]],paint)
            box(M,0,h+1.68,-6.2,f+.9,.18,.24,c=trim)
        else:
            box(C,0,h+.17,-6.2,f+.33,.19,8.91)
            box(M,0,h+.3,-6.2,f+.36,.11,8.93,c=trim)
            box(M,1,h+.8,-6.4,2.05,1.15,2,c='d3d5d0')
            for j in range(4):box(M,1,h+.53+j*.15,-5.39,1.8,.071,.04,c=trim)
        for floor in range(storey):
            y=1.67+floor*2.94
            if floor==0 and shop:
                for j in range(5):
                    u=f*(j-2)/5
                    box('Skyglass',u,1.42,-1.858,f*.193,2.35,.11,c='3b505a')
                    box(M,u,1.05,-1.794,f*.197,.084,.03,c='939d9a')
                board('Shop'+str(kind),0,2.69,-1.51,4.5,.96,trim,.26)
                box(M,0,2.6,-1.74,f,.81,.36,c=trim)
                for j in range(17):
                    with pose((f*(j-8)/17,2.13,-1.295),rx(.31)):
                        col='fff3d8' if j%3==0 else ['428873','568db3','884634','be5065','384269'][kind]
                        box(M,0,0,0,f/17,.065,1.39,c=col)
                        box(M,0,-.078,.679,f/17,.17,.04,c=col)
                continue
            for j in [-1,0,1]:
                u=j*f*.319
                if j==0 and floor==0:
                    box(wood,0,1.28,-1.82,1.17,2.27,.19,c='865d45',vertical=True)
                    box(N,.4,1.24,-1.69,.04,.45,.07)
                    box(C,0,.17,-1.47,1.63,.18,.85)
                    box(M,0,2.53,-1.47,1.71,.126,1.15,c=trim)
                    continue
                fw=f*.235
                box(M,u,y,-1.857,fw+.14,1.42,.122,c=trim)
                box('Skyglass',u,y,-1.79,fw,1.285,.027,c=rng.choice(['425660','93a9b4','667f8a','59717e']))
                box(M,u,y,-1.749,.046,1.32,.06,c=trim)
                box(M,u,y+.77,-1.718,fw+.31,.092,.42,c=trim)
                if floor and (j==-1 or storey>2):
                    box(C,u,y-.98,-1.476,fw+.5,.159,.96)
                    box(M,u,y-.56,-1.044,fw+.5,.78,.1,c='939e99')
                    for a in [-1,1]:box(M,u+a*(fw/2+.2),y-.56,-1.45,.1,.78,.81,c='92978f')
            for side in [-1,1]:
                with pose((side*f/2,y,-6.2),ry(side*pi/2)):
                    for q in [-2,1.65]:
                        box(M,q,0,.02,1.5,1.3,.08,c=trim)
                        panel('Skyglass',q,0,.066,1.39,1.17,'637585')
        for s in [-1,1]:
            cyl(M,s*(f/2-.11),h*.5,-1.82,.051,h,8,trim)
        if not shop:
            box('Masonry',f*.295,.47,-.29,f*.36,.83,.16)
            box(C,f*.295,.913,-.29,f*.36+.06,.08,.214)
            box(C,-f*.31,.285,-.57,f*.34,.36,.97)
            for j in range(6):
                ell('Leaf',-f*(.446-j*.055),.652,-.57,.397,.39,.44,7,4,rng.choice(['60863b','83a643','4a723b']))
            if rng.random()<.67:garden(f*.33,-1.02,rng.uniform(.74,1.17))

def district():
    for s,intervals in [(-1,[(-160,-10.05),(-.75,160)]),(1,[(-160,-5.6),(14.6,160)])]:
        with node('NorthBlock' if s<0 else 'SouthBlock'):
            for a,b in intervals:
                n=round((b-a)/10.35)
                w=(b-a)/n
                for i in range(n):
                    x=a+w*(i+.5)
                    shop=(i+int(s))%4==0 or abs(x)<12
                    building(x,s*5.2,w,0 if s<0 else pi,rng.choice([2,2,2,3,4]),rng.randrange(5) if shop else -1)
            for j in range(31):
                x=-155+j*10
                if s<0 and abs(x+5)<12: continue
                z=s*(32 if abs(x-4)<15 else 24)
                h=rng.uniform(7,18)
                box('Lime',x,h/2-.05,z,9,h,10,c=rng.choice(['dbd8cd','b7bab9','cbbda5','d8e3e6']))
                for k in range(1,int(h/2.9)+1):
                    box('Skyglass',x,k*2.9-1,z-s*5.03,7.8,1.23,.092,c='6c8592')
                box(C,x,h,z,9.38,.25,10.36)
    with node('LaneHouses'):
        for s in [-1,1]:
            for j in range(3):
                building(-5.4+s*4.65,-21.8-j*9.2,9.2,-s*pi/2,2,-1)
    with node('Utilities'):
        for s,start in [(1,18),(-1,10)]:
            for i in range(-6,6):
                x=start+i*28
                if abs(x)>160:continue
                with pose((x,0,s*3.53)):
                    lathe(C,0,0,0,[(.18,.1),(.117,10.4),(0,10.4)],12)
                    for y in [1.6,5.8,7,8.72,9.47,10.08]:
                        cyl(N,0,y,0,.185 if y<2 else .156,.07,12)
                    for k in range(7):
                        cyl(M,0,.38+.14*k,0,.187,.14,12,'edb326' if k%2 else rim)
                    box(N,0,9.5,0,.142,.155,2.46)
                    for a in [-1,0,1]:
                        cyl(M,0,9.78,a*1.08,.089,.3,8,'eff4ee')
                        cyl(N,0,9.925,a*1.08,.084,.067,8)
                    if i%2==0:
                        box(N,0,7.23,0,.29,.16,1.54)
                        cyl(M,0,7.85,.51*s,.33,1.16,12,'899797')
                        cyl(N,0,8.43,.51*s,.36,.072,12)
                        beam(N,(0,6,0),(0,6.55,-1.36*s),.07)
                        box(M,0,6.55,-1.4*s,.3,.108,.73,c='636969')
                        box(M,0,6.491,-1.4*s,.24,.024,.59,c='fffcef')
                    if x+28>160:continue
                    for z,y in [(-1.08,9.93),(0,9.93),(1.08,9.93),(.14,6.71),(-.14,6.43)]:
                        tube(M,[(28*t,y-2.36*t*(1-t),z) for t in np.linspace(0,1,10)],.017 if y>8 else .029,5,'292732')

def lantern(x,y,z,r=.225):
    with pose((x,y,z),scale=r):
        tube(N,[(-.21,1.56,0),(-.19,1.8,0),(0,1.98,0),(.19,1.8,0),(.21,1.56,0)],.03)
        cyl(N,0,2.07,0,.032,.28)
        # Squashed paper shade with a printed sector wrapped around the front.
        def radius(h):return .995*(1-(h/1.62)**4)**.5
        heights=np.linspace(-1.39,1.39,29)
        lathe('Silk',0,0,0,[(radius(h),h) for h in heights],40,'fa3a16')
        for k in [-1,1]:
            cyl(M,0,1.475*k,0,.68,.202,32,'251f1f',.04)
            cyl(M,0,1.414*k,0,.701,.047,32,'d49946')
        a,h=np.meshgrid(np.linspace(-.94,.94,17),heights)
        r=radius(h)+.006
        surface('Lantern',np.stack([r*np.sin(a),h,r*np.cos(a)],2),np.stack([.5+a/1.88,.5-h/2.78],2))
        for b in heights[1:-1]:
            torus('Silk',0,b,0,radius(b),.014,32,4,'c22611')

def clock():
    with node('Clock',(1.93,2.19,.181)):
        disc(M,0,0,-.043,.402,.127,dark,64,.015)
        ring(M,0,0,.02,.379,.019,'ad834f',64)
        roundprint('Dial',.367,.022)
        for name,z,l,w,angle,col in [('HourHand',.041,.209,.042,40,'221e1c'),('MinuteHand',.059,.297,.026,120,'1b2933')]:
            with node(name,(0,0,z),rz(-angle*pi/180)):
                box(M,0,l/2-.024,0,w,l+.048,.012,.005,col)
        disc(M,0,0,.079,.032,.036,red,n=32)
    with node('ServiceTag',(1.93,1.36,.56)):
        box(wood,0,0,0,.956,.436,.05,.01,'bb8551')
        panel('Open',0,0,.026,.896,.365)
        with pose(r=ry(pi)):panel('Closed',0,0,.026,.896,.365)
        for s in [-1,1]:
            cyl(N,0,s*.22,0,.017,.045)
    # Journal bearings in a projecting bracket. Clearance for a full half turn.
    for y in [1.11,1.61]:
        box(M,1.93,y,.329,.045,.034,.526,c=rim)
        cyl(N,1.93,y,.56,.032,.036)

def facade():
    with node('Store',(4.5,0,16.5),ry(pi)):
        box('Floor',0,.032,-3.7,10.6,.18,7.4,step=1)
        box('Lime',0,1.85,-7.35,10.6,3.5,.15,c='ffe5b8',step=1)
        for s in [-1,1]:
            box('Lime',5.2*s,1.85,-3.7,.2,3.5,7.31,c='fff0cc',step=.9)
            box(wood,5.073*s,.6,-3.67,.07,.96,7.19,c='9e5934')
            box(wood,5.04*s,1.11,-3.67,.06,.08,7.2,c=dark)
            for j in range(6):
                box(wood,5.026*s,1.78,-.47-j*1.25,.125,3.4,.135,c='693b26',vertical=True)
            # Lower wainscot and glazed bays either side of the doorway
            box(wood,3.12*s,.523,-.034,4.14,.802,.151,c='8a5130')
            box(wood,3.12*s,.946,.004,4.16,.09,.194,c=dark)
            box('Lime',1.96*s,1.814,-.031,1.45,1.687,.152,c='ffdfad')
            box('Pane',3.93*s,1.8,-.053,2.42,1.693,.012)
            for j in range(11):
                box(wood,(2.7+j*.24)*s,1.8,.002,.036,1.69,.091,c='5f3322',vertical=True)
            for y in [1.18,2.21,2.37,2.54]:
                box(wood,3.9*s,y,.011,2.4,.046,.098,c='5d3120')
            for j in range(41):
                box(wood,(1.14+.098*j)*s,.54,.053,.032,.714,.042,c='603621',vertical=True)
            for u in [1.11,2.67,5.13]:
                box(wood,s*u,1.829,.026,.163,3.44,.229,.009,'693820',vertical=True)
                box(C,s*u,.22,.026,.197,.202,.252,.009)
            for j in range(2):
                with pose((s*(1.1+3.61*j),2.228,.765)):
                    cyl(N,0,.271,0,.014,.49)
                    lantern(0,0,0,.202 if j==0 else .173)
        box(wood,0,3.12,-.021,10.53,1.02,.201,c='6d4432')
        box(wood,0,2.656,.063,10.69,.16,.267,c=dark)
        # Entrance rails and two glazed sliding leaves.
        for s in [-1,1]:
            with node('DoorL' if s<0 else 'DoorR',(s*.52,0,.015+s*.05)):
                box('Pane',0,1.37,0,1.02,2.44,.014)
                for u in [-.478,.478]:box(wood,u,1.37,0,.082,2.49,.079,c='713d22',vertical=True)
                for y,h in [(.296,.329),(2.504,.17),(.9,.07),(1.75,.055)]:
                    box(wood,0,y,0,.93,h,.074,c='733c25')
                for u in range(-3,4):
                    box(wood,u*.115,1.446,0,.023,1.997,.044,c='754325')
                cyl(N,-s*.342,1.307,.105,.018,.395)
                for y in [1.13,1.48]:
                    box(N,-s*.342,y,.064,.031,.03,.104)
        with node('Noren'):
            beam(wood,(-1.185,2.584,.484),(1.185,2.584,.484),.049,c='9c693d')
            for s in [-1,1]:beam(N,(s*1.09,2.589,.12),(s*1.09,2.589,.505),.04)
            for j in range(3):
                u,t=np.meshgrid(np.linspace(0,1,33),np.linspace(0,1,13))
                wave=np.sin(u*6*pi+j)*(.019+.014*t)
                p=np.stack([(j-1)*.63+(u-.5)*.61+.008*t,2.544-.679*t+wave*t*.39,.488+wave+.058*t**2],2)
                surface('Cloth'+str(j),p,np.stack([u,t],2),rev=True)
                surface('Cotton',p-[0,0,.003],c='961a14')
                for k in [-.225,0,.225]:
                    box('Cotton',(j-1)*.63+k,2.559,.489,.084,.116,.065,.01,'94150e')
        with node('LunchHours'):
            board('Lunch',-1.943,1.76,.131,1.176,.761)
        with node('RamenPrice'):
            board('Price',3.482,1.676,.144,1.226,.766)
            for u in [3.04,3.916]:beam(N,(u,2.02,.134),(u,2.626,.134),.014)
        clock()
        with node('Canopy'):
            box(wood,0,2.771,.532,10.99,.152,1.293,c='734928')
            for x in np.linspace(-5.3,5.3,25):
                box(wood,x,2.706,.619,.086,.113,1.172,c='8e5331')
            with pose((0,2.968,.625),rx(.23)):
                box('Roof',0,0,0,11.16,.161,1.555,c='514f51')
                for x in np.linspace(-5.47,5.47,55):
                    beam(M,(x,.065,-.766),(x,.065,.794),.064,c='343a40')
                box(M,0,-.018,.789,11.21,.159,.058,c='282c32')
            for x in [-3.4,-1.93,1.93,3.45]:
                cyl(M,x,2.653,.594,.104,.114,20,dark)
                cyl('Lamp',x,2.592,.594,.077,.015,20)
        with node('Roofline'):
            box(wood,0,3.583,-3.6,10.66,.145,7.81,c='773e27')
            for s in [-1,1]:
                with pose((0,4.06,-3.6+2.12*s),rx(s*.223)):
                    box('Roof',0,0,0,11.33,.236,4.411,c='515660')
                    box(M,0,-.038,s*2.182,11.38,.224,.106,c='333338')
                with pose((5.27*s,3.56,-3.6),ry(s*pi/2)):
                    add('Lime',[[-4.19,0,0],[4.19,0,0],[0,.975,0]],Z,[0,1,2],[[0,0],[3,0],[1.5,1]],cream)
            box(M,0,4.57,-3.6,11.48,.239,.26,c='373236')
            box(wood,0,3.905,.127,10.57,1.766,.328,c='653f26')
            for x in np.linspace(-5.18,5.18,78):box(wood,x,3.91,.309,.075,1.715,.07,c='8b5535',vertical=True)
            box(M,0,4.814,.149,10.86,.115,.684,c=rim)
            box(wood,0,3.917,.417,7.389,1.531,.201,.029,dark)
            panel('Hinata',0,3.917,.522,7.21,1.394)
            for x in [-2.82,0,2.82]:
                beam(M,(x,4.813,.332),(x,4.984,1.071),.06,c=rim)
                with pose((x,4.903,1.062),rx(.388)):
                    cyl(M,0,0,0,.164,.167,16,rim,.011)
                    cyl('Lamp',0,-.087,0,.133,.018,16)
        for s in [-1,1]:
            pot(s*4.773,.122,.851,1.41,14+s)
            pot(s*4.117,.122,.767,.83,17+s,blooms=True)
        garden(-6.35,-.85,1.38)
        garden(6.74,-.51,1.18)
        box(C,0,.005,-4.05,19.96,.09,8.1)
