"""F1 retest of the S1 smiles. Use the shared perspective studio, one angle at a time."""
from PIL import Image, ImageDraw, ImageOps

from mesh import HERE, OUT
from renders import shots
from variants import font, reference

ANGLES=(0,20,-20,40,-40)
STATES=[
    ('表情なし',{}),
    ('smile',{'smile':1}),
    ('smile ＋ blink',{'smile':1,'blink':1}),
    ('smile ＋ aa',{'smile':1,'aa':1}),
    ('openSmile',{'openSmile':1}),
    ('closedSmile',{'closedSmile':1}),
]
FILES=['/cpp_avatar/v8/head/head_b.glb','/cpp_avatar/v8/body/body.glb']
W,H=560,672

def row(angle):
    name=f'.soft_{angle}'
    views=[dict(cam=[angle,0],at=1.5,dist=2.2,fov=8,face=pose) for _,pose in STATES]
    shots(studio=dict(name=name,file=FILES,list=views,w=W,h=H,ss=2,cols=len(views)))
    file=OUT/(name+'.jpg')
    with Image.open(file) as img:
        assert img.size==(len(views)*W,H)
        strip=img.convert('RGB')
    file.unlink()
    return strip

def sheet():
    pad,gap,top=36,12,176
    w,h,rail,axis=444,465,596,112
    left=pad+rail+axis
    right=left+len(STATES)*(w+gap)-gap
    height=(h+gap)*len(ANGLES)-gap
    bottom=top+height
    paper='#f0f2f7'
    ink,muted,rose='#20243e','#505875','#943e56'
    out=Image.new('RGB',(right+pad,bottom+76),paper)
    draw=ImageDraw.Draw(out)
    def label(x,y,text,size,color=ink,anchor='lm',weight='Medium'):
        draw.text((x,y),text,anchor=anchor,font=font(size,weight),fill=color)
    label(pad,52,'水無瀬　やわらかい笑顔',46,weight='Bold')
    label(right,52,'案 B　 /　 F1',34,rose,'rm','Bold')
    def header(x1,x2,title,fill):
        draw.rectangle((x1,100,x2-1,top-gap-1),fill=fill)
        label((x1+x2)//2,130,title,30,'white','mm','Bold')
    header(pad,pad+rail,'見本',muted)
    for j,(title,_) in enumerate(STATES):
        x=left+(w+gap)*j
        header(x,x+w,title,rose if j==1 else '#343d5f')

    refs=[('正面','口を閉じたほほえみ',Image.open(HERE/'ref_smile_front.png')),
          ('斜め','口を閉じたほほえみ',Image.open(HERE/'ref_smile_34.png')),
          ('元絵','傾きを戻したイラスト',reference('angle'))]
    for i,(title,note,im) in enumerate(refs):
        y=top+round((height+gap)*i/3)
        end=top+round((height+gap)*(i+1)/3)-gap
        draw.rectangle((pad,y,pad+rail-1,end-1),fill='white')
        pic=ImageOps.fit(im.convert('RGB'),(rail,end-y-66),method=Image.Resampling.LANCZOS)
        out.paste(pic,(pad,y))
        label(pad+20,end-36,title,26,weight='Bold')
        label(pad+rail-20,end-36,note,23,muted,'rm')
        im.close()

    # Identical crop at every angle. Keep the eyes, chin and collar in view.
    for i,angle in enumerate(ANGLES):
        strip=row(angle)
        y=top+i*(h+gap)
        label(left-axis//2,y+h//2,f'{angle:+d}°' if angle else '正面',28,ink,'mm','Bold')
        for j in range(len(STATES)):
            frame=strip.crop((j*W,0,(j+1)*W,H))
            pic=ImageOps.fit(frame,(w,h),method=Image.Resampling.LANCZOS,centering=(.5,.81))
            out.paste(pic,(left+j*(w+gap),y))
    label(pad,bottom+35,'表情は各 100%　　＋ は両方を 100% ずつ重ねた状態',24,muted)
    label(right,bottom+35,'head_b.glb　＋　body.glb　　 /　　 look　　2.2 m　　画角 8°',24,muted,'rm')
    out.save(OUT/'soft_smile_f1.jpg',quality=96,subsampling=0)

if __name__=='__main__':
    sheet()
