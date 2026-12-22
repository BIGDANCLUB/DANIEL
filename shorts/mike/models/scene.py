from gallery import *
from tailor import rounded as box
def rounded(name,p,size,m,bind,r):return box(name,np.array(p)*100,np.array(size)*100,m,bind,min(1,r*100))
def foyer():
    floor()
    wall=mat('Limewash','bc9167',.86,bump=.08)
    oak=mat('Oak','593425',.57)
    light=mat('Light','ffd89e')
    param(light,'Emission Color',(1,.52,.19,1))
    param(light,'Emission Strength',2.4)
    for x in (-1.51,1.51):rounded('Entry',[x,1.33,1.37],[1.76,.22,3],wall,None,.018)
    rounded('Door',[0,1.45,1.38],[1.71,.11,3],oak,None,1)
    for x in (-.67,.69):
        rounded('Door frame',[x,1.25,1.37],[.09,.25,3],oak,None,.01)
        rounded('Light strip',[x*.89,1.195,1.37],[.074,.06,3],light,None,.018)
    for z in [.46,1.49]:
        rounded('Panel',[0,1.33,z],[1.02,.08,.89],mat('Panel','774431'),None,.041)
def hug(final=False):
    s=reset();m=load('mike',not final);e=load('emily',not final)
    cam=studio(True)
    embrace(m,e)
    for o in (e,m):ground(o)
    m['Rescue']=True;m.update_tag()
    expression(m,CloseEyes=1,Smile=.24)
    expression(e,CloseEyes=1,Smile=.04)
    foyer()
    view(cam,.953,2.13,4,pitch=2)
    if "draft" in sys.argv:
        s.cycles_curves.subdivisions=0
        s.cycles.max_bounces=0
        s.render.use_simplify=True
        s.render.simplify_subdivision_render=0
        render(TMP/"draft.jpg",720,1280,1)
        if "sequence" in sys.argv:
            s.render.use_persistent_data=True
            for i in (1,2):
                view(cam,.953,2.13,4+i*.5,pitch=2)
                render(TMP/f"sequence{i}.jpg",720,1280,1)
        return
    if "bench" in sys.argv:
        render(TMP/"benchmark.jpg",720,1280,3)
        return
    if not final:
        render(TMP/'hugtest.jpg',425,660,2)
        view(cam,1.467,.987,4,pitch=2)
        render(TMP/'hugdetail.jpg',512,560,2)
        return
    if 'close' not in sys.argv:render(TMP/'hugfull.jpg',900,1420,6)
    if 'wide' in sys.argv:return
    view(cam,1.486,1.047,6,pitch=2)
    # Two Cycles crops, overlapping across the midline for the denoiser.
    s.render.use_border=s.render.use_crop_to_border=True
    close=Image.new('RGB',(1280,1420))
    for j,(lo,hi) in enumerate([(0,761),(659,1420)]):
        path=TMP/f'close_{j}.jpg'
        if 'resume' not in sys.argv or not path.exists():
            s.render.border_min_y=(1420-hi)/1420
            s.render.border_max_y=(1420-lo)/1420
            render(path,1280,1420,5)
        strip=Image.open(path)
        if j==0:close.paste(strip.crop((0,0,1280,710)))
        else:close.paste(strip.crop((0,strip.height-710,1280,strip.height)),(0,710))
    s.render.use_border=False
    out=Image.new('RGB',(2180,1420))
    out.paste(Image.open(TMP/'hugfull.jpg'))
    out.paste(close,(900,0))
    out.save(OUT/'hug.jpg',quality=97,subsampling=0)
if __name__=='__main__':hug('final' in sys.argv)

def cast(final=False):
    reset();cam=studio();floor()
    names=['npc_a','npc_woman','mike','emily','npc_man','npc_b']
    for x,n in zip([-1.97,-1.22,-.395,.419,1.28,2.03],names):
        r=load(n);pose(r,'stand');r.location.x=x
        if n=='npc_man':curl(r,'Right',64)
        if n=='npc_b':absolute(r,'Head',xyz_rotation(0,0,-29))
        if n=='npc_woman':absolute(r,'Head',xyz_rotation(0,0,11))
        ground(r)
    view(cam,.961,4.98,0,pitch=2.2)
    render(OUT/'cast.jpg' if final else TMP/'casttest.jpg',2820 if final else 1520,1260 if final else 688,4 if final else 2)
