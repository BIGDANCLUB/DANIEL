"""Generate the three RHD production vehicles. Work in the closed pose in world space."""
import argparse
from mesh import *
from body import exterior
from wheels import running
from cabin import interior
from detail import front,rear
class Car:
    def __init__(self,name):
        self.name=name
        self.v=v=name=='van'
        self.W,self.F,self.H=(.945,2.49,1.937) if v else (.737,1.69,1.717)
        self.R,self.track,self.fw,self.rw,self.tire=(.369,.809,1.535,-1.465,.242) if v else (.286,.642,1.028,-1.161,.168)
        self.sill,self.cut=(.170,.265) if v else (.158,.211)
        # A and D pillar ends at belt and roof, B and C at their bases
        self.a0,self.a1,self.b,self.c,self.d0,self.d1,self.hinge=(1.53,.685,-.205,-1.465,-2.277,-2.172,1.059) if v else (1.005,.586,-.215,-1.052,-1.502,-1.427,.662)
        self.nose=self.F-(.405 if v else .329)
        self.tail=-self.F+(.213 if v else .188)
        self.seatX,self.hipY,self.hipZ=(.438,.759,.175) if v else (.338,.704,.048)
        self.wheel=np.array([-self.seatX,1.114882,.660294] if v else [-self.seatX,1.00295,.455475])
        self.wr=.173529 if v else .172008
        self.tilt=.296 if v else .343798
        self.floor=.325 if v else .258
        self.seats=[]
    def belt(self,z):
        if self.v:
            return 1.151+.088*ease((1.54-z)/3.83)-.114*ease((z-1.32)/1.08)-.025*ease((-z-1.85)/.59)
        return .992+.044*ease((1.-z)/2.5)-.082*ease((z-.963)/.655)-.018*ease((-z-1.25)/.41)
    def top(self,z):
        return self.H-(.090 if self.v else .105)-.026*((z+.64)/(1.94 if self.v else 1.49))**2
    def upper(self,s,z,t,out=0):
        y=mix(self.belt(z),self.top(z),t)
        return (s*(self.x(z,self.belt(z))-(.053*t+.061*t*t if self.v else .018*t+.04*t*t)-.026*ease((t-.849)/.151)-.019*ease((z-self.a1+.328)/.418)*ease(t)-.019*ease((self.d1+.274-z)/.32)*ease(t)+out),y,z)
    def x(self,z,y):
        # Shoulder, pressed waist, return, lower swage and wheel flare.
        v=self.v
        h=self.belt(z)
        k=(y-self.sill)/(h-self.sill)
        if v:
            side=[(0,.05),(.042,.021),(.091,.015),(.136,.018),(.184,.039),(.225,.045),(.315,.04),(.49,.024),(.645,.012),(.75,.009),(.815,.01),(.874,.006),(.909,.007),(.954,.018),(1,.047)]
        else:
            side=[(0,.05),(.05,.028),(.12,.021),(.19,.022),(.265,.032),(.49,.018),(.68,.009),(.789,.006),(.858,.009),(.911,.007),(1,.032)]
        r=min(hypot(z-w,max(0,y-self.R)) for w in (self.fw,self.rw))
        flare=(1-ease((r-self.R-.05)/(.16 if v else .105)))*ease((.925-k)/.245)
        return self.W-mix(curve(side,k),.0015+.005*ease((.39-k)/.2),flare)
    def side(self,s,z,k,out=0):
        y=mix(self.sill,self.belt(z),k)
        return (s*(self.x(z,y)+out),y,z)
    def face(self,s,u,y,back=False,depth=0):
        # Constant parameter along a wraparound bumper, continuing into the fenders.
        z0=self.tail if back else self.nose
        x=self.x(z0,y)
        v=self.v
        if back:
            bow=.056 if v else .066
            d=curve([(.13,.078),(.22,.044),(.32,.008),(.48,0),(.56,.034),(.59,.051),(.81,.043),(1.05,.036),(1.3,.06)],y)
            radius=.19 if v else .168
        elif v:
            bow=.129
            d=curve([(.15,.016),(.202,0),(.226,.02),(.475,.043),(.694,.055),(.827,.049),(.972,.067),(1.08,.100)],y)
            radius=.273
        else:
            bow=.086
            d=curve([(.13,.083),(.206,.027),(.35,0),(.466,.004),(.557,.063),(.779,.079),(.885,.099),(.94,.136)],y)
            radius=.178
        k=max(0,1-(1-u)*x/radius)
        recess=(self.F-d-bow-abs(z0))*(1-sqrt(max(0,1-k*k)))
        return (s*u*x,y,(-1 if back else 1)*(self.F-d-bow*u*u-recess+depth))
    def at(self,s,x,y,out=0,back=False):
        return self.face(s,x/self.x(self.tail if back else self.nose,y),y,back,out)
    def glass(self,s,u,t,back=False,out=0):
        z=mix(self.d0,self.d1,t) if back else mix(self.a0,self.a1,t)
        x,y,z=self.upper(s,z,t)
        rise=1-u**2.65
        bow=(.101-.023*t if back else .186-.029*t) if self.v else (.080-.016*t if back else .123-.028*t)
        # Shallow vertical camber near the centre of the large front screen.
        if self.v and not back:bow+=.021*4*t*(1-t)
        return (x*u,y+rise*mix(.03 if back else .022,.056,t),z+(-1 if back else 1)*(rise*bow+out))
    def spec(self):
        return {'size_m':[self.W*2,self.H,self.F*2],'body_width_excludes_mirrors':True,
            'floor_y':self.floor,'driver_hip':[-self.seatX,self.hipY,self.hipZ],'seats':self.seats,
            'steering_center':self.wheel.tolist(),'steering_axis':[0,-sin(self.tilt),cos(self.tilt)],
            'steering_radius':self.wr,'driver_door':{'node':'Door_R','axis':[0,1,0],'pivot':[-self.W+.052,self.cut,self.hinge],'open_degrees':62},
            'wheels':{'radius':self.R,'steer_nodes':['Steer_FR','Steer_FL'],'spin_nodes':['Roll_FR','Roll_FL','Roll_RR','Roll_RL'],
            'centers':{a+b:[s*self.track,self.R,z] for a,z in [('F',self.fw),('R',self.rw)] for b,s in [('R',-1),('L',1)]}}}
def palette(c):
    v=c.v
    paint='080c12' if v else ('7adcbc' if c.name=='kei_mint' else 'ffc331')
    mat('Body',paint,.48 if v else .19,.172 if v else .258,1,.032 if v else .082)
    mat('Roof',paint if v else 'fff7e9',.49 if v else .21,.21,1,.074)
    mat('Piano','0d1016',.32,.19,.9,.076)
    mat('Chrome','edeff4',1,.109,.2,.095)
    mat('Machine','bcc3ce',.95,.195,.45,.13)
    mat('Satin','92959e',.82,.32)
    mat('Shadow chrome','636b79',.94,.185,.34,.14)
    mat('Graphite','20232a',.62,.3,.35)
    mat('Seal','121519',.03,.61)
    mat('Well','0c0d10',.01,.84)
    mat('Void','040508',0,.96)
    if v:
        mat('Black nickel','343d46',.94,.138,.41,.074)
        mat('Bright edge','f7f8ff',1,.075,.3,.032)
        mat('Lamp shell','080c10',.49,.267,.92,.06)
        mat('Optical glass','1c2940',.4,.109,1,.037)
        mat('Projector','afcee4',.5,.18,1,.11,1,.27)
    mat('Glass','142535' if v else '354849',.095,.084,.99,.042,.417 if v else .344)
    mat('Privacy','101927' if v else '192832',.20,.097,.9,.055,.86 if v else .69)
    mat('Windshield','0a1823' if v else '33444e',.16 if v else .08,.048 if v else .068,1 if v else .97,.026 if v else .038,.608 if v else .302)
    mat('LED','deefff',.15,.18,.48,.074,1,1.05)
    mat('Ribbon','e0edff',.12,.18,.48,.074,1,.41)
    mat('Lens','5273a2' if v else '92afcf',.36,.095,1,.04,.192 if v else .26)
    mat('Crystal','6984a9',.68,.155,.9,.057)
    mat('Amber','ff7f12',.4,.26,.8,.075,1,.07)
    mat('Ruby','a20815',.32,.225,.86,.083,1,.045)
    mat('Garnet','480511',.46,.174,.93,.061)
    mat('TailLED','ff1920',.24,.21,.74,.063,1,.42)
    mat('Plate','f1f1ed' if v else 'ffbf16',.19,.33,.25,.17)
    mat('Mirror','b6c5d1',1,.041)
    mat('Sidewall','292a2d',.01,.615,norm='Pebble',scale=.13)
    mat('Rubber','17191c',.015,.76)
    mat('Tread','202125',0,.81,norm='Sipes',scale=.84)
    mat('Rotor','898886',.87,.38)
    mat('Trim','1e1d22' if v else '393639',0,.52,norm='Pebble',scale=.29)
    mat('Hide','332e32' if v else 'af7852',0,.52,norm='Pebble',scale=.4)
    mat('Fabric','554d4b' if v else 'ead8b8',0,.78,norm='Weave',scale=.35)
    mat('Liner','39393e' if v else 'b3aca2',0,.86)
    mat('Thread','ccad83' if v else 'fce8cd',0,.73)
    mat('Plinth','222128',.05,.49)
    mat('Fascia','39251e' if v else 'fff0d5',.18,.31,.66,.15)
    mat('LCD','09101b',.23,.24,.34)
    mat('Indicator','72d6ff',.1,.32,.1,.1,1,.55)
    mat('Tick','d7e3eb',.12,.32,.1,.1,1,.64)
def textures(scene):
    def normal(name,h,strength):
        x,y=[(np.roll(h,1,i)-np.roll(h,-1,i))*strength for i in [1,0]]
        scene.texture(name,128+126*unit(np.stack([x,-y,np.ones_like(h)],-1)))
    rng=np.random.default_rng(45)
    grain=rng.normal(0,1,(256,256))
    normal('Pebble',grain+sum(np.roll(grain,i,j) for i in (-1,1) for j in range(2))*.42,.26)
    y,x=np.mgrid[:256,:256]*pi/4
    normal('Weave',np.cos(2*x)+np.sin(2*y)+np.sin(x+y)*1.6+grain*.34,.46)
    y,x=np.mgrid[:128,:2048]
    a=((x-1024+8*np.sin(y*pi/32))%32)/32
    normal('Sipes',np.maximum(0,1-np.abs(a-.5)*10)+rng.normal(0,.08,a.shape),1.65)
def build(name,bake):
    c=Car(name)
    scene=init()
    textures(scene)
    palette(c)
    part('Car')
    exterior(c)
    front(c)
    rear(c)
    running(c,scene)
    interior(c)
    spec=c.spec()
    spec['wheels']['steering_range_deg']=[-25,25]
    spec['wheels']['forward_roll_axis']=[1,0,0]
    spec['steering_node']='SteeringWheel'
    for seat in spec['seats']:
        for k in ['hip','cushion_top']:seat[k]=[round(d,6) for d in seat[k]]
    spec['seats'].sort(key=lambda a:a['row'])
    scene.extras['Car']=spec
    grp=scene.pack()
    from finish import final_form,clear_wells
    final_form(c,grp)
    clear_wells(c,grp)
    spec['mesh']=scene.glb('out/'+name+'.glb',bake,grp)
    spec['mesh']['unique_triangles']=sum(len(f) for p,n,f,uv in grp.values())
    spec['mesh']['unique_vertices']=sum(len(p) for p,n,f,uv in grp.values())
    print('done',name,flush=True)
    return spec
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('models',nargs='*')
    parser.add_argument('--draft',action='store_true')
    args=parser.parse_args()
    file=Path('out/seats.json')
    doc=json.loads(file.read_text()) if file.exists() else {'units':'m','up':'+Y','forward':'+Z','right':'-X','origin':'ground at body center','cars':{}}
    for name in (args.models or ['van','kei_mint','kei_yellow']):
        doc['cars'][name]=build(name,not args.draft)
        file.write_text(json.dumps(doc,indent=2)+'\n')
