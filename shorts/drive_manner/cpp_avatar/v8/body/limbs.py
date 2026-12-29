from mesh import *
from hands import remesh
from clothes import scye,shoulder_share

def arm(side):
    s=['L','R'][side]
    u,l,h=7+24*side,8+24*side,9+24*side
    part=Part(s+' / shoulder to fingers','Skin','Neck shoulders arms and hands',.76,tile='arm')
    # Section through the clavicle, deltoid, upper arm, elbow and wrist.
    # x, top, bottom, z_near, z_far
    prof=[
        (12,1365,1225,33,-53),(34,1364,1216,38,-58),
        (47,1359,1214,47,-59),(72,1350,1217,51,-61),(88,1348,1227,46,-60),
        (103,1348,1241,39,-59),(117,1350,1255,32,-59),
        (137,1353,1269,26,-58),(157,1352,1278,21,-57),
        (181,1348,1288,17,-54),(212,1345,1291,15,-51),
        (252,1343,1292,14,-47),(298,1341,1294,10,-44),
        (327.67,1340,1295,8,-43),(343,1341,1294,9,-43),(375,1345.5,1290.5,11,-44),
        (391,1345,1291,10.6,-44),(426,1340,1294,8.4,-41.7),(472,1335,1298.7,5.65,-39),
        (510,1332.9,1301.3,3.8,-37.15),(536,1331.7,1302.2,3.1,-36.3),
        (557.8,1331.15,1302.14,2.75,-36.15)]
    samples=[12,24,34,44,53,62,72,82,91,99,107,114,121,128,136,145,155,166,178,192,207,224,241,259,277,293,305,314,322,327.674,333,341,352,365,378,391,405,420,437,455,473,493,512,530,543,551,J[9,0]]
    rows=[]
    samples=samples[15:]
    for r in range(15):
        t=r/15
        row=[]
        for i in range(40):
            a=tau*i/40
            sa,ca=sin(a),cos(a)
            opening=scye(a)
            opening[0]+=(1.20+1.38*max(0,sa)**6)*(1-t)
            xt=145
            top,bottom,near,far=profile(prof,xt)
            yfinal=(top+bottom)/2-(top-bottom)*.5*sa
            zfinal=(near+far)/2+(near-far)*.5*ca
            x=lerp(opening[0],xt,t)-sin(pi*t)*3.75*max(0,-sa)
            top-=4.5;bottom+=3;near-=3;far+=3
            yfinal=(top+bottom)/2-(top-bottom)*.5*sa
            zfinal=(near+far)/2+(near-far)*.5*ca
            y=lerp(opening[1],yfinal,t)-sin(pi*t)*max(0,-sa)**3*9
            z=lerp(opening[2],zfinal,t)+sin(pi*t)*ca*(1.5+1.6*sa)
            z+=1.2*exp(-((x-79)/27)**2-((y-1336)/6)**2)*max(0,ca)
            inner=sstep(-.05,.775,sa)
            m=lerp(sstep(.25,1,t),t+.112*sin(pi*t),inner)*(.829-.047*sa)
            # Spread the rear deltoid over adjacent rings as the arm swings
            # backwards. Avoid folding the web over itself in the v7 Walk take.
            rear=lerp(sstep(.25,1,t),t,sstep(-.45,.55,sa))*(.829-.047*sa)
            m=lerp(m,rear,.70*sstep(.20,.78,-ca)*sstep(-.58,-.13,sa))
            m+=(1-m)*shoulder_share(*opening)*(1-t)**2
            k=sstep(0,.72,t)
            w={u-1:(1-m)*k,u:m}
            for b,v in tr(y).items():w[b]=v*(1-k)*(1-m)
            ao=1-.15*sstep(.23,0,t)-.065*max(0,sa)
            row.append(part.v([x,y,z],w,ao,.3*t))
        rows.append(row)
    for x in samples:
        top,bottom,near,far=profile(prof,x)
        row=[]
        th=sstep(318,235,x)
        top-=th*(2.1+2.4*sstep(199,145,x))
        bottom+=th*(2+.99*sstep(181,145,x))
        near-=th*(2.55+.45*sstep(195,145,x))
        far+=th*(2.55+.45*sstep(195,145,x))
        for i in range(40):
            a=tau*i/40
            y=(top+bottom)/2-(top-bottom)/2*sin(a)
            z=(near+far)/2+(near-far)/2*cos(a)
            z+=1.1*exp(-((x-82)/25)**2-((y-1338)/6)**2)*max(0,cos(a))
            y-=1.8*exp(-((x-327.7)/12)**2)*max(0,sin(a))**3
            if x<240:
                m=lerp(.829-.047*sin(a),1,sstep(145,181,x))
                t=sstep(30,111,x)
                w={3:(1-t)*(1-m),u-1:t*(1-m),u:m}
            elif x<473:w=blendw(u,l,sstep(280,376,x))
            else:w=blendw(l,h,sstep(530,580,x))
            ao=1-.22*sstep(137,95,x)*(.6+.4*sin(a))-.07*max(sin(a),0)
            tint=.56*exp(-((x-327)/28)**2)+.3*exp(-((x-143)/48)**2)
            row.append(part.v([x,y,z],w,ao,tint))
        rows.append(row)
    part.grid(rows,vs=np.linspace(0,.45,len(rows)))
    remesh(side,part,rows[-1])
    if side:part.reflect()

def leg(side):
    s=['L','R'][side]
    u,l,h=25+24*side,26+24*side,27+24*side
    part=Part(s+' / knee to ankle','Skin','Legs',.8,'leg')
    prof=[(157,97,-4,20,23),(190,97,-4,20.7,25),(238,96,-5,23.6,29.5),
      (279,95,-7,28,34),(327,94,-6,34.6,42),(371,93,-3,37.3,44.5),
      (400,92.5,1,37,43),(451,91,6,33.8,37.5),(475,90.6,8,33.9,37),
      (495,90,11,35.4,39.5),(510,89.5,11,36,40),(536,88,8,37,42),(592,83,6,44,51),(646,79,3,49,57)]
    rows=[]
    for hgt in [159,172,184,195,209,225,243,260,277,295,312,328,345,362,380,399,417,434,449,462,475,484,491,497.216,504,512,523,538,554,573,596,620,646]:
        cx,cz,rx,rz=profile(prof,hgt)
        row=[]
        for i in range(28):
            a=tau*i/28
            x=cx+rx*sin(a)
            z=cz+rz*cos(a)+2.6*max(0,cos(a))**7*exp(-((hgt-497)/21)**2)
            w=blendw(l,u,sstep(422,572,hgt))
            ao=1-.2*sstep(208,180,hgt)-.16*sstep(310,390,hgt)
            row.append(part.v([x,hgt,z],w,ao,.66*exp(-((hgt-495)/44)**2)*(.65+.35*cos(a))))
        rows.append(row)
    part.grid(rows)
    if side:part.reflect()
