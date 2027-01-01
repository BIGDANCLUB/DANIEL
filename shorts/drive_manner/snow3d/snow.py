"""DM-025. Local car coordinates, +Z forward. Read the source GLBs without importing materials."""
from common_snow import *
from fit import height_map, panels

def roof(van,H):
    # A single closed mesh with a rolled lower edge, shared vertices across all six faces.
    raw,_,f,_=cube((48,10,84),False)
    q,idx=np.unique(raw.round(6),axis=0,return_inverse=True)
    f=idx.reshape(-1)[f]
    r=V([.19,.87,.11])
    center=np.clip(q,r-1,1-r)
    u,t,v=(center+r*unit((q-center)/r)).T
    t=.5*t+.5
    b=ripple(u*.86,v*1.44,14)
    l=ripple(v*1.5,u*.77,28)
    edge=np.maximum(abs(u),abs(v))**7
    def shape(start,end,depth,spread,slide=0,thin=False):
        z=(start+end)/2+v*(end-start)/2+.034*b*edge
        # Widen along the A-pillars. Roll the front edge in over the lights.
        z-=u**4*(.065*v+slide*.115)
        x=u*(spread+.086*np.clip((z-.64)/.86,0,1)-.025*v**4)+.029*l*edge
        if thin:
            x+=.054*b
            z+=.09*l
        if van:
            limit=np.interp(z,[-2.3,-1.94,.48,.8,1.5,1.94,2.46],[.68,.752,.752,.74,.82,.863,.72])
            a=H(np.minimum(abs(x),limit),z.clip(-2.20,2.36))
            # Keep the roof aerial under the moving blanket.
            top=H(np.minimum(abs(x)*.82,limit-.045),z.clip(-2.15,2.31))
            a=np.where(a<.94,top-.055,a)
            top=np.where(top<.94,1.06,top)
            a=np.where((abs(x)<.13)&(z< -1.78),np.minimum(a,1.895),a)
            top=np.where((abs(x)<.15)&(z< -1.78),np.minimum(top,1.894),top)
        else:
            a=H(np.minimum(abs(x),.58),z.clip(-1.33,.42))
            a=np.clip(a,1.455,1.52)
            top=1.522-.042*u**2-.029*v**4
        s=ripple(u*1.05,v*1.56,3)
        a-=.004
        # Deepening ridge where the slab folds at the foot of the glass.
        h=depth*(1+.052*b+.028*l-.10*edge+slide*(.22*np.exp(-((z-1.67)/.32)**2)+.062*s))
        if thin:
            h*=.65+.54*s
        y=a+(top-a+h)*t+.011*edge*np.sin(13*b+5*l+7*t)*t-edge*(.028+.024*(1+b)**2)*(1-t)**2*np.clip((np.maximum(abs(u),abs(v))-.78)/.18,0,1)
        return np.stack([x,y,z],1)
    dims=(-2.235,.827,.38,.846) if van else (-1.412,.494,.252,.688)
    p=shape(*dims)
    with node("RoofSnow"):
        add("Powder",p,Y,f,p[:,[0,2]]+np.stack([u**5,v**5],1)*(.38*(1-t))[:,None],shade(t-.08*edge+.05*l))
        targets=keys[S.name]={}
        if van:
            # Intermediate support samples for the three segments, especially at the
            # header and cowl where a straight line would cut through the glass.
            targets['creepContact']=shape(-1.8725,1.1455,.379,.843,.10)
            targets['creep']=shape(-1.51,1.464,.378,.84,.2)
            targets['foldContact']=shape(-1.02,1.754,.384,.841,.39)
            targets['fold']=shape(-.53,2.043,.39,.842,.58)
            targets['slideContact']=shape(.027,2.26,.422,.85,.79)
            targets['slide']=shape(.584,2.478,.454,.858,1)
        targets["thin"]=shape(dims[0]+.08,dims[1]-.07,.083 if van else .037,dims[3]-.067,thin=True)

def frost():
    # Sample the two original 49 x 25 glass grids. Outer border -> ragged hole.
    left,right=[p.reshape(49,25,3) for n,m,p,f in panels(True) if m=='Windshield']
    pane=np.concatenate([left[:,::-1],right[:,1:]],axis=1)
    def sample(u,v):
        i=np.clip(np.floor(u).astype(int),0,47)
        j=np.clip(np.floor(v).astype(int),0,47)
        def row(k):
            return pane[k,i]+(pane[k,i+1]-pane[k,i])*(u-i)[...,None]
        return row(j)+(row(j+1)-row(j))*(v-j)[...,None]
    with node("GlassFrost"):
        # Parameterise the pane by arc length instead of the tightly sampled seal rows.
        arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pane[:,24],axis=0),axis=1))]
        a=np.linspace(0,1,48,endpoint=False)
        u=np.r_[a,1+0*a,1-a,0*a,0.]
        v=np.r_[0*a,a,1+0*a,1-a,0.]
        theta=np.arctan2(v-.495,(u-.221)*1.57)
        r=.167*(1+.054*np.sin(11*theta)+.032*np.cos(24*theta)+.056*np.sin(6*theta))
        u0=.221+r*np.cos(theta)/1.57
        v0=.495+r*np.sin(theta)
        t=np.linspace(0,1,42)[:,None]
        x=u0+t*(u*1.035-.0175-u0)
        z=v0+t*(v*1.059-.026-v0)
        idx=np.interp(z.clip(0,1)*arc[-1],arc,np.arange(49))+np.minimum(0,z)*91+np.maximum(0,z-1)*111
        p=sample(x*48,idx)
        k=ripple(p[...,0]*2,p[...,2]*2.3,3)
        h=.025+.008*k+.014*np.exp(-t*36)+.033*np.exp(-np.maximum(z,0)*12)
        n=unit(np.cross(np.gradient(pane,axis=1),np.gradient(pane,axis=0)))
        normal=n[idx.round().astype(int).clip(0,48),(x*48).round().astype(int).clip(0,48)]
        outer=p+normal*h[...,None]
        inner=p-normal*.002
        surface("Powder",outer,rev=True,c=shade(.82+.16*k-.24*np.exp(-t*25)),loop=True)
        surface("Powder",inner,c=shade(.68+.18*k),loop=True)
        for j in [0,-1]:
            surface("Powder",[inner[j],(inner[j]+outer[j])*.5+normal[j]*.004,outer[j]],c="c0d4ed",loop=True,rev=j<0)

def sides(H):
    with node("SideSnow"):
        def bonnet(x,z):
            return H(np.clip(x,-.815,.815),np.minimum(2.344-.175*(x/.86)**4,1.988+z))-.008
        cap(0,0,1.988,1.706,.121,.731,(38,3,22),4,bonnet)
        for s in (-1,1):
            with pose((s*1.045,1.319,.981),ry(-s*.19)):
                cap(0,0,0,.25,.084,.16,(8,2,5),s)
                lump(.075*s,.016,-.014,.066,.046,.073,2)
            for z,d,y in [(-1.812,.584,1.246),(-.86,1.159,1.203),(.43,1.19,1.164),(1.239,.388,1.146)]:
                with pose((s*.902,y,z),rx(.034)):
                    cap(0,0,0,.095,.055,d,(2,2,17),z)
            lump(.728*s,1.169,1.60,.158,.088,.16,s)
        cap(0,1.217,-2.36,1.26,.054,.103,(21,1,2))
    with node("RoofLeft"):
        for x,z,w,d in [(-.42,-1.68,.62,.81),(.39,-1.48,.72,1.24),(-.635,-.485,.187,1.57),(.62,.017,.2,.62),(-.18,-1.92,.95,.32)]:
            cap(x,0,z,w,.051,d,(11,1,15),z,lambda u,v:H((u+x).clip(-.72,.72),v+z)-.011)

def wiper():
    with node("SnowWiper",(-.66,1.199,1.508)):
        p=[(0,0,0),(.048,.393,.313),(.118,.566,.291),(.295,.733,.136),(.474,.855,-.006)]
        tube("Graphite",p,[.034,.028,.022,.017,.016],9)
        beam("Steel",p[2],p[3],.009,.032,.002)
        disc("Rubber",*p[4],.044,.046)
        disc("Steel",p[4][0],p[4][1],p[4][2]+.028,.017,.012)
        with node("WiperTip",p[4]):
            for i in [-1,1]:
                beam("Graphite",(0,0,0),(.173*i,-.047,-.042),.028,.022,.005)
            for h,m in [(0,"Graphite"),(-.021,"Rubber")]:
                tube(m,[(x,h-.051-.16*x*x,-.041-.23*x*x) for x in np.linspace(-.349,.349,18)],.013,8)
            for i in [-1,1]:
                box("Graphite",.342*i,-.08,-.073,.036,.041,.044,.006)

def head():
    with node("HeadSnow"):
        lump(0,.312,.002,.151,.097,.174,1,26)
        for s in [-1,1]:
            lump(.112*s,.24,-.055,.051,.094,.096,s,16)
            lump(.173*s,.009,.012,.153,.081,.141,15+s,20)
            lump(.227*s,-.032,.077,.088,.081,.081,s,18)
        lump(0,.05,-.105,.18,.118,.064,2,18)

def props():
    with node("Brush"):
        cyl("Steel",0,.393,0,.014,.99,20)
        for y,l in [(0,.246),(.477,.22)]:
            cyl("Rubber",0,y,0,.023,l,24,b=.006)
            for i in [-1,1]:
                cyl("Enamel",0,y+i*l*.448,0,.024,.017,24,"ff8b28",.004)
            for i in range(-6,7):
                cyl("Graphite",0,y+i*.013,0,.024,.005,16)
        cyl("Graphite",0,.729,0,.022,.074,20,b=.004)
        for y in [.702,.742,.755]:
            cyl("Enamel",0,y,0,.0225,.005,20,"f0761c")
        box("Enamel",0,.907,0,.412,.063,.063,.018,"f6611c")
        box("Graphite",0,.926,.025,.382,.049,.032,.009)
        disc("Graphite",0,.876,0,.053,.083)
        disc("Nickel",0,.876,.046,.026,.011)
        box("Rubber",0,.928,-.061,.397,.013,.071,.004)
        R=Random(322)
        for j in range(5):
            for i in range(-23,24):
                x=.008*i
                z=.012*j-.016
                tube("Enamel",[(x,.935,z),(x*1.052,.984,z+.009),(x*1.116,1.026+R.random()*.011,z+.016)],
                     [.0046,.004,.0035],5,R.choice(["2c425b","416380","233450","74a3b7"]))
    for i,(w,h,d) in enumerate([(.085,.075,.083),(.137,.091,.128),(.178,.157,.148)]):
        with node("Clump"+"ABC"[i]):
            lump(0,0,0,w,h,d,i+2,24)
            for j in range(2+i):
                lump(.78*w*cos(2.4*j),.48*h*sin(4*j),.69*d*sin(2.4*j),w*.44,h*.6,d*.46,j+1,14)
    with node("Pile"):
        R=Random(913)
        lump(0,.02,0,.913,.357,.651,8,36)
        for i in range(57):
            a=i*2.4
            r=R.uniform(.11,1.36)
            w=R.uniform(.111,.27) if r<.93 else R.uniform(.03,.118)
            lump(r*cos(a),.308*max(0,1-r**2),r*.71*sin(a),w,.86*w,w*.866,i,14)

if __name__=="__main__":
    for name in sys.argv[1:] or ["vansnow","compactsnow","props"]:
        palette()
        if name=="props":
            props()
        else:
            van=name=="vansnow"
            H=height_map(van)
            roof(van,H)
            if van:
                frost()
                sides(H)
                wiper()
                head()
        scene(name)
