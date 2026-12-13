"""人物。MakeHuman の CC0 の頭部を基に、顔形・表情、髪、服と歩行を組み立てる。"""
import random
from math import pi, sin, cos, tau, radians, exp, sqrt
import numpy as np
import mh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import kit as K
from stage import box, ball, cyl, loft, line, grid, mesh, rgb, mat, Shader

# 身長比、上着、顔幅、顎、鼻、肌、髪
CAST=dict(
    lead=(1,"navy",1.02,1.06,1.03,"c58a68","hair"),
    senior=(1.02,"coal",1.07,1.13,1.22,"b97c59","474142"),
    junior=(1.05,"midnight",.96,.94,1.08,"cf926e","100f12"),
    partner=(.94,"coal",.96,.83,.87,"e4ad88","241916"),
    wife=(.93,"ab6747",.989,.77,.92,"dda17b","32201c"),
    child=(.73,"c79038",1.01,.80,.65,"e8af87","201919"),
    guard=(1,"camo",1.02,1.06,1.03,"c58a68","hair"),
    soldier=(1.04,"camo",.96,1,.92,"bc825d","hair"),
    masked=(1.03,"coal",1,1,1,"986044","hair"),
    local=(.97,"khaki",.99,.96,1.29,"9d623d","hair"),
    trader=(1.01,"353b40",1.06,1.08,1.38,"aa6c48","352721"),
    plain=(1,"514f47",1.02,1.06,1.03,"c58a68","hair"),
    home=(1,"c5ccca",1.02,1.06,1.03,"c58a68","hair"))
WOMEN=("wife","partner")
SUITS=("lead","partner","junior","senior","trader")

def head_source():
    if not hasattr(head_source,"data"):
        old=mh.SHAPE
        try:
            mh.SHAPE=[("asian-male-young.target",1)]
            mh._BASE.clear()
            b=mh.base().copy()
        finally:
            mh.SHAPE=old
            mh._BASE.clear()
        v=np.asarray(b["vs"])*[1750,-1750,1750]+[0,40,-1600]
        fs=[f for f in b["faces"] if min(v[i,2] for i in f)>-126]
        ids,ix=np.unique([i for f in fs for i in f],return_inverse=True)
        head_source.data=v[ids],ix.reshape(-1,4).tolist()
    return head_source.data

def face(p,kind,detail):
    _,_,width,jaw,nose,tone,hair=CAST[kind]
    soft=kind in (*WOMEN,"child")
    v,fs=head_source()
    x,y,z=v.T.copy()
    
    jaw_w=np.exp(-((z+62)/45)**2)
    x*=width*(1+(jaw-1)*jaw_w)
    y-=((nose-1)*16+4)*np.exp(-(x/16)**2-((z+5)/25)**2)
    y+=np.maximum(0,-z-30)*(.11 if soft else .018)
    if soft:z+=7*jaw_w
    if kind=="child":z+=4*jaw_w
    coords=np.column_stack((x,y,z))
    import bpy
    name="face."+kind
    skin=bpy.data.materials.get(name)
    if not skin:
        skin=K.mat(name,rgb(tone),.51)
        sh=Shader(skin)
        attr=sh.node("Attribute",attribute_name="tone").outputs["Color"]
        sh.link(attr,sh.bs.inputs[0])
        noise=sh.noise(sh.node("TexCoord").outputs["Object"],2.8,2)
        bump=sh.node("Bump")
        bump.inputs["Strength"].default_value=.15
        bump.inputs["Distance"].default_value=.045
        sh.link(noise,bump.inputs["Height"])
        sh.link(bump.outputs[0],sh.bs.inputs["Normal"])
    o=mesh(p,coords.tolist(),fs,skin,True,int(detail))
    # 唇、髭の陰、目元と頬の血色。頂点色は顔の変形に追従。
    X,Y,Z=v.T
    def spot(u,w,a,b):
        return np.exp(-((abs(X)-u)/a)**2-((Z-w)/b)**2)*(Y<-56)
    col=np.tile(rgb(tone),(len(v),1))
    col*=1-spot(32,34,22,11)[:,None]*.52
    col*=1-spot(40,7,26,19)[:,None]*[0,.23,.17]
    if not soft:col*=1-spot(7,-60,45,33)[:,None]*[.34,.23,.14]
    col*=1-spot(0,-44,22,10)[:,None]*([.31,.78,.67] if soft else [.19,.59,.53])
    col*=1-spot(10,-19,6,3)[:,None]*.54
    col*=1-spot(0,-44,23,3)[:,None]*.72
    if not soft:
        col*=1-spot(32,22,16,3)[:,None]*(.32 if kind=="senior" else .2)
        col*=1-np.exp(-((abs(X)-21+(Z+29)*.46)/2.5)**2-((Z+34)/13)**2)[:,None]*(Y<-75)[:,None]*.19
    col*=1-spot(0,-36,16,5)[:,None]*[.08,.23,.19]
    col*=1-spot(31,37,15,1.7)[:,None]*.87
    attr=o.data.color_attributes.new("tone","FLOAT_COLOR","POINT")
    attr.data.foreach_set("color",np.column_stack((col,np.ones(len(v)))).astype("f").ravel())
    keys=[]
    if detail:
        o.shape_key_add(name="Basis")
        for name in ("smile","talk","blink"):
            key=o.shape_key_add(name=name)
            co=coords.copy()
            if name=="smile":
                co[:,2]+=6*spot(21,-43,15,18)+3*spot(36,14,18,19)
                co[:,0]+=np.sign(X)*spot(20,-43,15,18)*4
            elif name=="talk":
                co[:,2]-=np.clip((-Z-42)/4,0,1)*spot(0,-61,35,33)*8
            else:
                co[:,2]+=(33-Z)*spot(31,34,21,8)*1.25
                co[:,1]-=spot(31,34,20,8)*2
            key.data.foreach_set("co",co.astype("f").ravel())
            key.value=0
            keys.append(key)
    gaze=[]
    tree=BVHTree.FromPolygons(coords.tolist(),fs)
    for s in (-1,1):
        eye=K.empty((s*31.6*width,-88.4,33.5),p)
        ball(eye,(0,0,0),(19.3,17.3,17.5),"beb4a6",n=32)
        ball(eye,(-s*.64,-16.92,0),(6.35,1.05,6.5),"271a16",n=32)
        ball(eye,(-s*.64,-17.8,0),(3,.55,3),"090808")
        ball(eye,(-2,-18.12,2),(.81,.46,.81),"ice")
        gaze.append(eye)
        rows=[]
        for i in range(25):
            u=i/24
            Xb=s*(12+44*u)*width
            zb=49+4*sin(u*2.9)-u*2+(3 if soft else -1)
            if kind in ("senior","trader"):zb+=u*5-4
            row=[]
            for j in range(5):
                zz=zb+(j-2)*(.96 if soft else 1.22)*(1.35-u**3)*min(1,(1-u)*8,.32+u*4)
                pt=tree.ray_cast((Xb,-200,zz),(0,1,0))[0]
                row.append((Xb,pt.y-.8 if pt else -100,zz))
            rows.append(row)
        grid(p,rows,hair)
    if kind=="senior":
        for s in (-1,1):
            line(p,[(s*(33+26*cos(t)),-119+6*cos(t),33+16*sin(t)) for t in np.arange(0,tau,.14)],1.35,"steel",True)
            line(p,[(s*59,-113,37),(s*79,-62,39),(s*79,-3,37)],1.6,"steel")
        line(p,[(-8,-124,36),(0,-126,40),(8,-124,36)],1.4,"steel")
    return keys,gaze

def haircut(p,kind,detail):
    color=CAST[kind][-1]
    if kind in ("guard","soldier","masked"):
        m="camo" if kind!="masked" else "coal"
        loft(p,[(51,105,129),(59,111,139),(70,108,138),(95,100,128),(145,77,95),(173,45,58),(180,0,0)],m,.008)
        loft(p,[(49,106,131),(51,114,140),(59,113,141),(62,109,137)],"olive" if m=="camo" else "black")
        if kind=="masked":
            loft(p,[(-130,100,101),(-90,110,124),(-32,102,150),(16,95,133),(25,90,129)],"coal",.032)
            for k in range(4):
                ball(p,(0,0,-55-k*18),(106,148,24),"18191c",(.12,k%2*.23-.11,0))
        else:
            for s in (-1,1):line(p,[(s*91,-65,61),(s*76,-76,-15),(s*53,-77,-72),(0,-79,-98)],6,"olive")
        return
    long=kind in WOMEN
    lift=2 if kind=="senior" else 18 if kind=="junior" or long else 10
    def point(t,u,offset=0):
        # こめかみから襟足へ下がる生え際。分け目から左右に流す。
        front=cos(t)
        low=-.48+1.04*K.smooth((front+.11)/.91)+.03*sin(6*t)
        low+=.13 if kind=="senior" else -.11 if kind=="child" else 0
        a=low+(pi/2-low)*u
        height=lift*(.72+.3*sin(t*2+1))*sin(pi*u)
        radius=offset+height*.56+2*sin(t*12+u*3)
        return ((89+radius)*sin(t)*cos(a)-11*u,-(124+radius)*front*cos(a)+u*8,
                44+(116+lift*.32+height*.41+offset)*sin(a))
    rows=[]
    for i in range(22):
        row=[]
        for j in range(96):
            t=tau*j/96
            row.append(point(t,max(0,(i-1)/20),-21 if i==0 else 0))
        rows.append(row)
    grid(p,rows,color,True)
    rr=random.Random(11)
    if detail:
        rows=[]
        for i in range(510):
            t=rr.uniform(-pi,pi)
            depth=rr.uniform(0,3)
            rows.append([point(t+(.83 if t<.38 else -.56)*u,u,depth) for u in np.linspace(0,.93,15)])
        strands(p,rows,.64,color)
    if long:
        rows=[]
        for i in range(25):
            u=i/24
            rows.append([((82+17*sin(u*pi)+4*sin(t*14+u*2))*sin(t)*(1-.065*u),-118*cos(t)+u*33,
                         97- (226 if kind=="partner" else 278)*u+7*sin(t*7)*u) for t in np.linspace(1.01,5.27,76)])
        grid(p,rows,color)
        if detail:strands(p,list(zip(*rows)),2.1,color)

def strands(p,paths,r,m):
    vs,fs=[],[]
    for path in paths:
        for i,pt in enumerate(path):
            direction=Vector(path[min(len(path)-1,i+1)])-Vector(path[max(0,i-1)])
            a=direction.orthogonal().normalized()
            b=direction.normalized().cross(a)
            k=len(vs)
            for j in range(4):
                vs.append(Vector(pt)+r*(a*cos(j*pi/2)+b*sin(j*pi/2))*min(1,(i+.2)*.4,(len(path)-i)*.32))
                if i:fs.append((k+j-4,k+(j+1)%4-4,k+(j+1)%4,k+j))
    mesh(p,vs,fs,m)

def jacket(p,kind,m):
    suit=kind in SUITS
    w=.94 if kind in WOMEN else 1.06 if kind=="senior" else 1
    top=K.empty(parent=p)
    top.scale.x=w
    profile=[(.785,.202,.142),(.79,.207,.148),(.853,.204,.142),(.97,.196,.137),(1.02,.165,.118),(1.09,.162,.116),
             (1.18,.174,.128),(1.28,.193,.139),(1.37,.207,.132),(1.422,.217,.109),(1.446,.21,.092),(1.475,.123,.083),(1.495,.075,.07),(1.498,.05,.048)]
    loft(top,profile,m,.013 if suit else .027,n=56)
    loft(p,[(1.428,.082,.07),(1.51,.058,.059),(1.569,.056,.06),(1.64,.071,.061)],CAST[kind][-2])
    def panel(coords,color,offset=.006):
        rows=[]
        for z,l,r in coords:
            a,b=[np.interp(z,*[np.asarray(profile)[:,j] for j in (0,i)]) for i in (1,2)]
            rows.append([(x,-b*sqrt(max(0,1-(x/a)**2))-offset,z) for x in np.linspace(l,r,13)])
        grid(top,rows,color)
    if suit or kind=="home":
        collar="white" if suit else m
        loft(top,[(1.448,.082,.092),(1.483,.077,.077),(1.526,.066,.067),(1.529,.066,.066)],collar)
        if suit:
            accent={"lead":"lapel","junior":"23314a","trader":"4b4f54"}.get(kind,"24262c")
            panel([(1.111,0,0),(1.21,-.034,.034),(1.37,-.071,.071),(1.42,-.079,.079),(1.476,-.068,.068),(1.493,-.057,.057)],"white")
            if kind!="partner":
                tie="wine" if kind in ("trader","senior") else "tie"
                panel([(1.11,0,0),(1.17,-.019,.019),(1.375,-.016,.016),(1.438,-.012,.012)],tie,.013)
                panel([(1.41,-.011,.011),(1.465,-.025,.025),(1.49,-.015,.015)],tie,.019)
            for s in (-1,1):
                panel([(z,s*a,s*b) for z,a,b in [(1.075,.003,.01),(1.2,.026,.067),(1.3,.05,.105),(1.38,.067,.143),(1.397,.07,.106),(1.412,.073,.137),(1.457,.069,.101),(1.489,.062,.069)]],accent,.011)
                box(top,(s*.119,-.111,.969),(.102,.008,.032),accent,.003,(0,-s*.04,-s*.57))
            line(top,[(0,-.124,1.083),(.004,-.142,.95),(.009,-.15,.835),(.043,-.145,.79)],.002,"black")
            box(top,(.119,-.12,1.297),(.086,.006,.014),accent,.002,(0,-.1,.5))
        for s in (-1,1):
            panel([(z,s*a,s*b) for z,a,b in [(1.407,.05,.051),(1.45,.018,.063),(1.49,.006,.066),(1.519,.01,.058)]],collar,.022)
        for i in range(2 if suit else 7):
            z=1.079-i*.094 if suit else 1.39-i*.087
            ball(top,(0,-.126 if suit else -.14,z),(.01,.005,.01) if suit else (.006,.004,.006),"ox" if suit else "white")
    elif kind in ("guard","soldier","masked"):
        loft(top,[(1.435,.1,.112),(1.53,.083,.084)],m)
        box(top,(0,0,.997),(.365,.257,.067),"olive",.03)
        box(top,(0,-.139,.997),(.085,.02,.052),"steel",.006)
        for s in (-1,1):
            box(top,(s*.101,-.127,1.26),(.127,.04,.145),m,.01,(0,0,s*.4))
            box(top,(s*.101,-.144,1.31),(.13,.028,.044),"olive",.005,(0,0,s*.4))
    else:
        loft(top,[(1.44,.105,.099),(1.49,.08,.077),(1.516,.067,.067)],m)
        if kind=="plain":
            line(top,[(0,-.132,.8),(0,-.131,1.0),(0,-.142,1.29),(0,-.113,1.44),(0,-.079,1.51)],.004,"steel")

def hand(p,s,tone,grip):
    ball(p,(0,0,-.039),(.024,.045,.061),tone)
    for i in range(4):
        root=K.empty((0,(i-1.5)*.019,-.074),p)
        curl=.12 if grip=="point" and i==0 else 1.46 if grip else .4
        root.rotation_euler.y=s*curl*.45
        d=(.047,.054,.05,.041)[i]
        ball(root,(0,0,-d*.41),(.011,.0103,d*.63),tone)
        joint=K.empty((0,0,-d*.87),root)
        joint.rotation_euler.y=s*curl
        ball(joint,(0,0,-.021),(.009,.009,.031),tone)
    ball(p,(-s*.018,-.039,-.036),(.016,.017,.041),tone,(-.56,s*.42,0))
    ball(p,(-s*.034,-.059,-.063),(.012,.013,.027),tone,(.24,s*.53,0))

def orient(ob,f,start,end):
    a,b=map(Vector,(start,end))
    delta=b-a
    q=Vector((0,0,-1)).rotation_difference(delta)
    ob.rotation_mode="QUATERNION"
    if ob.rotation_quaternion.dot(q)<0:q.negate()
    ob.rotation_quaternion=q
    ob.keyframe_insert("rotation_quaternion",frame=f)
    K.key_loc(ob,f,a)
    K.key_scale(ob,f,(1,1,delta.length))

class Actor:
    def __init__(self,kind="lead",x=0,y=0,yaw=0,z=0,grips=None,detail=True,coat=None):
        self.kind=kind
        self.scale,m,*_,tone,hair=CAST[kind]
        m=coat or m
        self.root=K.empty((x,y,z),name=kind)
        self.root.rotation_euler.z=radians(yaw)
        self.root.scale=(self.scale,)*3
        self.body=K.empty((0,0,.94),self.root)
        self.chest=p=K.empty((0,0,-.94),self.body)
        self.head=K.empty((0,-.035,1.6),p)
        self.head.scale=(.00119 if kind=="child" else .001,)*3
        self.keys,self.eyes=face(self.head,kind,detail)
        haircut(self.head,kind,detail)
        jacket(p,kind,m)
        self.arms={}
        self.legs={}
        pants=m if kind in SUITS or m=="camo" else "coal"
        for s in (-1,1):
            upper,lower,wrist=[K.empty(parent=p) for _ in range(3)]
            self.arms[s]=upper,lower,wrist
            loft(upper,[(-1.12,.018,.017),(-1,.059,.065),(-.9,.065,.064),(-.71,.063,.07),(-.45,.076,.082),(-.14,.078,.092),(0,.073,.083),(.16,.052,.059),(.23,0,0)],m,.024)
            loft(lower,[(-1,.032,.033),(-.953,.041,.044),(-.944,.049,.053),(-.89,.048,.05),(-.62,.052,.054),(-.35,.062,.067),(-.19,.067,.065),(-.1,.061,.067),(0,.06,.064),(.12,.04,.041),(.15,0,0)],m,.031)
            if kind in SUITS:cyl(lower,(0,0,-1.017),.042,.083,"white")
            hand(wrist,s,tone,(grips or {}).get(s))
            self.reach(s,1,(s*.249,-.053,.802))
            thigh,shin,foot=[K.empty(parent=self.root) for _ in range(3)]
            self.legs[s]=thigh,shin,foot
            loft(thigh,[(-1.09,0,0),(-1,.07,.074),(-.92,.075,.081),(-.64,.081,.091),(-.35,.088,.105),(0,.095,.114),(.04,.084,.098),(.095,0,0)],pants,.021)
            loft(shin,[(-1,.066,.074),(-.98,.074,.081),(-.94,.068,.075),(-.88,.075,.081),(-.77,.062,.071),(-.44,.069,.081),(-.21,.073,.082),(-.12,.068,.078),(0,.077,.076),(.15,.05,.052),(.19,0,0)],pants,.031)
            ball(foot,(0,-.06,.048),(.057,.144,.046),"ox")
            ball(foot,(0,-.007,.079),(.055,.09,.065),"ox")
            box(foot,(0,-.059,.017),(.11,.267,.028),"black",.013)
            self.step(s,1,0,0)
        if self.keys:
            for f,a in [(21,0),(24,1),(27,0),(82,0),(85,1),(88,0)]:
                self.expression(2,f,a)
    def expression(self,i,f,value):
        if self.keys:
            k=self.keys[i]; k.value=value;k.keyframe_insert("value",frame=f)
    def look(self,f,yaw=0,nod=0,tilt=0,bend=0,gaze=0):
        K.key_rot(self.head,f,tuple(map(radians,(nod,tilt,yaw))))
        K.key_rot(self.body,f,(radians(bend),0,0))
        for e in self.eyes:K.key_rot(e,f,(0,0,gaze*.19))
    def reach(self,s,f,target,elbow=None,pose=None):
        upper,lower,wrist=self.arms[s]
        shoulder=(s*(.181 if self.kind in WOMEN else .202),0,1.371)
        if elbow is None:elbow=(s*.251,.023,1.062)
        orient(upper,f,shoulder,elbow)
        orient(lower,f,elbow,target)
        K.key_loc(wrist,f,target)
        r=pose or Vector((0,0,-1)).rotation_difference(Vector(target)-Vector(elbow)).to_euler("XYZ",wrist.rotation_euler)
        K.key_rot(wrist,f,r)
        return wrist
    def step(self,s,f,y,lift,bob=0):
        thigh,shin,foot=self.legs[s]
        hip=Vector((s*.093,0,.907-bob))
        ankle=Vector((s*.104,y,.092+lift))
        d=ankle-hip
        forward=Vector((0,d.z,-d.y)).normalized()
        knee=(ankle+hip)/2+forward*sqrt(max(.0001,.418**2-d.length_squared*.25))
        orient(thigh,f,hip,knee);orient(shin,f,knee,ankle)
        K.key_loc(foot,f,(s*.104,y,lift));K.key_rot(foot,f,(-lift*2,0,s*.09))
    def walk(self,nf,distance,period=34,phase=0,free=(-1,1),stop=False):
        origin=self.root.location.copy()
        speed=distance/(nf-1)
        for f in range(1,nf+1):
            t=(f-1)/period+phase
            weight=K.smooth((nf-f)/12) if stop else 1
            loc=origin+self.root.rotation_euler.to_matrix()@Vector((.012*sin(tau*t)*weight,-speed*(f-1),0))
            K.key_loc(self.root,f,loc)
            bob=.027*cos(t*tau)**2*weight
            K.key_loc(self.body,f,(0,0,.94-bob))
            K.key_rot(self.body,f,(.034,.014*sin(t*tau),.068*cos(t*tau)*weight))
            for s in (-1,1):
                u=(t+(.5 if s>0 else 0))%1
                y=speed*period/self.scale*(u-.25-K.smooth(2*u-1))*weight
                lift=.101*sin(pi*max(0,2*u-1))**2*weight
                self.step(s,f,y,lift,bob)
                if s in free:self.reach(s,f,(s*.25,-.075-y*.78,.807+y*y*.57),(s*.25,.016-y*.37,1.061+y*y*.11))
    def sit(self):
        self.root.location.z-=.35
        for s,(thigh,shin,foot) in self.legs.items():
            knee=(s*.144,-.406,.877)
            orient(thigh,1,(s*.09,0,.915),knee);orient(shin,1,knee,(s*.137,-.43,.445))
            K.key_loc(foot,1,(s*.137,-.43,.35))
            self.reach(s,1,(s*.159,-.4,1.127),(s*.235,-.133,1.072),(-1.53,s*.33,0))
