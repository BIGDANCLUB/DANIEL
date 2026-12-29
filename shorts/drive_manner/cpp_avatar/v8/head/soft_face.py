"""Same orthographic camera and look lighting for both revisions of B."""
import json,subprocess,sys,tempfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps
from mesh import OUT,HERE
from renders import shots
from variants import reference,font

VIEWS=dict(front=0,side=dict(angle=90,z=.024),left=dict(angle=32,z=.037),
           right=dict(angle=-32,z=.037))
DETAILS=dict(eyes=dict(angle=17,x=.036,z=.069,at=232,range=106),
             mouth=dict(angle=32,z=.085,at=314,range=96),
             ear=dict(angle=54,x=.067,z=-.013,at=260,range=110),
             smile=dict(face={'smile':1}))
HIDE='Fringe|Lengths|HairInner|Lash|LidLine|Brow|EyeWhite|Iris|EyeShine|Teeth|Tongue|MouthIn'
PAPER,INK,SLATE,PLUM='#f2f3f8','#21253f','#485571','#923f5a'
BASELINE=OUT/'s1_views.jpg'
ROWS=[list(VIEWS),[k+'_wire' for k in VIEWS],list(DETAILS)]

def render():
    common=dict(variant='b',at=240,range=333,dest='.final_')
    shots(views=VIEWS,size=1060,ss=1.25,body=True,shadow='pcf',**common)
    shots(views=VIEWS,size=1320,wire=True,hide=HIDE,**common)
    shots(views=DETAILS,size=808,body=True,shadow='pcf',**common)

def read_frame(prefix,name,size):
    with Image.open(OUT/('.'+prefix+'_'+name+'.jpg')) as frame:
        return frame.convert('RGB').resize((size,size),Image.Resampling.LANCZOS)

def archive():
    # Initial run only. The S1 frames were taken with the same settings
    # before replacing the model. Retain the views without a second GLB.
    dim=920
    grid=Image.new('RGB',(4*dim,3*dim))
    for j,row in enumerate(ROWS):
        for i,name in enumerate(row):
            grid.paste(read_frame('s1',name,dim),(i*dim,j*dim))
    grid.save(BASELINE,quality=97,subsampling=0)

def previous(grid,key,size):
    d=grid.width//4
    for j,row in enumerate(ROWS):
        if key in row:
            i=row.index(key)
            return grid.crop((i*d,j*d,(i+1)*d,(j+1)*d)).resize((size,size),Image.Resampling.LANCZOS)
    raise KeyError(key)

def make_sheet():
    if not BASELINE.exists():archive()
    base=Image.open(BASELINE)
    data=json.loads((OUT/'counts_b.json').read_text())
    count=data['face_and_neck']
    pad,gap,axis,top,d=30,12,112,183,720
    start=pad+axis
    right=start+5*d+4*gap
    end=top+4*d+3*gap
    sheet=Image.new('RGB',(right+pad,end+86),PAPER)
    draw=ImageDraw.Draw(sheet)
    def write(x,y,text,sz,color=INK,anchor='lm',weight='Medium'):
        draw.text((x,y),text,font=font(sz,weight),fill=color,anchor=anchor)
    write(pad,54,'水無瀬　顔の造形と網目',49,weight='Bold')
    write(right,56,f'案 B　　 顔と首の四角形　　 8,030  →  {count:,}　　 {count/8030:.2f} 倍',35,PLUM,'rm','Bold')
    labels=[('元絵','表情集・三面図・イラスト'),('前　 S1','通常の顔'),('今　 F1','通常の顔'),
            ('前　 S1','目と口を囲む輪　13 周'),('今　 F1','目と口を囲む輪　20 周')]
    for i,(label,desc) in enumerate(labels):
        x=start+i*(d+gap)
        draw.rectangle((x,102,x+d-1,top-gap-1),fill=PLUM if i in (2,4) else SLATE)
        write(x+20,134,label,33,'white','lm','Bold')
        write(x+d-23,134,desc,26,'white','rm')
    for j,(k,label) in enumerate(zip(VIEWS,('正面','真横','+32°','−32°'))):
        y=top+j*(d+gap)
        write(pad+axis//2-7,y+d//2,label,32,INK,'mm','Bold')
        ref=reference(k,centre=240,span=333,size=d,side_z=.024,angle_z=.037)
        if k=='right':ref=ImageOps.mirror(ref)
        pics=[ref]
        for key in [k,k+'_wire']:
            pics.extend((previous(base,key,d),read_frame('final',key,d)))
        for i,pic in enumerate(pics):sheet.paste(pic,(start+i*(d+gap),y))
    write(start,end+41,'斜めの元絵は傾きを戻した笑顔です。−32° の見本には同じ絵を左右反転して使いました。',27,SLATE)
    write(right,end+41,'両モデルは同じカメラと光で撮影。網目は髪と目の部品を外して表示。',27,SLATE,'rm')
    sheet.save(OUT/'soft_face.jpg',quality=97,subsampling=0)

    d=685
    right=pad+4*d+3*gap
    sheet=Image.new('RGB',(right+pad,top+2*d+gap+pad),PAPER)
    draw=ImageDraw.Draw(sheet)
    write(pad,52,'水無瀬　案 B の細部',43,weight='Bold')
    write(right,52,'上段　S1　　 下段　F1',30,PLUM,'rm','Bold')
    for i,(key,title) in enumerate(zip(DETAILS,('まぶたとまつげ','唇と鼻先','耳のひだ','ほほえみ　smile'))):
        x=pad+i*(d+gap)
        draw.rectangle((x,102,x+d-1,top-gap-1),fill=SLATE)
        write(x+18,134,title,30,'white','lm','Bold')
        sheet.paste(previous(base,key,d),(x,top))
        sheet.paste(read_frame('final',key,d),(x,top+d+gap))
    sheet.save(OUT/'soft_face_detail.jpg',quality=96,subsampling=0)
    base.close()

def fit():
    """Use the read-only assembly script with a temporary destination here."""
    assert (HERE/'../hair/hair.glb').is_file()
    names=['正面','真横','+32°　smile','−32°　openSmile']
    views=dict(front=0,side=dict(angle=90,z=.016),
               smile=dict(angle=32,z=.024,face={'smile':1}),
               openSmile=dict(angle=-32,z=.024,face={'openSmile':1}))
    w,h,g,top,axis=536,616,10,146,118
    img=Image.new('RGB',(axis+4*(w+g)+15,top+2*(h+g)+19),PAPER)
    draw=ImageDraw.Draw(img)
    def label(x,y,t,sz,c=INK):
        draw.text((x,y),t,fill=c,font=font(sz,'Bold'),anchor='lm')
    label(24,49,'水無瀬　髪を組み込んだ状態',38)
    label(img.width-547,50,'F1　 /　 hair.glb　＋　body.glb',28,PLUM)
    for i,name in enumerate(names):
        x=axis+i*(w+g)
        draw.rectangle((x,83,x+w-1,top-g-1),fill=SLATE)
        label(x+19,108,name,25,'white')
    with tempfile.TemporaryDirectory(dir=OUT) as temp:
        for j,stem in enumerate(('head_b','head')):
            target=Path(temp)/(stem+'.vrm')
            subprocess.run([sys.executable,'-B','assemble.py',str(target),str(HERE/(stem+'.glb'))],
                           cwd=HERE/'../merge',check=True)
            shots(assembled=str(target.relative_to(HERE)),views=views,at=208,range=433,
                  size=895,ss=1.25,shadow='pcf',dest='.fit_')
            y=top+j*(h+g)
            label(25,y+h//2,'案 '+('B','A')[j],31,PLUM)
            for i,k in enumerate(views):
                p=OUT/('.fit_'+k+'.jpg')
                with Image.open(p) as frame:
                    pic=ImageOps.fit(frame,(w,h),method=Image.Resampling.LANCZOS)
                img.paste(pic,(axis+i*(w+g),y))
                p.unlink()
    img.save(OUT/'soft_face_fit.jpg',quality=96,subsampling=0)

if __name__=='__main__' and '--fit' in sys.argv:
    fit()
elif __name__=='__main__':
    render()
    make_sheet()
    for row in ROWS:
        for key in row:(OUT/('.final_'+key+'.jpg')).unlink()
