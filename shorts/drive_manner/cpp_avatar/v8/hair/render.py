"""Sequential Playwright checks using the sibling studio and the files in hair/.
nice -n 10 python3 -B render.py compare variants angles wire top poses crown motion hair1
"""
import json,sys,subprocess,math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from lines import CAM
HERE=Path(__file__).resolve().parent
OUT=HERE/'out'
URL='/cpp_avatar/v8/'
HEAD=URL+'hair/preview.glb'
BODY=URL+'body/body.glb'
LENGTHS=URL+'hair/hair.glb'

def shot(yaw,pitch=0,y=1.503,d=1.078,**kw):
    return dict(cam=[yaw,pitch],at=y,dist=d,**kw)
def take(name,views,w,h,n,ss=1.65,file=None,wire=False):
    args=dict(file=file or [HEAD,BODY],list=views,name=name,w=w,h=h,cols=n,ss=ss,wire=wire)
    p=subprocess.run(['node','probe.cjs',URL+'look/studio.mjs','shots',json.dumps(args)],
                     cwd=HERE,check=True,capture_output=True,text=True)
    print(name,p.stdout[:130],p.stderr[:180],flush=True)
    return OUT/(name+'.jpg')
def hair1():
    views=[shot(a,b,1.50,1.10) for a,b in [(0,0),(40,4),(-45,8),(90,0)]]
    views.extend([shot(150,10,1.40,1.60),shot(180,0,1.30,2.20)])
    take('hair1',views,640,860,3,2)
def angles():
    take('angles_front',[shot(a) for a in (0,20,-20,45,-45,70)],608,736,3,1.67)
    take('angles_side',[shot(a) for a in (-70,90,-90,120,-120,150)],608,736,3,1.67)
    take('angles_back',[shot(a,0,1.323,2.052) for a in (90,120,150,180,-150,-90)],540,810,3)
def top():
    for i,angles in enumerate(((0,20,-20,45,-45,70),(-70,90,-90,120,150,180))):
        take('top_'+str(i+1),[shot(a,30,1.545,.973) for a in angles],544,578,3,1.75)
def wire():
    views=[shot(0,0,1.548,.81),shot(72,7,1.531,.88),shot(10,55,1.55,.88)]
    views.extend(shot(a,0,1.325,2.) for a in (40,120,180))
    take('wire',views,648,816,3,2,file=LENGTHS,wire=True)
def variants():
    import build
    temp=OUT/'.A.glb'
    try:
        build.preview(head='head.glb',dst='out/.A.glb')
        views=[shot(a,3,1.519,.985) for a in (0,-43,70)]
        take('face_B',views,536,655,3,1.74)
        take('face_A',views,536,655,3,1.74,[URL+'hair/out/.A.glb',BODY])
    finally:
        temp.unlink(missing_ok=True)
def poses():
    views=[shot(yaw,4,1.428,1.29,pose={'head':[0,math.radians(head),0]})
           for head in (60,-60) for yaw in (0,90,-90)]
    take('turn60',views,560,680,3)
    views=[shot(yaw,2,1.32,2.042,face={'seatDrape':seat},
                pose={'head':[0,math.radians(head),0]})
           for yaw,head,seat in ((143,60,0),(-143,-60,0),(180,0,0),(180,0,1),
                                (-97,0,1),(90,0,1))]
    take('seatDrape',views,487,784,3)
def crown():
    views=[shot(a,b,y,d) for a,b,y,d in [(178,32,1.56,.665),(175,77,1.57,.775),
           (88,83,1.575,.77),(-150,45,1.575,.696),(44,48,1.58,.752),(-39,6,1.574,.73)]]
    take('crown',views,552,592,3,1.74,file=HEAD)
def motion():
    params=dict(name='motion',times=[.6,4.5,13.05])
    subprocess.run(['node','probe.cjs',URL+'hair/motion.mjs','motion',json.dumps(params)],
                   cwd=HERE,check=True)
def compare():
    # A weak perspective (4.6 degrees) with the same physical field per pair.
    def camera(a,h,cy):
        return shot(a,0,1.657-.001*cy,h*.0005/math.tan(math.radians(2.3)),fov=4.6)
    def match(k,w,h,field,cy):
        x,y,pix=CAM[k]
        path=HERE/'../ref'/('orig_faces.png' if k=='F' else 'orig_turnaround.png')
        img=Image.open(path).convert('RGB')
        scale=field/h/pix
        args=(scale,0,x+.5-scale*w/2,0,scale,y+.5+(cy-field/2)/pix)
        return img.transform((w,h),Image.Transform.AFFINE,args,Image.Resampling.BICUBIC,fillcolor='#ffffff')
    def draw_batch(name,keys,w,h,field,cy,angles):
        path=take('.'+name,[camera(a,field,cy) for a in angles],w,h,len(keys),1.82)
        try:
            img=Image.open(path).convert('RGB')
            panel=Image.new('RGB',(w*2*len(keys),h+43),'#ecf0f8')
            draw=ImageDraw.Draw(panel)
            font=ImageFont.truetype('DejaVuSans.ttf',18)
            for i,k in enumerate(keys):
                ref=match(k,w,h,field,cy)
                prefix={'F':'Fringe','T':'Front','S':'Profile','B':'Back'}[k]
                for j,label in enumerate(('Original','Hair  /  v8')):
                    x=(2*i+j)*w
                    draw.text((x+18,10),prefix+'     •     '+label,fill='#263453',font=font)
                    panel.paste(img.crop((w*i,0,w*(i+1),h)) if j else ref,(x,43))
            return panel
        finally:
            path.unlink(missing_ok=True)
    front=draw_batch('face_pair','FS',516,605,302,136,(0,90))
    long=draw_batch('length_pair','TSB',344,747,701,335,(0,90,180))
    sheet=Image.new('RGB',(front.width,front.height+long.height))
    sheet.paste(front)
    sheet.paste(long,(0,front.height))
    sheet.save(OUT/'compare.jpg',quality=96,subsampling=0)
if __name__=='__main__':
    funcs=(compare,variants,angles,wire,top,poses,crown,motion,hair1)
    table={op.__name__:op for op in funcs}
    for page in (sys.argv[1:] or table):table[page]()

