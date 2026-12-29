from mesh import *

def collar():
    # The outermost return and inner facing join across the top of the collar.
    for name,mat,section in [
      ('Collar / stand','Knit',[(1362,46,50),(1371,44,47),(1379,41.7,44),(1389,39.4,42),(1398,38.2,40.6),(1407,37.9,40.3),(1410,37.8,40.2)]),
      ('Collar / folded binding','Trim',[(1405,37.5,39.9),(1406,39,41),(1408,39.4,41.6),(1415.4,39.6,42),(1417,39,41.5),(1417.6,37.5,40),(1417,35.8,38.4),(1415.4,35,37.5),(1406,35,37.5),(1401,36,38.2)]),
      ('Collar / welt','Trim',[(1361,44,49),(1360,46.8,51),(1361.3,48.2,52),(1364,47.5,51.4),(1368,46,49.5),(1370,44.6,48.1),(1370,43.5,46.5)])]:
        part=Part(name,mat,'Neckband',.54)
        rows=[]
        for j,(y,x,z) in enumerate(section):
            row=[]
            for k in range(48):
                a=tau*k/48
                h=y-14*sstep(1367,1404,y)-(5.7 if y<1380 else 4)*cos(a)
                row.append(part.v([x*sin(a),h,-9+z*cos(a)+1.9*sstep(1364,1400,h)],tr(h),.60 if j>5 and mat=='Trim' else .97))
            rows.append(row)
        path=np.array(part.p).reshape(len(section),48,3)
        lengths=np.linalg.norm(np.diff(path,axis=0),axis=2).mean(axis=1)
        part.grid(rows,vs=np.r_[0,np.cumsum(lengths)]/lengths.sum())

def tuck(y,z):
    return 13*exp(-((y-1214)/43)**2-((z+9)/49)**2)

def scye(a,recess=True):
    y=1289-75*sin(a)
    x,front,back=profile([(1214,113,62,63),(1228,111.5,59,62),(1255,101,55,58),
           (1290,77,49,51),(1322,57,44,47),(1348,46,41,44),(1364,43,38,41)],y)
    z=-9+cos(a)*(front if cos(a)>0 else back)
    if recess:x-=tuck(y,z)
    return np.array([x,y,z])

def shoulder_share(x,y,z):
    # The underside and rear of an armhole are carried up and forward by the arm.
    return .155*exp(-((y-1221)/57)**2-((z+19)/54)**2)*sstep(51,86,abs(x))

def facing_weights(x,y,z):
    a=shoulder_share(x,y,z)
    w={b:v*(1-a) for b,v in tr(y).items()}
    w[7 if x>0 else 31]=a
    return w

def knit():
    # y, half width, front and back planes, remaining angular extent of each panel
    shape=[
      (1061,78,98,-36,90),(1081,79,101,-37,90),(1085,84,108,-40,90),
      (1091,89,113,-43,90),(1099,90,114,-44,90),(1117,85.8,110,-42.5,90),
      (1146,91,115,-46,90),(1160,97,123.7,-49,90),(1176,106,135,-53,90),
      (1201,113,145.2,-58,90),(1214,113,146,-61,90),(1231,112,142,-64,81),
      (1252,106,129,-68,71),(1273,97,106,-70,63),(1308,78,72,-68,61),
      (1333,60,55,-64,64),(1350,49,44,-61,72),(1366,44,39,-55,90)]
    yy=[1063,1077,1081,1084,1087,1092,1099,1107,1118,1129,1141,1152,1161,1170,1181,1193,1204,1214,1220,1228,1239,1251,1263,1275,1287,1299,1311,1323,1334,1344,1353,1361,1366]
    yy=yy[:18]+[scye(pi/2-i*pi/18)[1] for i in range(1,19)]
    part=Part('Bodice / rib knit','Knit','Bodice',.73)
    n=48
    edge=[[],[]]
    lower=[];grids=[[],[]]
    for side in (0,1):
        prev=None
        for j,y in enumerate(yy):
            rx,front,back,angle=profile(shape,y)
            row=[]
            for i in range(n+1):
                if side and y<=1214 and i in (0,n):
                    row.append(lower[j][n-i]);continue
                u=2*i/n-1
                a=side*pi+u*radians(angle)
                rib=cos(i*pi/2)
                plump=.41+.16*sstep(1120,1095,y)-.22*exp(-((y-1167)/33)**2)
                drift=sstep(1165,1087,y)*(.90*sin(a*7+.12*(y-1087))+1.03*cos(10*a+.049*y)+.72*sin(3*a-.16*y))
                d=-rib*plump*(1-sstep(.82,.99,abs(u))*sstep(1160,1214,y))+drift
                if y<1214:
                    x=(rx+d)*sin(a)
                    mid=lerp((front+back)/2,-9,sstep(1060,1212,y))
                    z=mid+((front-mid if side==0 else mid-back)+d)*cos(a)
                else:
                    aa=pi/2-(j-17)*pi/18
                    xe,ye,ze=scye(pi-aa if side else aa,False)
                    ze+=(-1 if side else 1)*1.9*sstep(1354,1364,y)
                    f=(1-cos(u*radians(angle)))/(1-cos(radians(angle)))
                    x=(xe+d)*sin(a)/sin(radians(angle))
                    z=lerp(front if side==0 else back,ze,f)+d*cos(a)
                    # Ease the round armpit into the wider panels below the arm.
                    k=sstep(1214,1259,y)
                    vr=sstep(.1,1,abs(u))**5
                    z-=((ze+9)*f)*(1-k)*(1-vr)
                    hfit=(1214+(j-17)*150/18-y)*(1-abs(u)**4)
                    xc,frontt,backt,_=profile(shape,y+hfit)
                    z+=((frontt-front) if not side else (backt-back))*(1-f)
                if not side:z+=2.1*sin(a*2)**2*sstep(1150,1195,y)*sstep(1280,1220,y)
                h=y-sstep(1310,1364,y)*5.7*cos(a)*(1-u**8)+sstep(1120,1085,y)*1.6*sin(3*a)
                if y>=1214:h+=hfit
                occ=1-.115*(.5+.5*rib)**1.22-.20*sstep(1100,1080,y)-.10*sstep(1353,1364,y)
                x-=np.sign(x)*tuck(h,z)*sstep(39,90,abs(x))
                idx=part.v([x,h,z],facing_weights(x,h,z),occ)
                row.append(idx)
            if side==0:lower.append(row)
            grids[side].append(row)
            if prev:part.bridge(prev,row,(yy[j-1]-1063)/303,(y-1063)/303,ring=False,ui=[(i/n+side)*.5 for i in range(n+1)])
            if y>=1214:
                for s in (0,1):edge[s].append(part.p[row[n if s!=side else 0]])
            prev=row
    # Even out curvature across the panel rows without moving the armhole.
    for _ in range(7):
        P=np.array(part.p)
        for j in range(7,len(yy)-1):
            for side in (0,1):
                for i in range(1,n):
                    r=grids[side]
                    a,b,c=[r[h][i] for h in (j-1,j,j+1)]
                    l,h=P[a],P[c]
                    q=(P[b][1]-l[1])/(h[1]-l[1])
                    part.p[b]=lerp(P[b],lerp(l,h,q),(.24+.13*exp(-((P[b,1]-1174)/59)**2))*sstep(2,7,min(i,n-i)))
    # Relax the two courses beside each groove together at the change of
    # curvature under the arm. Lock the sleeve opening and the collar seam.
    P=np.array(part.p)
    amount=(.16+.19*np.exp(-((np.abs(P[:,0])-88)/36)**2))*np.exp(-((P[:,1]-1188)/58)**4)
    # Keep several courses on the facing's common weight gradient. Smoothing
    # just the second ring can make the rear panel fold as the arm comes down.
    ease=[sstep(3,9,min(i,n-i)) for i in range(n+1)]
    for g in grids:amount[np.array(g)]*=ease
    P=part.course_average(P,amount,4)
    part.p=list(P)
    # Match the course spacing to the curve running past the armhole.
    for f,uv in zip(part.f,part.uv):
        for i,v in enumerate(f):
            u,t=uv[i]
            h=part.p[v][1]
            uv[i]=(u,lerp(t,(h-1063)/303,sstep(1088,1140,h)*sstep(1350,1310,h)))
    for s,pts in enumerate(edge):
        a=len(pts)//2
        path=[scye(-pi/2+i*pi/18)*np.array([s*2-1,1,1]) for i in range(36)]
        pipe('Armscye '+str(s),'Trim',path,(4.25,3.45),lambda j:facing_weights(*path[j]),10,closed=True,ref=(1,0,0),group='Bodice',tile='Armscye')
    collar()

