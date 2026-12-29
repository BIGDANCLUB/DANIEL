"""Connected quad skin. Eye/lip perimeters below replace windows of the skull lattice."""
from mesh import *

# y, silhouette radius, depth at the temple, frontal plane, rear of the cranium
profile=Curve([
 (22,1,-17,-16,-18),(25,22,-17,12,-44),(32,40,-17,42,-68),(45,61,-15,71,-96),
 (65,80,-12,95,-119),(92,97,-8,117,-136),(118,108,-5,132,-144),
 (146,115,-3,141,-149),(175,117,-2,144,-152),(197,116,-1,141,-150),
 (211,114,0,137,-147),(228,110,2,132,-141),(242,108,4,130,-134),
 (260,104,6,131,-122),(273,99,8,133,-112),(285,92,10,134,-100),
 (300,83,14,135,-86),(310,77.5,16,136,-76),(320,71,20,134,-64),
 (330,62.7,27,131,-49),(340,52,36,125,-32),(350,39,57,118,1),
 (360,24,82,116,51),(368,11,99,114,82),(371,6.4,104,112,95),(373,0,107,107,107)])
nose=Curve([(190,0,22),(224,1.2,17),(242,3,14),(254,6,12),(266,12,11),(274,19,11),
 (278,23,11.3),(282,22,11.6),(287,18,12.2),(295,10,13),(301,3.5,14),(308,0,16)])
def surf(x,y):
    r,side,f,b=profile(y)
    q=min(1.,abs(x)/max(.001,r))
    k=.5-.153*ga((y-250)/87)
    z=side+(f-side)*max(0.,1-q*q)**k
    n,w=nose(y)
    eye=ga((abs(x)-56)/36)*ga((y-241)/18)
    lip=(3.2*ga((y-320)/4.8)+2.2*ga((y-330)/4)-1.4*ga((y-325)/1.4))*ga(x/18)
    return z+n*ga(x/w)-5*eye+lip+2.5*ga((abs(x)-54)/27)*ga((y-277)/18)

# The two splines meet at each canthus. x runs from the nose to the temple.
rim=Curve([(0,244.5,244.5),(.055,241,249),(.18,236,253),(.34,232.6,254.3),
           (.54,230.6,254.8),(.68,230.5,253.7),(.80,231.5,251),(.935,234,244),(1,237,237)])
def eyelid(u,top,state='',s=1):
    a,b=rim(u)
    return 26+61*u,a if top else b

def lip(u,top,state=''):
    t=2*u-1
    w=math.sqrt(max(0.,1-t*t))
    y=325-.65*ga((abs(t)-.34)/.35)
    return 17*t,y+(-.58 if top else .58)*w

def make_face():
    m=Mesh('Face','FaceSkin',line=.84)
    # Rear seam and the skin front are unwrapped separately for painting.
    h=28
    k=18
    n=2*(h+k)
    rows=[24,27,32,39,47,56,66,77,88,99,110,121,132,142,152,161,170,178,186,193,
          201,209,217,224,231,238,245,252,259,266,274,281,285,289,293,297,
          300,304,308,312,316,319,322,325,328,331,334,338,342,346,350,
          353,356,359,362,365,367,369,370.5,371.8,372.6]
    holes=[(-20,-2,193,281,'eye',-1),(2,20,193,281,'eye',1),(-12,12,300,350,'mouth',1)]
    def inside(i,y):
        return any(a<i<b and c<y<d for a,b,c,d,_,_ in holes)
    def skinvert(x,y,z,ao=1.,line=.84):
        return m.v((x,y,z),(.33+x/384,y/512),ao,line)
    ids={}
    for j,y in enumerate(rows):
        r,side,f,b=profile(y)
        for i in range(-h-k,h+k):
            if inside(i,y):continue
            if abs(i)<=h:
                x=r*sin(.5*pi*i/h)
                ids[i,j]=skinvert(x,y,surf(x,y))
            else:
                a=.5*pi*(abs(i)-h)/k
                x=r*cos(a)*(-1 if i<0 else 1)
                z=side+(b-side)*sin(a)
                ids[i,j]=m.v((x,y,z),(.675+.30*((i-h)%n)/(2*k),y/512),.89)
            if j==0 or i==h+k-1:continue
        if j:
            for i in range(-h-k,h+k):
                if inside(i+.5,(y+rows[j-1])/2):continue
                ii=i+1 if i<h+k-1 else -h-k
                m.face(ids[i,j-1],ids[i,j],ids[ii,j],ids[ii,j-1])
    m.cap([ids[i,0] for i in range(-h-k,h+k)],(0,22,-17))
    m.cap([ids[i,len(rows)-1] for i in range(-h-k,h+k)],(0,373,107),(.33,373/512),True)
    for a,b,ya,yb,feature,side in holes:
        c,d=rows.index(ya),rows.index(yb)
        mid=(c+d)//2
        boundary=([(a,j) for j in range(mid,c,-1)]+[(i,c) for i in range(a,b)]
                  +[(b,j) for j in range(c,d)]+[(i,d) for i in range(b,a,-1)]+[(a,j) for j in range(d,mid,-1)])
        if side<0:boundary=[(a+b-i,j) for i,j in boundary]
        outer=[ids[ij] for ij in boundary]
        num=len(outer)
        eye=feature=='eye'
        prev=outer
        for l,q in enumerate([.12,.24,.36,.48,.59,.69,.78,.855,.92,.965,1.,1.,1.]):
            row=[]
            for j,idx in enumerate(outer):
                t=2*pi*j/num
                u=(1-cos(t))*.5
                top=j<=num//2
                x0,y0,_=m.p[idx]
                x0*=side
                if eye:
                    x1,y1=eyelid(u,top,'',side)
                    xc,yc=56-43*cos(t),240-32*sin(t)
                else:
                    x1,y1=lip(u,top)
                    xc,yc=-31*cos(t),325-16*sin(t)
                x=mix(x0,x1,q)+2*q*(1-q)*(xc-.5*(x1+x0))
                y=mix(y0,y1,q)+2*q*(1-q)*(yc-.5*(y1+y0))
                if l>10:
                    x=mix(x1,xc,(l-10)*.023)
                    y=mix(y1,yc,(l-10)*.021)
                z=surf(x,y)
                if eye:
                    dz=[0,0,0,0,0,-.1,.2,.65,1.2,1.38,.95,-.42,-2.8][l]
                    ao=[1,1,1,1,.99,.98,.98,.99,1,1,.99,.89,.80][l]
                else:
                    dz=[0,0,0,0,0,.1,.2,.45,.55,.36,.1,-.75,-2.0][l]
                    ao=1. if l<=10 else .71
                row.append(skinvert(x*side,y,z+dz,ao,.22))
            if side==1:m.span(prev,row)
            else:m.span(row,prev)
            prev=row
    # Flatten the patch under the ear, letting the concha project beyond its insertion.
    for i,(x,y,z) in enumerate(m.p):
        if abs(x)>75:
            m.p[i]=(x*(1-.056*ga((y-253)/32)*ga((z+8)/45)),y,z)
    neck=Mesh('Neck','FaceSkin','neck',line=.64)
    crv=Curve([(290,51,57,-15),(327,48,53,-12),(354,44,48,-11),
               (377,42.6,46.5,-12),(407,42.7,46,-14),(434,43.5,47,-14),(457,46,49,-14)])
    for i,y in enumerate(np.linspace(291,(Y0-1.352)/S,19)):
        r,d,zc=crv(y)
        row=[]
        for j in range(52):
            a=2*pi*j/52-pi
            x,z=r*sin(a),zc+d*cos(a)
            row.append(neck.v((x,y,z),(.02+.47*j/52,.779+.2*i/18),.8+.19*smooth((y-348)/53)))
        if i:neck.span(prev,row)
        prev=row

def ribbon(name,mat,s,fn,n=24,**kw):
    m=Mesh(name,mat,flip=s<0,**kw)
    for i in range(n+1):
        u=i/n
        x,y,dx,dy,z=fn(u)
        row=[]
        for j in range(3):
            t=j/2-.5
            xx=x+t*dx
            yy=y+t*dy
            row.append(m.v((xx*s,yy,surf(xx,yy)+z+(.2 if j==1 else 0)),(u,j/2)))
        if i:m.span(row,prev,False)
        prev=row
    return m

def eyes():
    for s,side in [(-1,'R'),(1,'L')]:
        m=Mesh('White.'+side,'EyeWhite',flip=s<0,line=.15)
        for i in range(25):
            u=i/24
            x=19+74*u
            row=[]
            for j in range(16):
                y=218+45*j/15
                row.append(m.v((x*s,y,surf(x,y)-2.25),((x-19)/74,(y-218)/45)))
            if i:m.span(row,prev,False)
            prev=row
        def disk(name,mat,cx,cy,rx,ry,dep,n,k,indent):
            m=Mesh(name+'.'+side,mat,flip=s<0,line=.15)
            for i in range(k,0,-1):
                v=i/k
                row=[]
                for j in range(n):
                    a,b=unitcircle(j,n)
                    x=cx+rx*a*v
                    y=cy+ry*b*v
                    z=surf(x,y)+dep+indent*v*v
                    row.append(m.v((s*x,y,z),(.5+.5*v*a,.5+.5*v*b)))
                if i<k:m.span(prev,row)
                prev=row
            m.cap(prev,(s*cx,cy,surf(cx,cy)+dep),flip=True)
        disk('Iris','Iris',53.3,241.5,14.5,15.9,-1.67,36,8,.92)
        disk('Dew','EyeShine',53.3-6.2*s,236,2.7,2.55,-.27,16,2,0)
        disk('Spark','EyeShine',53.3+6*s,247.8,1.24,1.15,-.34,12,2,0)
        def upper(u):
            x,y=eyelid(u,True)
            w=.08+7.15*(sin(pi*u*.82)**.8)
            return x,y-w/2+.5,0,w,2.1
        ribbon('Upper.'+side,'Lash',s,upper,34,line=.32)
        def lower(u):
            x,y=eyelid(u,False)
            return x,y+.05,.13, .14+1.23*sat(1.48*u)**.75,1.85
        ribbon('Lower.'+side,'LidLine',s,lower,32,line=.2)
        def fold(u):
            x=27+58*u
            y=235-18.7*sin(pi*.82*u)**.74-3*u
            return x,y,0,.15+.94*sin(pi*u)**.6,1.27
        ribbon('Fold.'+side,'LidLine',s,fold,26,line=.18)
        def brow(u):
            x=20+77*u
            y=209-10.1*sin(pi*u)**.74-2*u
            w=4.4*(sin(pi*u)**.58)*(1.34-u)+.13
            return x,y,0,w,1.61
        ribbon('Brow.'+side,'Brow',s,brow,32,line=.24)
        for j,(xa,ya,xb,yb,width,arc) in enumerate([
            (74,230,103,232,6.6,4.2),(81,233,97,225,4.1,3.4),(77,229,86,219,2.7,1.8),
            (62,227,71,217,1.65,1.65),(55,227,60,220,1.22,1.5),
            (77,249,82,252,.93,.4),(71,252,75,256,.78,.55),(64,254,66,257,.6,.28)]):
            def flick(u):
                x=mix(xa,xb,u)
                y=mix(ya,yb,u)+arc*sin(pi*u)
                r=.045+width*(1-u)**1.17
                return x,y,-(yb-ya)*r/(xb-xa)*.45,r,2.42
            ribbon('Flick.%s.%02d'%(side,j),'Lash',s,flick,9,line=.18)
    ribbon('Nose','LidLine',1,lambda u:(1.26+.24*sin(u*pi),292+6.8*u,-.93*sin(pi*u)**.62-.06,0,.65),9,line=.15)
def mouth():
    m=Mesh('Mouth','MouthIn',line=.1)
    for i in range(33):
        x=23*(i/16-1)
        row=[m.v((x,y,surf(x,y)-2.5),(i/32,j/12)) for j,y in enumerate(np.linspace(307,347,13))]
        if i:m.span(row,prev,False)
        prev=row
