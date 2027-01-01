p='build.py'
s=open(p).read().replace('import sys,inspect','import sys').replace("a['sparse'].values() if False else ",'')
s=s.replace('vec(np.clip(ao,.12,1)+zero,1,.5)','vec(np.clip(ao,.12,1)+zero,1,.5,1)').replace('js,wt]','np.where(wt>0,js,0),wt]').replace('A(np.round(C*255),5121,normalized=True)','A(np.round(C*255),5121,normalized=True),TANGENT=A(T)').replace('        A=a.attribute','''        # Orthogonal tangent frame, including UV patches cut on the bias.
        tangents=[]
        for chunk,_ in self.chunks:
            tangents.append(chunk[-1])
        T=np.concatenate(tangents)
        A=a.attribute''').replace('        self.chunks.append','''        du,dv=np.gradient(u),np.gradient(v)
        dp,dq=np.gradient(p,axis=(0,1))
        sign=np.sign(du[1]*dv[0]-du[0]*dv[1])
        tan=unit((dq*dv[0][...,None]-dp*dv[1][...,None])*sign[...,None])
        chunk.append(np.concatenate((tan,(s*sign)[...,None]),axis=-1))
        self.chunks.append''').replace('P,N,U,C,J,W,*delta=', 'P,N,U,C,J,W,*delta,T=')
s=s[:s.index('        tangents=[]')]+s[s.index('        A=a.attribute'):]
s=s.replace('144,114','124,98').replace('144,8','124,6').replace('16,118','14,99').replace('52,87','46,75').replace('48,90','40,82').replace('100,36','82,30').replace('112,34','96,28').replace('16,16','13,12').replace('22,34','18,29').replace('104,17','96,13')
s=s.replace('rows=[1192,1115,1038,961]','rows=[1208,1136,1064]')
s=s[:s.index('    u=smooth(1110')]+'''    Y,Z,B,D=profile(y,[
        (605,1067,356,881,300),(740,1060,290,876,169),
        (875,1061,213,874,20),(950,1068,175,902,-83),
        (1000,1066,151,965,-94),(1045,1056,138,1040,-77),
        (1070,1070,135,1070,-75)])
    u=smooth(1070,1030,y)
    v=smooth(1045,867,y)
    h=B+(Y-B)*(front+1)/2
    top=smooth(-.5,1,front)
    h+=v*(3*sin(x*.038+y*.037)+3*sin(y*.065)+top*(10*bell((abs(x)-83)/55)-5*bell(x/39)))
    # Retain thickness on the lap even for the turned-in lower edge.
    forward=D+(Z-D)*(front+1)/2
    return vec(x*(1-.085*v),y+(h-y)*u,z+(forward-z)*u)
'''+s[s.index('\ndef main_coat'):]
s=s.replace('47+4*sin(pi*v)','47+5*sin(pi*v)').replace('x=(r-5)*sin(t)','x=(r-6+27*smooth(.34,.8,cos(t)))*sin(t)').replace('z=10+(r+31)*cos(t)','z=15+(r+39)*cos(t)').replace('1321+62*v','1325+72*v').replace('18*cos(t)','13*cos(t)').replace('1354+49*v','1354+47*v')
s=s.replace('161 if s>0 else 121','134 if s>0 else 108').replace('40 if s>0 else 62','41 if s>0 else 56').replace('1351-','1360-').replace('[(0,80),(.21,106),(.38,121),(.67,153 if s>0 else 130),(1,170 if s>0 else 134)]','[(0,101),(.21,117),(.38,124),(.67,150 if s>0 else 138),(1,168 if s>0 else 154)]').replace('15*u*v','30*u*v').replace('5 if s>0 else -2','11 if s>0 else 5')
s=s.replace('166+roll-63*abs(sin(t))**14','170+roll-84*abs(sin(t))**12').replace('39-228*k**.77-roll','48-243*k**.92-roll').replace('1291+70*v','1285+73*v').replace('hood_at(t,1),5','hood_at(t,1),5*smooth(-.01,.045,np.minimum(t,1-t))+.15')
s=s.replace('x=s*(41+u*43)','x=s*(41+u*43)').replace('2.45,.93','2.25,.93')
s=s.replace('5*smooth(0,.13,np.minimum(u,1-u))-.8','5*smooth(0,.16,np.minimum(u,1-u))+.45').replace('h,4.3','h,5.6')
s=s.replace('[(155,20','[(155,22')
open(p,'w').write(s)
