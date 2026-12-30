"""1200 px renders in series. Uses the production look, current merged head and body."""
import os, sys, json, subprocess, hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from build import HERE, OUT, MERGED, read_glb, write_glb
from render import URL, HEAD
WORK=HERE/'.work'
FRAMES=HERE/'../../../art/minase_ref/frames'
# yaw, elevation, target height, vertical field in m, roll in degrees, X
VIEWS={
    'front':(0,0,1.458,.46,0,0),
    'minus40':(-40,1,1.458,.46,0,0),
    'plus40':(40,1,1.458,.46,0,0),
    'profile':(90,0,1.463,.455,0,0),
    'back':(180,0,1.325,.746,0,0),
    'top':(0,89.9999,1.55,.304,0,0),
    'm3_14':(-44,3,1.487,.295,-13,.019),
    'm6_20':(-3,3,1.487,.425,-5,.002),
    'minus32':(-32,0,1.458,.46,0,0),
    'plus32':(32,0,1.458,.46,0,0),
    'temple':(-32,1,1.416,.306,0,-.025),
    'other':(-90,0,1.463,.455,0,0),
    'rear':(-145,7,1.325,.746,0,0),
    'ends':(173,-3,1.126,.355,0,0),
    'forehead':(0,4,1.548,.251,0,0),
    'crown_high':(140,39,1.571,.273,0,0),
    'drive':(39,10,1.449,.495,0,0),
    'seated_l':(0,0,1.444,.485,0,0),
    'seated_r':(0,0,1.444,.485,0,0),
    'seated_back':(149,0,1.325,.75,0,0),
}
REQUIRED=list(VIEWS)[:8]
def body():
    # Use only body nodes from the v8n scene. The other instance already
    # supplies its head and neck, along with the newly generated hair.
    d,b=read_glb(MERGED)
    scene=d['scenes'][d['scene']]
    scene['nodes']=[i for i in scene['nodes'] if 'mesh' not in d['nodes'][i]
                    or d['nodes'][i]['name'].startswith('Body /')]
    d.pop('extensions',None)
    d.pop('extensionsUsed',None)
    write_glb(WORK/'body.glb',d,b)
def fingerprint():
    return {s:hashlib.sha256((HERE/s).read_bytes()).hexdigest()[:16] for s in
            ('../look/look.mjs','../look/studio.mjs','../../out/minase_v8n.vrm','preview.glb')}
def comparison(key):
    im=Image.open(OUT/(key+'.jpg'))
    ref=Image.open(FRAMES/(key+'.jpg'))
    # Square crops preserve the pixel aspect ratio. No mirroring or warping.
    boxes={'m3_14':(0,0,600,600),'m6_20':(14,26,664,676)}
    panel=Image.new('RGB',(2400,1244),'#e9eff6')
    dr=ImageDraw.Draw(panel)
    font=ImageFont.truetype('DejaVuSans.ttf',22)
    dr.text((20,8),f'Minase   /   {key}',fill='#253651',font=font)
    dr.text((1220,8),'v8   /   Hair + Head B',fill='#253651',font=font)
    panel.paste(ref.crop(boxes[key]).resize((1200,1200),Image.Resampling.LANCZOS),(0,44))
    panel.paste(im,(1200,44))
    panel.save(OUT/('video_'+key+'.jpg'),quality=96,subsampling=0)
def sheet(files,name='views',size=580,cols=4):
    pic=Image.new('RGB',(cols*size,((len(files)+cols-1)//cols)*size),'#e9eff6')
    for k,f in enumerate(files):
        with Image.open(OUT/(f+'.jpg')) as im:
            pic.paste(im.resize((size,size),Image.Resampling.LANCZOS),(k%cols*size,k//cols*size))
    pic.save(OUT/(name+'.jpg'),quality=95,subsampling=0)
SIDES=['front','minus32','plus32','profile','back','other','temple','m3_14']
def side_by_side():
    ref=Image.open(HERE/'../review/sideburn_target.jpg')
    p=Image.new('RGB',(2848,1920),'#eef1f7')
    p.paste(ref.crop((0,0,962,640)).resize((1924,1280),Image.Resampling.LANCZOS))
    with Image.open(OUT/'temple.jpg') as src:
        p.paste(src.crop((136,0,1002,1200)).resize((924,1280),Image.Resampling.LANCZOS),(1924,0))
    for j,key in enumerate(SIDES[:6]):
        with Image.open(OUT/(key+'.jpg')) as src:
            x=int(2848*j/6)
            w=int(2848*(j+1)/6)-x
            q=round(w*1200/640)
            p.paste(src.crop((600-q//2,0,600-q//2+q,1200)).resize((w,640),Image.Resampling.LANCZOS),(x,1280))
    p.save(OUT/'sideburn.jpg',quality=96,subsampling=0)

def main(keys):
    WORK.mkdir(exist_ok=True)
    os.environ['TMPDIR']=str(WORK)
    args=keys or REQUIRED
    files=[]
    for k in args:
        files+=REQUIRED if k=='all' else list(VIEWS)[-4:] if k=='seat' else SIDES if k=='side' else [k]
    files=list(dict.fromkeys(files))
    d,_=read_glb(HERE/'../../out/minase_v7.vrm')
    drive={k:v[:4] if len(v)==4 else v[144:148] for k,v in d['extras']['minasePerformance']['takes']['Drive']['tracks'] if k[0] not in '@$'}
    state=fingerprint()
    try:
        body()
        params=dict(hair=HEAD,body=URL+'hair/.work/body.glb',views={k:VIEWS[k] for k in files},drive=drive,
                    ss=float(os.environ.get('SS',1.5)))
        subprocess.run(['node','probe.cjs',URL+'hair/review_views.mjs','review',json.dumps(params)],cwd=HERE,check=True)
        for k in files:
            if k in ['m3_14','m6_20']:comparison(k)
        if set(SIDES)<=set(files):
            side_by_side()
            sheet(SIDES[:6],'hair1',680,3)
        if set(REQUIRED)<=set(files):
            sheet(REQUIRED)
            if state!=fingerprint():print('Inputs changed during render. Check the latest files before release.')
            (OUT/'views.json').write_text(json.dumps(dict(inputs=state,size=1200,ss=params['ss'],views=params['views']),indent=2)+'\n')
        if 'seat' in keys:sheet(list(VIEWS)[-4:],'seated',790,2)
    finally:(WORK/'body.glb').unlink(missing_ok=True)
if __name__=='__main__':main(sys.argv[1:])
