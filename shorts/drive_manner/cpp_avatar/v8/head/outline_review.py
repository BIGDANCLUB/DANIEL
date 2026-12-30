"""Reassemble the actual B head and compare it with original reference frames."""
from pathlib import Path
import subprocess, json, os, sys, math, argparse
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw
from eye_review import HERE, OUT, REF, label, paste, page, PIGMENT, MUTED, INK
from expression import KEYS, LOOK

WORK=HERE/'.eye'
ASSEMBLED=WORK/'fit.vrm'
ANGLES={'front':0,'left':-32,'right':32}
CLOSE={'eye':(0,1),'minus':(-32,-1),'near':(32,1)}
# Face boxes and the centres and tilt of the three close-up crops.
SHOTS=[
    ('m6_24',(96,61,610,575),'正面','front','eye',(426,361,109,2.)),
    ('m1_21',(0,4,638,642),'−32°','left','minus',(164,395,146,-15.4)),
    ('m3_22',(0,0,594,594),'+32°','right','near',(124,243,136,17.0))]

def join(head=HERE/'head_b.glb',destination=None):
    subprocess.run([sys.executable,'assemble.py',str(destination or ASSEMBLED),
                    '../head/'+str(head.resolve().relative_to(HERE))],
                   cwd=HERE.parent/'merge',check=True)

def render(tag,views,size=808,file=None):
    model=file or ASSEMBLED
    opts=dict(variant='b',assembled=str(model.relative_to(HERE)),eyeScratch=WORK.name,
              dest=tag+'_',size=size,ss=1,glow=.12,shadow='pcf',views=views)
    subprocess.run(['node','probe.cjs',json.dumps(opts)],cwd=HERE,check=True)

def close(angle=0,sign=1,face=None):
    return dict(angle=angle,x=sign*.0374,z=.074,at=230,range=101,face=face or {})

def frame(tag,key):
    return Image.open(WORK/(tag+'_'+key+'.jpg')).convert('RGB')

def reference(source,cx,cy,width,turn=0.,ratio=1.4):
    # Uniform magnification only. Level the eye line of the video stills.
    im=Image.open(source).convert('RGB')
    a=math.radians(turn)
    sx=math.cos(a)*width/808
    sy=math.sin(a)*width/808
    h=round(808/ratio)
    matrix=(sx,-sy,cx-404*sx+h/2*sy,sy,sx,cy-404*sy-h/2*sx)
    return im.transform((808,h),Image.Transform.AFFINE,matrix,Image.Resampling.BICUBIC)

def model_eye(tag,key):
    return frame(tag,key).crop((0,155,808,732))

def compare(tag):
    w=1760
    sheet=page(w,1310,'水無瀬　'+tag+'　目の輪郭','本編の髪・体・共通 look　／　拡大は動画の傾きを補正')
    for j,(name,box,angle,portrait,eye,reg) in enumerate(SHOTS):
        y=90+404*j
        src=REF/(name+'.jpg')
        for x,txt in [(24,'元動画　'+name),(390,tag+'　'+angle),
                      (762,'元動画　目元'),(1254,tag+'　'+angle)]:
            label(sheet,(x,y+23),txt,23,PIGMENT if x in (390,1254) else MUTED,True)
        paste(sheet,Image.open(src).crop(box),24,y+46,356,356)
        paste(sheet,frame(tag,portrait),390,y+46,356,356)
        paste(sheet,reference(src,*reg),762,y+46,482,344)
        paste(sheet,model_eye(tag,eye),1254,y+46,482,344)
    sheet_file(sheet,tag,'compare')

def inspect(tag,base=None):
    views=ANGLES|{k:close(*v) for k,v in CLOSE.items()}
    views['both']=dict(at=229,range=212,z=.074)
    render(tag,views)
    compare(tag)
    if base:
        previous=WORK/'previous.vrm'
        join(base,previous)
        render('base',views,file=previous)
        previous.unlink()
        cover(tag)


def cover(tag,base='base'):
    """Use the height of the full head for every column, including the details."""
    source=HERE/'../ref/orig_faces.png'
    clip=REF/'m6_24.jpg'
    sheet=page(1800,1204,'水無瀬　目の輪郭','正面　／　頭頂からあごまでの高さを統一')
    for i,name in enumerate(('元絵','元動画　m6_24','案 B　F8','案 B　'+tag)):
        x=24+441*i
        label(sheet,(x,114),name,25,PIGMENT if i==3 else INK,True)
        if i<2:
            src,cx,cy,z=[(source,317,242,1.026),(clip,354,368,1.2)][i]
            portrait=Image.new('RGB',(808,808),'white')
            side=round(z*432)
            left=round(cx-side/2)
            top=round(cy-.577*side)
            part=Image.open(src).crop((left,max(0,top),left+side,top+side))
            offset=max(0,-top)
            paste(portrait,part,0,round(808*offset/side),808,808-round(808*offset/side))
            strip=reference(src,cx,cy-13.2*z,212*z,ratio=808/411)
            pupilx,pupily=(369.5,242.) if not i else (422.,368.)
            zoom=reference(src,pupilx+4.1*z,pupily-7.3*z,101*z)
        else:
            k=base if i==2 else tag
            portrait=frame(k,'front')
            strip=frame(k,'both').crop((0,199,808,610))
            zoom=model_eye(k,'eye')
        paste(sheet,portrait,x,145,429,429)
        paste(sheet,strip,x,585,429,218)
        paste(sheet,zoom,x,814,429,306)
    label(sheet,(27,1160),'F8 と '+tag+' は同一の髪・体・顔補正を使用。目の中心を固定し、両端の形と上まぶたの傾きを調整。',22,MUTED)
    sheet_file(sheet,tag,'cover')


def sheet_file(art,tag,kind):
    art.save(WORK/(tag+'_'+kind+'.jpg'),quality=96,subsampling=0)


def expression_sheet(tag):
    keys=['neutral',*KEYS]
    views={'expr_'+k:dict(at=224,range=222,face={k:1.} if i else {}) for i,k in enumerate(keys)}
    render(tag,views,572)
    art=page(1812,1740,'水無瀬　'+tag+'　通常顔と全 27 モーフ','組み立て後の VRM　／　正面')
    for i,k in enumerate(keys):
        x,y=28+i%4*442,91+i//4*234
        label(art,(x,y+25),k,21,INK,True)
        paste(art,frame(tag,'expr_'+k).crop((0,156,572,405)),x,y+46,432,188)
    sheet_file(art,tag,'expressions')


def gaze_sheet(tag):
    expressions=[('通常',{}),('笑顔',{'smile':1.}),('伏し目',{'relaxed':1.}),
                 ('驚き',{'surprised':1.}),('怒り',{'angry':1.}),('困り',{'worried':1.}),
                 ('半閉じ',{'smile':1.,'blink':.50}),('閉じ目',{'smile':1.,'blink':1.})]
    looks=['中央','上','下','左','右']
    views={}
    for i,(_,expr) in enumerate(expressions):
        for j,key in enumerate(['']+LOOK):
            views[f'gaze{i}_{j}']=close(face=expr|({key:1.} if key else {}))
    render(tag,views,456)
    art=page(1810,1930,'水無瀬　'+tag+'　表情と視線','左右は本人から見た向き　／　下 2 段は笑顔と重ねたまばたき')
    for j,k in enumerate(looks):
        label(art,(145+327*j,115),k,23,PIGMENT,True)
    for i,(name,_) in enumerate(expressions):
        y=146+i*220
        label(art,(25,y+105),name,21,INK,True)
        for j in range(5):
            paste(art,frame(tag,f'gaze{i}_{j}').crop((0,94,456,398)),145+j*327,y,317,211)
    sheet_file(art,tag,'gaze')


def blink_sheet(tag):
    poses=[('通常',{}),('まばたき 35%',{'blink':.35}),('まばたき 70%',{'blink':.7}),
           ('まばたき 100%',{'blink':1.}),('smilingEyes',{'smilingEyes':1.}),
           ('closedSmile',{'closedSmile':1.}),('delight',{'delight':1.})]
    angles=[(-32,-1),(0,1),(32,1)]
    views={f'arc{i}_{j}':close(a,s,f) for i,(_,f) in enumerate(poses)
           for j,(a,s) in enumerate(angles)}
    render(tag,views,562)
    art=page(1710,1907,'水無瀬　'+tag+'　まばたきと笑い目','上から開閉の途中と、3 種類の笑い目')
    for j,k in enumerate(['−32°','正面','+32°']):
        label(art,(221+j*490,115),k,23,PIGMENT,True)
    for i,(name,_) in enumerate(poses):
        y=145+i*248
        label(art,(21,y+121),name,20,INK,True)
        for j in range(3):
            view=frame(tag,f'arc{i}_{j}')
            top=191 if i in (2,3) else 176
            paste(art,view.crop((0,top,562,top+280)),221+j*490,y,480,239)
    sheet_file(art,tag,'blink')


def read_outlines():
    """Extract the lower edge of Upper.L and the rolled lower eyelid from the VRM."""
    from check_glb import read
    from mesh import S,Y0
    import numpy as np
    doc,acc=read(source=ASSEMBLED)
    def layer(name):
        mesh=next(m for m in doc['meshes'] if m['name']==name)
        attr=mesh['primitives'][0]['attributes']
        xy=(acc(attr['POSITION'])[:,:2]-[0,Y0])/[S,-S]
        u,v=acc(attr['TEXCOORD_0']).T
        if name=='Lash':
            # Circumference .5 of the rolled upper brush, tile 14 of 28.
            keep=(np.floor(u*6)==2)&(abs(v*5-2.5)<1.e-5)
            assert keep.sum()==65
        else:
            keep=(abs(v-.750)<1.e-5)&(u>=.496-1.e-5)&(xy[:,0]>0)
            assert keep.sum()==57
        points=xy[keep]
        points=points[points[:,0].argsort()]
        # Orthographic close-up of the assembled head, including merge offsets.
        return (points-[.0374/S,230])*8+[404,404-155]
    return layer('Lash'),layer('Face')


def traced_sheet(tag):
    from eye_detail import DRAWING,FILM
    from mesh import Curve
    import numpy as np
    sheet=page(1794,1010,'水無瀬　上まぶたと下まぶたの線','上段は元の画　／　下段は採寸した境界')
    shots=[('元絵　正面',HERE/'../ref/orig_faces.png',DRAWING,373.6,234.7,92.),
           ('元動画　m6_24',REF/'m6_24.jpg',FILM,426.9,359.2,109.),
           ('案 B　'+tag+'　組み立て後',None,None,0.,0.,0.)]
    colors=['#30e6e3','#f9cb55']
    for i,(caption,src,rows,cx,cy,w) in enumerate(shots):
        x=24+586*i
        label(sheet,(x,110),caption,23,PIGMENT if i==2 else INK,True)
        if src:
            frame0=reference(src,cx,cy,w)
            curve=Curve(rows)
            xx=np.linspace(rows[0][0],rows[-1][0],201)
            paths=[]
            for j in range(2):
                q=np.array([(x,curve(x)[j]) for x in xx])
                paths.append((q-[cx,cy])*808/w+[404,288.5])
        else:
            frame0=model_eye(tag,'eye')
            paths=read_outlines()
        paste(sheet,frame0,x,139,574,410)
        overlay=ImageDraw.Draw(frame0)
        for j,path in enumerate(paths):
            line=[tuple(v) for v in path]
            overlay.line(line,fill='#342638',width=6,joint='curve')
            overlay.line(line,fill=colors[j],width=3,joint='curve')
            if rows:
                for row in rows[1:-1]:
                    a,b=(np.array((row[0],row[j+1]))-[cx,cy])*808/w+[404,288.5]
                    overlay.ellipse((a-4,b-4,a+4,b+4),fill=colors[j],outline='#342638',width=2)
        paste(sheet,frame0,x,557,574,410)
    for i,txt in enumerate(('上の帯の下端','下まぶたと白目の境界')):
        x=(26,300)[i]
        ImageDraw.Draw(sheet).line([(x,987),(x+39,987)],fill=colors[i],width=7)
        label(sheet,(x+51,987),txt,18)
    label(sheet,(735,987),'元絵と動画の薄い目頭は補間を含む。右は組み立てたモデルの頂点から取得。',18,MUTED)
    sheet_file(sheet,tag,'trace')


def steps(tags):
    sheet=page(1808,1045,'水無瀬　輪郭の見直し','各版の正面と 32°　／　髪は各描画時点のもの')
    for i,tag in enumerate(tags):
        x=24+i%3*591
        y=90+i//3*468
        key='base' if tag=='F8' else tag
        label(sheet,(x,y+23),tag,24,PIGMENT if i==len(tags)-1 else INK,True)
        part=frame(key,'eye').crop((12,276,796,689))
        paste(sheet,part,x,y+50,578,304)
        for k,view in enumerate(('minus','near')):
            small=frame(key,view).crop((12,320,796,622))
            paste(sheet,small,x+291*k,y+358,287,110)
    sheet_file(sheet,tags[-1],'steps')


def publish(tag,kinds):
    for kind in kinds:
        sheet=WORK/(tag+'_'+kind+'.jpg')
        with Image.open(sheet) as image:
            image.verify()
        sheet.replace(OUT/('outline_'+kind+'_b.jpg'))


def main():
    global WORK, ASSEMBLED
    parser=argparse.ArgumentParser()
    parser.add_argument('--base',type=Path,help='Optional F8 GLB saved under head/')
    parser.add_argument('--verify',action='store_true',help='Check both the GLB and the assembled VRM')
    args=parser.parse_args()
    tag=(HERE/'READY.md').read_text().strip()
    if not tag.startswith('F') or not tag[1:].isdigit():
        raise ValueError('Expected a single F revision in READY.md')
    WORK.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix='review-',dir=WORK) as folder:
        WORK=Path(folder)
        ASSEMBLED=WORK/'fit.vrm'
        os.environ.update(TMPDIR=folder,PYTHONDONTWRITEBYTECODE='1',XDG_CACHE_HOME=folder)
        join()
        inspect(tag,args.base)
        traced_sheet(tag)
        for draw in (expression_sheet,gaze_sheet,blink_sheet):
            draw(tag)
        if args.verify:
            cmd=[sys.executable,'eye_check.py','--b','--assembled',str(ASSEMBLED),'--extended']
            if args.base:cmd.extend(['--base',str(args.base.resolve())])
            report=subprocess.check_output(cmd,cwd=HERE)
            (WORK/'check.json').write_bytes(report)
            (WORK/'check.json').replace(OUT/'outline_check_b.json')
        publish(tag,['compare','trace','expressions','gaze','blink']+(['cover'] if args.base else []))


if __name__=='__main__':main()
