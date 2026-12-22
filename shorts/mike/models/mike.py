"""Olive Henley, selvedge jeans, work boots and the two wrist props."""
from tailor import *
def wrist(w):
    black=mat('Graphite','1b1c21',.37,.23)
    steel=mat('Case','464348',.29,.81)
    dial=mat('Watch face','182126',.15)
    silver=mat('Hands','dfd9c3',.32,.5)
    velvet=textile('Crimson','ae1022')
    for s,side in [(1,'Left'),(-1,'Right')]:
        k=side+'ForeArm'
        h=joint(w.v,side+'Hand')
        axis=norm(joint(w.v,k)-h)
        ctr=h+axis*2.65
        a=norm(np.cross(axis,[0,-1,0]));b=np.cross(axis,a)
        t=np.linspace(0,2*pi,121)[:,None]
        if s==1:
            p=ctr+(4.12+.62*np.sin(13*t))*np.cos(t)*a+(3.36+.51*np.cos(13*t))*np.sin(t)*b+.74*np.cos(16*t)*axis
            tube('Red hair tie',p,1.09+.33*np.cos(14*t[:,0]),velvet,k,8,sub=1)
            tube('Elastic',ctr+4.02*np.cos(t)*a+3.28*np.sin(t)*b,.46,velvet,k)
        else:
            line=ctr+3.86*np.cos(t)*a+3.37*np.sin(t)*b
            solid(grid('Watchband',np.stack([line+axis*r for r in (-1.51,1.51)]),black,bind=k),.38)
            b=norm(-.68*a-.735*b)
            a=np.cross(b,axis)
            basis=np.stack([a,axis,b])
            c=ctr+3.35*b
            for r,h,z,m in [(2.72,.62,.05,black),(2.47,.38,.51,steel),(2.12,.15,.83,dial)]:
                ball('Chronograph',c+b*z,[r,r,h],m,k,28,basis)
            for j in range(12):
                d=cos(j*pi/6)*a+sin(j*pi/6)*axis
                tube('Hour mark',[c+b*.96+d*i for i in (1.64,1.91)],.081,silver,k,5)
            for d in (axis*1.27-a*.81,-a-.36*axis):
                tube('Hand',[c+b,c+b+d],.085,silver,k,5)
def boots(w,leather,metal):
    rubber=mat('Treads','211c1b',.67,bump=.36)
    cord=mat('Waxed laces','a8744a',.6)
    for s,key in [(1,'LeftFoot'),(-1,'RightFoot')]:
        x,y,_=joint(w.v,key)
        foot=[[x,y-6,0,6.05,14.12],[x,y-6,.17,6.47,14.5],[x,y-6,2.77,6.5,14.62],[x,y-6,3.28,6.22,14.51]]
        grid('Outsole',rings(foot),rubber,bind=key)
        for a in np.arange(-17,6,2.35):
            width=12.7*np.sqrt(1-((a+6)/14.5)**2)
            rounded('Tread',[x,y+a,1],[width,1.64,2],rubber,key,.23)
        rows=foot[2:]+[[x,y-6,3.46,6.15,14.27],[x,y-6,5.91,6.01,14.12],[x,y-5.5,7.72,5.84,13.4],[x,y-2,9.25,5.33,9.31],[x,y-.48,11.5,5.04,6.67],[x,y,15,4.9,5.94],[x,y,18,4.71,5.41],[x,y,21,4.34,4.61],[x,y,22,.1,.2]]
        p=rings(rows)
        grid('Lace up',p,leather,bind=key,sub=1)
        tube('Welt',np.vstack([p[2],p[2,:1]]),.14,cord,key,6)
        if not w.main:continue
        def eye(i,s):
            return np.array([x+s*2.13,y-6.1-5.8*np.exp(-.8*i),8.9+i*1.42])
        for i in range(6):
            for j in [-1,1]:
                a=eye(i,j)
                ball('Eyelet',a,.37,metal,key,10)
                if i<5:
                    b=eye(i+1,-j)
                    tube('Lace',spline([a,(a+b)*.5+[0,-.72,.04],b],7),.127,cord,key,6)
        for j in [-1,1]:
            tube('Facing',np.array([eye(i,j) for i in range(6)])+[j*.72,.47,0],.28,leather,key)

def outfit(w):
    import jersey
    olive=textile('Olive jersey','413b2b')
    jersey.knit(olive)
    denim=textile('Indigo','141e34')
    # Denim is matte. A fine mottled yarn breaks up the broad thigh fade.
    param(denim,'Roughness',.78)
    param(denim,'Specular IOR Level',.24)
    nt=denim.node_tree
    bs=nt.nodes['Principled BSDF']
    fleck=nt.nodes.new('ShaderNodeTexNoise')
    fleck.inputs['Scale'].default_value=273
    fleck.inputs['Detail'].default_value=2.5
    nt.links.new(nt.nodes['Texture Coordinate'].outputs['Object'],fleck.inputs[0])
    yarn=nt.nodes.new('ShaderNodeMapRange')
    yarn.inputs['From Min'].default_value=.27
    yarn.inputs['From Max'].default_value=.75
    yarn.inputs['To Min'].default_value=.74
    yarn.inputs['To Max'].default_value=1.64
    nt.links.new(fleck.outputs[0],yarn.inputs[0])
    mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=1
    nt.links.new(bs.inputs[0].links[0].from_socket,mix.inputs[1])
    nt.links.new(yarn.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],bs.inputs[0])
    leather=mat('Walnut','56382b',.51,bump=.42)
    metal=mat('Pewter','a09a8f',.36,.73)
    thread=mat('Topstitch','a67745',.71)
    shadow=mat('Piping','302c1d',.65)
    placket,pants=foundation(w,olive,denim)
    z,x=np.meshgrid(np.linspace(141.97,152.59,32),np.linspace(-1.5,1.5,6),indexing='ij')
    q=placket(x,z,off=.19)
    solid(grid('Placket',q,olive,False,bind=w.near(q)),.19)
    for line in [q[:,0],q[:,-1],q[0]]:
        seam(w,line,.069,shadow)
    # The unfastened top folds apart around the opening.
    for sign in [-1,1]:
        u,s=np.meshgrid(np.linspace(0,1,7),np.linspace(0,1,28))
        x=sign*(.21+1.65*s+u*1.37)
        z=149.87+s*(6.24-.45*u)
        lap=placket(x,z,off=.31+.19*s+.098*u)
        solid(grid('Open tab',lap,olive,False,flip=sign<0,bind=w.near(lap)),.137)
        seam(w,lap[:,0],.047,shadow,'Fold stitch')
        seam(w,lap[:,-1],.039,shadow,'Fold stitch')
    seam(w,placket(np.linspace(1.53,2.43,11),153.88,off=.6),.096,shadow,'Buttonhole')
    for x,z in [(.14,144.24),(.14,149.03),(-1.89,153.97)]:
        pos=placket(x,z,off=.45 if x>0 else .64)
        for r,a,m in [(.69,.0,shadow),(.58,-.125,leather),(.24,-.205,metal)]:
            ball('Button',pos+[0,a,0],[r,.122,r],m,'Spine2')
    for s in [-1,1]:
        # Unbranded rear patch with a single horizontal bar, no curved motif.
        xx,zz=np.meshgrid(np.linspace(4.2,16.8,13)*s,np.linspace(87,100.3,16))
        p=pants(xx,zz,1,.18)
        solid(grid('Patch pocket',p,denim,False,flip=s==1,bind=w.near(p)),.13)
        for line in [p[:,0],p[:,-1],p[0],p[-1],p[-3]]:
            seam(w,line+[0,.06,0],.077,thread)
        t=np.linspace(0,1,24)
        for h in (0,.34):
            seam(w,pants(s*(9+8*t),104-5*np.sin(t*pi/2)+h,-1,.13),.066,thread)
        ball('Rivet',pants(9*s,104,-1,.12),.26,metal,'Hips')
    for side in (-1,1):
        z=np.linspace(17.4,104,122)
        p=np.stack([np.interp(z,[17,24,37,52,66,80,92,104],[24.35,24.51,25.01,22.12,21.33,22.44,22.23,19.74])*side,np.interp(z,[17,34,55,80,104],[-1,.66,-2.35,-3.77,-2.67]),z],1)
        denim_mesh=bpy.data.objects['Denim'].data
        tree=__import__('mathutils').bvhtree.BVHTree.FromPolygons([v.co*100 for v in denim_mesh.vertices],[list(f.vertices) for f in denim_mesh.polygons])
        edge=np.array([tree.ray_cast((side*30,y,z),(-side,0,0))[0] or q for q in p for x,y,z in [q]])
        seam(w,edge,.096,denim,'Outseam')
        seam(w,edge+[.041*side,0,0],.037,thread,'Selvedge')
    seam(w,pants([0]*24,np.linspace(92,105,24),1,.14),.11,thread)
    seam(w,pants(spline([[.1,91],[1.6,92],[2,95],[2,104]],26)[:,0],np.linspace(91,104,26),-1,.11),.081,thread)
    t=np.linspace(0,2*pi,81)
    p=np.stack([ellipse(t,19.6-.19*(z-105),14.99-.073*(z-105),-3.26-.21*(z-105),z) for z in (104.3,104.6,108.3,108.6)])
    # Fit the back of the belt to the actual waist, retaining a rounded front.
    p[:,:,1]+=np.maximum(0,-np.cos(t))[None,:]**.69*(1.04+1.18*np.sin(t)[None,:]**2)
    p[:,:,0]*=1+.039*np.maximum(0,-np.cos(t))[None,:]
    solid(grid('Belt',p,leather,bind='Hips'),1.02)
    for row in [p[0],p[-1]]:
        inner=row.copy();inner[:,:2]*=.81
        grid('Lining',[row,inner],leather,bind='Hips')
    for a in (-2.57,-1.31,-.64,.64,1.31,2.57,pi):
        line=ellipse(a,19.42,14.68,-3.65,106.42)
        line[1]+=max(0,-cos(a))**.69*(1.07+1.16*sin(a)**2)
        line[0]*=1+.041*max(0,-cos(a))
        rounded('Keeper',line,[1.63,1.94,5.12],denim,'Hips',.25)
    c=np.array([0,-18.49,106.38])
    for dy,dz,dx,lx,lz in [(0,-2.22,0,6,.47),(0,2.22,0,6,.47),(0,0,-3,.48,4.75),(0,0,3,.48,4.75),(-.21,0,-1.3,3.72,.32)]:
        rounded('Buckle',c+[dx,dy,dz],[lx,.85,lz],metal,'Hips')
    boots(w,leather,metal)
    wrist(w)
