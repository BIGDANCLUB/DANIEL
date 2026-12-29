from mesh import *

def power(c,k):
    return (1 if c>=0 else -1)*abs(c)**k

def boot(side):
    label='LR'[side]
    start=len(parts)
    foot=27+24*side
    def pt(a,y,rx,front,back,rise,stiffness=.79):
        c,s=cos(a),sin(a)
        z=(front+back)*.5+(front-back)*.5*power(c,stiffness)
        heel=sstep(54,-16,z)
        h=y+rise*heel
        x=97+power(s,stiffness)*rx*(1-.23*heel*sstep(120,34,y))+sstep(26,130,z)*4
        return np.array([x,h,z])
    def section(name,mat,prof,n=32,fade=False):
        part=Part(label+' / '+name,mat,'Boots',.64,tile=name)
        rows=[]
        for j,args in enumerate(prof):
            row=[]
            for i in range(n):
                a=tau*i/n
                p=pt(a,*args)
                w=blendw(foot-1,foot,1-.86*sstep(116,188,p[1])*sstep(-36,42,j*4))
                if p[1]<50:w=blendw(foot,foot+1,sstep(64,120,p[2])*.82)
                row.append(part.v(p,w,(.63 if fade and j>4 else .95)-.15*exp(-((p[1]-100)/9)**2)))
            rows.append(row)
        part.grid(rows)
        return part,rows
    upper,rows=section('Vamp and shaft','Leather',[
        (9,38,135,-55,40),(14,40,136,-57,40),(21,40.3,135,-57,39),
        (27,39.6,132,-57,38),(32,38.7,125,-57,37),(37,37.4,106,-56,36),
        (42,36,87,-55,34),(51,34.8,72,-53,30),(63,33.2,62,-50,25),
        (76,31.5,53,-48,20),(88,30.8,45,-46,14),(99,29.1,40,-44,9),
        (105,28.4,36,-43,7),(113,30,36,-43,4),(122,28.6,34,-42,1),
        (132,27,33,-41,0),(147,27.8,34,-42,0),(165,28.6,35,-43,0),(184,29.6,36,-44,0)])
    cuff,_=section('Turned boot top','Leather',[(179,29,35,-43,0),(180,30,36.6,-44.6,0),
        (186,30.3,37,-45,0),(188,30,36.5,-44.5,0),(188.7,28.2,35,-43,0),
        (188.2,26.4,33,-41,0),(186,25.8,32,-40,0),(162,25,31,-39,0)],fade=True)
    sole,soleRows=section('Sole','Sole',[(0,37,134,-54,41),(1,40,136,-56,41),
        (3,41.5,137.5,-57.5,41),(6,41.5,137.5,-57.5,41),(8,40.7,137,-57,41)])
    welt,_=section('Welt','Leather',[(7,40,136,-56,41),(8.1,41.9,137.8,-57.8,41),
        (11,41.9,137.8,-57.8,41),(12.5,40,136,-56,41),(12.9,38,134,-54,40)])
    heel,heelRows=section('Block heel','Leather',[(3,23,-9,-51,0,.49),(6,23.3,-9,-51.5,0,.49),
        (23,24,-8,-53,0,.49),(40,25.3,-6,-54,0,.52),(44,25,-6,-54,0,.52)],20)
    tip,tips=section('Heel lift','Sole',[(0,22.7,-10,-51,0,.49),(1,23.5,-9,-51,0,.49),
        (4.5,23.5,-9,-51.6,0,.49),(5,23,-9.4,-51,0,.49)],20)
    for obj,row in [(sole,soleRows[0]),(tip,tips[0])]:
        a=obj.v(np.mean([obj.p[i] for i in row],0),foot,.6)
        for j,k in enumerate(row):
            obj.face([a,row[(j+1)%len(row)],k])
    if side:
        for part in parts[start:]:part.reflect()
