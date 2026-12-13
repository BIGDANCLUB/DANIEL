"""Four parking bays, café, counter service and the last crème caramel."""
import sys
from math import sin, cos, pi, tau
from random import Random
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
import stage as S
from stage import box,pipe,ring,lathe,oval,paint,mesh,empty

def palette():
    for name,h in {
        'Road':'505665','Concrete':'cfc8b7','Marking':'fffbea','Cloud':'f0faff','Cloud shade':'c9d9ee',
        'Curb':'a7a7ac','House':'efd8b5','Brick':'ac5741','Slate':'35485c','Pale blue':'95c5d8',
        'Fern':'598b35','Leaf':'89b93f','Lime':'bed754','Ivy':'255839','Trunk':'76503b','Pink':'ff8f82',
        'Painted wood':'19615c','Canvas':'13776b','Linen':'fff2d5','Walnut':'774329','Oak':'c58852',
        'Panel':'975939','Tile':'f5d8a9','Espresso':'3e2525','Chalk':'284842','Cloth':'e3ecf8',
        'Apron':'144644','Bow':'a02b26','Hair':'3b2227','Hair sheen':'632f26',
        'Staff skin':'ffd1a4','Blush':'ec886f','Ink':'261829','Mouth':'7b242c','White':'fffdf9'
    }.items():paint(name,h)
    paint('Cafe glass','82d1f0',.16,.16,alpha=.095)
    paint('Glass rim','b9ebf6',.18,.24,alpha=.55)
    paint('Distant windows','5a89a0',.36,.25)
    paint('Brass','edab42',.66,.24)
    paint('Lamp light','ffca77',glow=1.5)
    paint('Ceramic','fff4e3',.03,.2,coat=.4)
    paint('Metal','e7eefc',.88,.13)
    paint('Custard','ffc34e',0,.33,.12,coat=.35)
    paint('Caramel','9d330b',.08,.19,.08,coat=.58)
    paint('Cherry','e90826',.08,.16,.15,coat=.75)
    paint('Cream swirl','fffae2',.02,.34)
    # Fine grain for the tarmac and elongated grain for the wood.
    for key,h,scale in [('Road','353d49',92),('Oak','a36137',4),('Panel','6c3729',5)]:
        m=S.materials[key]
        tree=m.node_tree
        def new(t,x,y):
            no=tree.nodes.new('ShaderNode'+t)
            no.location=(x,y)
            return no
        link=tree.links.new
        co=new('TexCoord',-1160,0)
        mp=new('VectorMath',-950,0)
        mp.operation='MULTIPLY'
        mp.inputs[1].default_value=(1,1,1) if key=='Road' else (1,14,17)
        link(co.outputs['Object'],mp.inputs[0])
        noise=new('TexNoise',-714,0)
        link(mp.outputs[0],noise.inputs[0])
        noise.inputs['Scale'].default_value=scale
        ramp=new('ValToRGB',-462,0)
        link(noise.outputs[0],ramp.inputs[0])
        ramp.color_ramp.elements[0].color=S.color(h)
        ramp.color_ramp.elements[1].color=m.diffuse_color
        link(ramp.outputs[0],tree.nodes.get('Principled BSDF').inputs['Base Color'])

def sign(name,x,y,z,w,lines,fg='#983221',bg='#fff8e2'):
    # Rasterise once and pack. No dependency on Japanese fonts in Blender or Colab.
    im=Image.new('RGB',(1440,842),bg)
    dr=ImageDraw.Draw(im)
    dr.rounded_rectangle((22,22,1417,819),37,outline=fg,width=12)
    for j,line in enumerate(lines):
        size=min(1270//len(line),324 if len(lines)==2 else 510)
        font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc',size)
        l,t,r,b=font.getbbox(line)
        dr.text((720-(l+r)/2,421+(j-(len(lines)-1)/2)*359-(t+b)/2),line,font=font,fill=fg if j or len(lines)==1 else '#3c2a24')
    path=S.WORK/(name+'.png')
    im.save(path)
    image=bpy.data.images.load(str(path))
    image.pack()
    mat=paint(name,'ffffff')
    tr=mat.node_tree
    tex=tr.nodes.new('ShaderNodeTexImage')
    tex.image=image
    tex.location=(-655,100)
    bs=tr.nodes['Principled BSDF']
    tr.links.new(tex.outputs[0],bs.inputs['Base Color'])
    tr.links.new(tex.outputs[0],bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=.35
    bs.inputs['Roughness'].default_value=.8
    root=S.parent
    node=empty(name+' board',(x,y,z))
    S.parent=node
    h=w*842/1440
    box('Wood frame',(0,.022,0),(w+.047,.044,h+.047),'Walnut',.014)
    o=mesh(name,[(-w/2,-.003,-h/2),(w/2,-.003,-h/2),(w/2,-.003,h/2),(-w/2,-.003,h/2)],[(0,1,2,3)],mat)
    uv=o.data.uv_layers.new()
    for i,p in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=p
    S.parent=root
    return node

def tree(x,y,s,rng):
    pipe('Zelkova',[(x,y,0),(x+.082*s,y,1.5*s),(x,y,3.27*s)],[.174*s,.125*s,.06*s],'Trunk')
    for i in range(9):
        a=i*2.4
        ox,oy=x+s*1.16*cos(a),y+s*1.16*sin(a)
        z=(2.7+.107*i)*s
        pipe('Branch',[(x,y,z-1.34*s),(.39*x+.61*ox,.47*y+.53*oy,z-.62*s),(ox,oy,z)],[.084*s,.056*s,.019*s],'Trunk',7)
        for j in range(3):
            oval('Crown',(ox+rng.uniform(-.38,.38)*s,oy+rng.uniform(-.38,.38)*s,z+j*.38*s),(.89*s,.83*s,.74*s),rng.choice([['Fern','Ivy'],['Leaf','Fern'],['Leaf','Lime']][j]),9,6,(.29,.37,a),False)
    oval('Canopy',(x,y,4.32*s),(1.35*s,1.4*s,1.04*s),'Leaf',12,7,smooth=False)
    # Clusters of sunlit leaves around the silhouette.
    for mat in ['Fern','Leaf','Lime']:
        verts=[];faces=[]
        for i in range(280):
            a=rng.random()*tau
            b=rng.uniform(-.62,1.17)
            r=rng.uniform(1.98,2.39)*s
            pos=Vector((x+r*cos(a)*cos(b),y+r*sin(a)*cos(b),3.61*s+r*sin(b)*.78))
            d=Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-.9,.68)))*.15*s
            e=Vector((-d.y,d.x,.022))*.44
            faces.append(tuple(range(len(verts),len(verts)+4)))
            verts.extend((pos-d,pos+e,pos+d,pos-e))
        mesh('Leaf spray',verts,faces,mat)

def street():
    rng=Random(86)
    S.layer('Street')
    box('Asphalt',(0,-3,-.092),(120,95,.18),'Road')
    for x in [-5,-2.5,0,2.5,5]:
        box('Bay line',(x,-.23,.002),(.092,5.94,.007),'Marking')
    for x in [-3.75,-1.25,1.25,3.75]:
        for u in (-.67,.67):
            box('Wheel stop',(x+u,2.50,.069),(.55,.164,.142),'Curb',.033)
            box('Reflector',(x+u,2.413,.079),(.21,.008,.044),'Lamp light')
    for x in (-6.05,6.05):
        box('Flower bed',(x,0,.156),(1.42,6,.312),'Concrete',.063)
        for j in range(15):
            oval('Shrub',(x,j*.396-2.82,.558),(.647,.36,.39),rng.choice(['Fern','Leaf','Ivy']),10,6,smooth=False)
            for k in range(3):
                oval('Azalea',(x+rng.uniform(-.57,.57),j*.4-2.82,rng.uniform(.75,.94)),(.101,.092,.088),rng.choice(['Pink','Linen']),8,5)
        for y in [-1.87,2.22]:
            tree(x,y,rng.uniform(.91,1.18),rng)
    for i in range(22):
        x=(i-10.5)*.94
        box('Walkway',(x,3.633,.06),(.936,1.55,.12),'Concrete',.008)
        box('Kerb',(x,2.816,.056),(.928,.158,.112),'Curb',.009)
    for i in range(9):
        x=(i-4)*3.55
        box('Road dash',(x,-11,.005),(1.82,.13,.007),'Marking')
    for i in range(14):
        side=(-1 if i%2 else 1)
        x=side*(11+3*rng.random()) if i<8 else (i-10.5)*5.3
        y=(i//2)*6-10 if i<8 else -18
        h=rng.choice([6,9,12])
        box('Neighbour',(x,y,h/2),(5,5,h),rng.choice(['House','Concrete','Pale blue']),.051)
        for j in range(h//3):
            for q in [-1.32,1.32]:
                box('Bay window',(x+q,y+2.508,1.55+j*3),(1.91,.061,1.47),'Distant windows')
                box('Window',(x-side*2.524,y+q,1.55+j*3),(.051,1.86,1.42),'Distant windows')
            box('Balcony',(x,y,.63+j*3),(5.52,5.55,.184),'Linen')
        box('Cornice',(x,y,h),(5.23,5.23,.261),'Slate')
    for x in [-8,1,9]:
        tree(x,-13.6,.95,rng)
        pipe('Pole',[(x,-12.8,0),(x,-12.8,6.55)],.077,'Slate')
        for z in (5.92,6.26):
            pipe('Wire',[(x-9,-12.8,z),(x-4.5,-12.8,z-.35),(x,-12.8,z)],.014,'Slate',5)

def cafe():
    S.layer('Cafe')
    box('Floor',(0,7.692,.056),(12,6.67,.128),'Panel')
    for i in range(24):
        box('Floorboard',(i*.5-5.75,7.69,.12),(.497,6.58,.009),'Oak' if i%3 else 'Panel')
    for x in [-5.95,5.95]:
        box('End wall',(x,7.7,1.9),(.13,6.61,3.63),'Tile')
    box('Back wall',(0,10.923,1.9),(12,.15,3.63),'Linen')
    box('Ceiling',(0,7.65,3.667),(12.43,6.85,.231),'Walnut',.046)
    box('Fascia',(0,4.41,3.25),(12.24,.275,.728),'Tile',.04)
    for i in range(29):
        x=(i-14)*.411
        c='Canvas' if i%4!=0 else 'Linen'
        box('Awning',(x,3.926,2.964),(.412,1.109,.084),c,.012,(.374,0,0))
        box('Valance',(x,3.417,2.691),(.413,.083,.252),c,.038)
    posts=[-5.91,-4.385,-2.79,-1.51,.224,2.16,4.06,5.91]
    for x in posts:box('Mullion',(x,4.427,1.54),(.097,.162,2.84),'Walnut',.012)
    for i,(l,r) in enumerate(zip(posts,posts[1:])):
        if i==2: continue
        x=(l+r)/2
        box('Window base',(x,4.42,.29),(r-l,.156,.34),'Painted wood')
        box('Shop window',(x,4.412,1.667),(r-l,.012,2.43),'Cafe glass')
        for z in [.473,2.46]:
            box('Window frame',(x,4.421,z),(r-l,.145,.068),'Oak',.009)
    door=empty('Cafe door',(-2.79,4.394,.132))
    S.parent=door
    for x in [.071,1.216]:box('Stile',(x,0,1.37),(.112,.091,2.74),'Painted wood',.019)
    for z,h in [(.256,.492),(2.652,.173)]:box('Rail',(.631,0,z),(1.19,.085,h),'Painted wood',.014)
    box('Door glass',(.633,0,1.511),(1.092,.016,2.134),'Cafe glass')
    for side in [-1,1]:
        pipe('Pull',[(1.19,0,1.15),(1.19,side*.123,1.15),(1.19,side*.123,.844),(1.19,0,.844)],.028,'Brass')
    bell=empty('Door chime',(.975,-.087,2.644))
    S.parent=bell
    pipe('Hanger',[(0,0,0),(0,0,-.072)],.008,'Espresso')
    lathe('Bell',(0,0,-.08),[(-.124,.091),(-.113,.09),(-.096,.073),(-.024,.044),(0,.014)],'Brass')
    oval('Clapper',(0,0,-.219),(.021,.021,.026),'Brass')
    S.parent=None
    for x in [-3.58,-.63]:
        for u in [-.37,.37]:
            pipe('String',[(x,4.317,2.443),(x+u,4.318,1.819)],.009,'Espresso')
    sign('Parking',-3.58,4.274,1.52,1.18,['駐車は','１台１枠'])
    sign('Limited',-.63,4.274,1.52,1.18,['限定プリン','あと１個'])
    for i in range(3):
        y=5.24+1.76*i
        for x in (-4.53,4.47):
            lathe('Table',(x,y,.12),[(0,.29),(.039,.247),(.086,.06),(.673,.057),(.682,.483),(.747,.484)],'Walnut')
            for d in [-1,1]:
                xx=x+d*.753
                box('Seat',(xx,y,.592),(.464,.488,.118),'Painted wood',.055)
                box('Back',(xx+d*.199,y,.788),(.075,.468,.537),'Painted wood',.037)
                for a in [-1,1]:
                    pipe('Leg',[(xx,y+a*.19,.123),(xx,y+a*.19,.568)],.033,'Walnut')
    # Service counter, case, espresso shelves.
    box('Counter base',(.37,7.285,.598),(4.97,.802,.95),'Panel',.027)
    for i in range(32):box('Fluted oak',(-2.01+.153*i,6.865,.581),(.109,.037,.827),'Oak',.016)
    box('Countertop',(.37,7.24,1.061),(5.13,1.018,.107),'Oak',.033)
    box('Foot rail',(.37,6.763,.272),(4.94,.06,.059),'Brass',.024)
    box('Display base',(-.707,7.193,1.155),(1.34,.611,.081),'Painted wood',.018)
    for x in [-1.367,-.047]:
        box('Case side',(x,7.18,1.418),(.008,.574,.458),'Cafe glass')
        for y in [6.891,7.469]:
            pipe('Edge',[(x,y,1.181),(x,y,1.647)],.011,'Brass')
    box('Display glass',(-.707,6.893,1.415),(1.32,.007,.458),'Cafe glass')
    box('Case lid',(-.707,7.179,1.65),(1.365,.62,.012),'Cafe glass',.006)
    for y in [6.891,7.469]:
        box('Case rim',(-.707,y,1.648),(1.363,.024,.02),'Brass',.008)
    sign('Sold',-.697,6.842,1.41,.666,['完売'],'#fffce9','#cc1722')
    box('Register',(2.58,7.321,1.298),(.327,.28,.351),'Espresso',.047)
    box('Back counter',(0,10.394,.622),(10.78,.867,1),'Panel')
    rng=Random(205)
    for z in (1.575,2.099,2.622):
        box('Shelf',(0,10.595,z),(9.5,.445,.077),'Walnut',.014)
        for i in range(25):
            x=-4.354+i*.359
            c=rng.choice(['Ceramic','Canvas','Panel','Brick'])
            lathe('Coffee jar',(x,10.541,z+.039),[(0,.095),(.21,.106),(.261,.083)],c,14)
            lathe('Lid',(x,10.541,z+.297),[(0,.09),(.037,.093)],'Brass',14)
    for x in (-4.52,-1.43,1.27,4.58):
        pipe('Cable',[(x,7.4,3.62),(x,7.4,2.597)],.014,'Espresso')
        lathe('Pendant',(x,7.4,2.647),[(-.172,.261),(-.106,.226),(.07,.06),(.136,.053)],'Painted wood')
        oval('Bulb',(x,7.4,2.505),(.118,.118,.096),'Lamp light')
    for x in (-2,2):
        l=bpy.data.lights.new('Warm bounce','AREA')
        l.energy=132
        l.shape='DISK'
        l.size=3.85
        l.use_shadow=False
        l.color=(1,.83,.66)
        S.obj('Ceiling light',l,(x,6.834,3.389))

def dessert():
    S.layer('Dessert')
    dish=empty('Service',(-.707,7.132,1.196))
    S.parent=dish
    lathe('Porcelain plate',(0,0,0),[(0,.104),(.008,.153),(.029,.195),(.033,.192),(.014,.135),(.013,.014)],'Ceramic',64)
    ring('Gold rim',(0,0,.032),.189,.0026,'Brass')
    oval('Sauce',(0,0,.016),(.143,.131,.005),'Caramel',52,8)
    pud=empty('Pudding',(0,0,.018))
    S.parent=pud
    lathe('Flan',(0,0,0),[(0,.104),(.007,.112),(.02,.112),(.133,.088),(.147,.083),(.151,.071)],'Custard',64)
    lathe('Glaze',(0,0,0),[(.136,.0885),(.145,.086),(.152,.081),(.156,.064),(.157,.005)],'Caramel',64)
    for a,h in [(-1.87,.025),(-.937,.013),(.235,.016)]:
        oval('Drip',(.088*cos(a),.088*sin(a),.141-h*.52),(.007,.007,h*.68),'Caramel')
    pipe('Cream',[(.039*(1-i/108)*cos(i*.158),.039*(1-i/108)*sin(i*.158),.17+i*.00063) for i in range(98)],[.019*(1-(i/98)**6) for i in range(98)],'Cream swirl',12)
    oval('Morello',(.005,-.011,.239),(.034,.034,.033),'Cherry',32,22)
    pipe('Stem',[(.004,-.01,.264),(.009,-.008,.294),(.027,-.009,.324),(.041,-.001,.335)],[.0024,.002,.0017,.0009],'Ivy')
    oval('Sugar glint',(-.007,-.041,.25),(.006,.002,.004),'White')
    S.parent=dish
    spoon=empty('Spoon',(-.137,-.061,.036))
    S.parent=spoon
    oval('Bowl',(0,0,0),(.026,.043,.007),'Metal',24,10)
    pipe('Stem',[(0,-.034,0),(0,-.108,.014),(0,-.207,.023),(0,-.224,.024)],[.006,.004,.009,.006],'Metal')
    S.parent=None

def staff():
    S.layer('Service staff')
    root=empty('Clerk',(.568,8.082,.126))
    S.parent=root
    for s in (-1,1):
        pipe('Trousers',[(s*.116,0,.109),(s*.096,0,.87)],[.073,.101],'Slate')
        oval('Oxford',(s*.116,-.041,.082),(.086,.149,.068),'Espresso')
        pipe('White shirt',[(s*.19,0,1.363),(s*.277,-.041,1.107),(s*.131,-.242,1.042)],[.089,.071,.064],'White',16)
        oval('Cuff',(s*.131,-.237,1.05),(.073,.07,.07),'Cloth')
        oval('Hand',(s*.079,-.269,1.046),(.086,.058,.054),'Staff skin')
    oval('Shirt',(0,0,1.184),(.262,.154,.321),'White',32,18)
    box('Apron',(0,-.026,.953),(.444,.293,.611),'Apron',.081)
    for s in (-1,1):
        pipe('Apron strap',[(s*.141,-.155,1.149),(s*.139,-.148,1.331),(s*.123,-.077,1.453),(s*.122,.078,1.438)],.022,'Apron')
        oval('Button',(s*.142,-.173,1.232),(.013,.006,.013),'Brass')
        oval('Bow tie',(s*.044,-.137,1.383),(.049,.026,.038),'Bow',16,10,(0,-.34*s,0))
        mesh('Collar',[(0,-.139,1.401),(s*.121,-.084,1.461),(s*.095,-.156,1.333)],[(0,1,2)],'Cloth')
    oval('Tie knot',(0,-.158,1.38),(.024,.018,.024),'Bow')
    pipe('Neck',[(0,0,1.38),(0,0,1.546)],.076,'Staff skin')
    head=empty('Clerk head',(0,0,1.584))
    S.parent=head
    oval('Face',(0,-.01,.012),(.128,.126,.162),'Staff skin',40,30)
    oval('Cropped hair',(0,.019,.078),(.14,.128,.138),'Hair',32,20)
    for s in [-1,1]:
        oval('Ear',(s*.123,-.004,-.011),(.027,.025,.04),'Staff skin')
        oval('Sideburn',(s*.114,-.038,.061),(.018,.049,.07),'Hair')
        oval('Eye',(s*.05,-.125,.012),(.022,.0045,.014),'White',24,10,(0,0,s*.365))
        oval('Iris',(s*.049,-.131,.014),(.01,.004,.012),'Ink')
        oval('Catchlight',(s*.049-.003,-.135,.017),(.003,.0018,.003),'White')
        pipe('Upper lash',[(s*x,y,z) for x,y,z in [(.029,-.135,.017),(.046,-.133,.028),(.061,-.126,.028),(.073,-.118,.019)]],.0026,'Ink')
        pipe('Brow',[(s*x,y,z) for x,y,z in [(.029,-.131,.051),(.053,-.122,.057),(.078,-.108,.05)]],[.003,.005,.002],'Hair')
        ring('Glasses',(s*.053,-.137,.011),.039,.0023,'Espresso',(.22*s,-1,0))
        pipe('Temple',[(s*.091,-.128,.014),(s*.132,-.007,.026)],.0023,'Espresso')
    pipe('Bridge',[(-.014,-.144,.011),(0,-.148,.016),(.014,-.144,.011)],.0022,'Espresso')
    oval('Nose',(0,-.136,-.017),(.012,.008,.011),'Staff skin')
    pipe('Smile',[(-.029,-.123,-.043),(-.014,-.125,-.049),(0,-.126,-.05),(.015,-.125,-.049),(.029,-.123,-.043)],.002,'Mouth')
    oval('Clerk voice',(0,-.126,-.051),(.021,.002,.012),'Mouth')
    for i in range(9):
        x=-.116+i*.028
        oval('Fringe',(x,-.085+4*x*x,.126+abs(x-.06)*.112),(.042,.042,.077-abs(x-.048)*.087),'Hair' if i%3 else 'Hair sheen',16,10,(.08,.71 if i<7 else -.42,0))
    S.parent=None

def build():
    sc=S.init()
    palette()
    street()
    cafe()
    dessert()
    staff()
    S.layer('Daylight')
    S.daylight()
    S.layer('Studio')
    S.camera((-3.6,-12.8,4.47),(0,4,1.61),41)
    sc.render.resolution_x,sc.render.resolution_y=1400,800
    bpy.data.objects['Sold board'].location.z=-4
    S.save(S.HERE/'cafe_lot.blend')
    if '--proof' in sys.argv:
        sc.eevee.taa_render_samples=4
        sc.render.resolution_percentage=62
        for key,loc,target,lens in [('Lot',None,None,0),('Sign',(-2.15,1.01,1.611),(-2.15,4.32,1.511),25),('Desk',(-.513,4.794,1.917),(0,7.716,1.432),51),('Sweet',(-.881,6.224,1.715),(-.707,7.132,1.342),78)]:
            if loc:S.camera(loc,target,lens)
            sc.render.filepath=str(S.WORK/(key+'.png'))
            bpy.ops.render.render(write_still=True)
if __name__=='__main__':build()
