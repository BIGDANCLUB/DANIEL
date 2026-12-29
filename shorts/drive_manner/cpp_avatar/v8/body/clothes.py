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
                row.append(part.v([x*sin(a),h,-9+z*cos(a)],tr(h),.60 if j>5 and mat=='Trim' else .97))
            rows.append(row)
        part.grid(rows)
def scye(a):
    y=1289-75*sin(a)
    x,front,back=profile([(1214,113,62,63),(1228,111.5,59,62),(1255,101,55,58),
           (1290,77,49,51),(1322,57,44,47),(1348,46,41,44),(1364,43,38,41)],y)
    z=-9+cos(a)*(front if cos(a)>0 else back)
    return np.array([x,y,z])

def knit():
    # y, half width, front and back planes, remaining angular extent of each panel
    shape=[
      (1061,78,98,-36,90),(1081,79,101,-37,90),(1085,84,108,-40,90),
      (1091,89,113,-43,90),(1099,90,114,-44,90),(1117,85.8,110,-42.5,90),
      (1146,91,115,-46,90),(1160,97,124,-49,90),(1176,107,137,-53,90),
      (1201,113.5,146,-58,90),(1214,113,146,-61,90),(1231,112,143,-64,81),
      (1252,106,129,-68,71),(1273,97,106,-70,63),(1308,78,72,-68,61),
      (1333,60,55,-64,64),(1350,49,44,-61,72),(1366,44,39,-55,90)]
    yy=[1063,1077,1081,1084,1087,1092,1099,1107,1118,1129,1141,1152,1161,1170,1181,1193,1204,1214,1220,1228,1239,1251,1263,1275,1287,1299,1311,1323,1334,1344,1353,1361,1366]
    yy=yy[:18]+[scye(pi/2-i*pi/18)[1] for i in range(1,19)]
    part=Part('Bodice / rib knit','Knit','Bodice',.73)
    n=48
    edge=[[],[]]
    lower=[]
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
                plump=.75+.42*sstep(1120,1095,y)
                drift=sstep(1165,1087,y)*(.8*sin(a*8+.13*(y-1087))+1.35*cos(12*a+.066*y))
                d=-rib*plump+drift
                if y<1214:
                    x=(rx+d)*sin(a)
                    mid=lerp((front+back)/2,-9,sstep(1100,1214,y))
                    z=mid+((front-mid if side==0 else mid-back)+d)*cos(a)
                else:
                    aa=pi/2-(j-17)*pi/18
                    xe,ye,ze=scye(pi-aa if side else aa)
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
                occ=1-.11*max(0,rib)-.20*sstep(1100,1080,y)-.10*sstep(1353,1364,y)
                idx=part.v([x,h,z],tr(h),occ)
                row.append(idx)
            if side==0:lower.append(row)
            if prev:part.bridge(prev,row,(yy[j-1]-1063)/303,(y-1063)/303,ring=False,ui=[(i/n+side)*.5 for i in range(n+1)])
            if y>=1214:
                for s in (0,1):edge[s].append(part.p[row[n if s!=side else 0]])
            prev=row
    for s,pts in enumerate(edge):
        a=len(pts)//2
        path=[scye(-pi/2+i*pi/18)*np.array([s*2-1,1,1]) for i in range(37)]
        pipe('Armscye '+str(s),'Trim',path,(4.25,3.45),lambda j:tr(path[j][1]),10,ref=(1,0,0),group='Bodice',tile='Armscye')
    collar()

def skirt():
    cloth=Part('Skirt / pressed pleats','Skirt','Skirt',.73)
    profileSk=[(0,79,103,-42),(16,88,107,-49),(42,101,112,-65),(85,120,121,-83),(142,137,132,-101),(230,158,147,-120),(400,197,180,-156),(580,241,212,-198),(672,264,230,-221)]
    n=14
    def skirtpoint(dist,k,i):
        r,f,b=profile(profileSk,dist)
        t=dist/672
        # One pressed valley, two rounded shoulders and a long, slightly bowed panel.
        off=[0,.053,.128,.156,.233,.38,.55,.71,.842,.87,.945][i]
        depth=[1,.9,.095,.026,.009,0,0,.012,.027,.10,.9][i]
        off=off+(.5-off)*(.27*(1-t))*int(i in (2,3,8,9))*(-.88)
        a=tau*(k+off+.07)/n
        d=(1.9+34*t**.78)*(depth)+(.6+1.3*t)*sin(4*a+1.2*t)
        x=sin(a)*(r-d)
        z=(f+b)/2+cos(a)*((f-b)/2-d)
        h=1062-dist+(19+11*sin(a)**2+11*depth+2.6*cos(5*a))*t**2
        return [x,h,z],1-depth*(.3+.44*sstep(4,350,dist))-.29*sstep(30,7,dist),a
    rows=[]
    for d in [0,8,19,35,53,78,110,149,193,242,295,351,407,465,518,568,609,639,656,666,672]:
        row=[]
        for k in range(n):
            for i in range(11):
                p,ao,a=skirtpoint(d,k,i)
                row.append(cloth.v(p,0,ao))
        rows.append(row)
    cloth.grid(rows,flip=True)

def belt():
    part=Part('Belt / strap','Belt','Belt',.78)
    rows=[]
    for y,x,z in [(1052,81,72),(1052,84,75.5),(1053,85,77),(1056,85,77),(1077,85,77),(1080,85,77),(1081,84,76),(1081,81,72)]:
        rows.append([part.v([x*sin(a),y-1.1*cos(a),32+z*cos(a)],tr(y)) for a in np.arange(64)*tau/64])
    part.grid(rows,close=True)
    path=[]
    for j in range(4):
        a=j*pi/2
        for k in range(5):
            q=a+k*pi/8
            path.append([(1 if j in (0,3) else -1)*12.65+2*cos(q),1065+(1 if j<2 else -1)*11.3+2*sin(q),112])
    pipe('Buckle / gilt frame','Metal',path,(2.35,1.8),tr(1065),8,True,group='Belt')
    pipe('Buckle / tongue','Metal',[[-15,1065,112],[-9,1065,114],[-1,1065,113],[1,1065,109]],1.05,tr(1065),8,group='Belt')
    for k,a in enumerate([-.72,.72,1.78,-1.78,2.68,-2.68]):
        p=Part('Keeper '+str(k),'Belt','Belt',.5,tile='Keeper')
        rows=[]
        for y,d in [(1049,-3),(1049,2),(1053,4),(1079,4),(1083,2),(1083,-3)]:
            rows.append([p.v([(85+d)*sin(a+t),y,(77+d)*cos(a+t)+32],tr(y)) for t in [-.079,-.063,.063,.079]])
        p.grid(rows,ring=False)
