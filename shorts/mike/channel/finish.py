"""Composite the native renders and typeset the exact channel copy."""
from pathlib import Path
import sys, os
sys.dont_write_bytecode=True
os.environ["PYTHONDONTWRITEBYTECODE"]="1"
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import cv2, numpy as np
from atmosphere import sat, smooth, rgb, grid, blur, sparks, inferno, smoke_trail

OUT=Path(__file__).resolve().parent
WORK=OUT.parents[2]/"_work/mike/channel"
sys.path.insert(0,str(OUT.parent/"bus"))
from overlay import font,Y,K
SAFE=(663,551,1898,889)
DESKTOP=(0,509,2560,932)
MOBILE=(507,509,2053,932)
SUB="Another day, another disaster."
def photo(a):
    return Image.fromarray((sat(a)*255+.5).astype('uint8'))

def array(im):
    return np.asarray(im,dtype='f')/255

def size(im,w,h):
    return im.resize((w,h),Image.Resampling.LANCZOS)

def bloom(a,power):
    bright=np.maximum(0,a-.67)
    return a+power*(blur(bright,9)+1.2*blur(bright,32)+2.2*blur(bright,91))

def title(im, key):
    # Draw outlines in a separate pass, so that adjacent strokes never
    # erase the white edge of the preceding letter.
    x,width={"A":(1303,608),"B":(1032,692),"C":(1512,704)}[key]
    layer=Image.new("RGBA",im.size)
    d=ImageDraw.Draw(layer)
    rows=("MIKE ALWAYS","COMES HOME",SUB)
    assert " ".join(rows[:2])=="MIKE ALWAYS COMES HOME"
    lines=[]
    for i,(line,y) in enumerate(zip(rows,(633,728,823))):
        px=min(113,int(200*width/font(200).getlength(line))) if i<2 else min(46,round(width*.068))
        f=font(px)
        left,t,r,b=f.getbbox(line)
        xy=(round(x-(left+r)/2),round(y-(t+b)/2))
        sw=round(.094*px)
        lines.append((line,xy,f,sw))
        d.text((xy[0],xy[1]+5),line,font=f,fill=K,stroke_width=sw,stroke_fill=K)
        d.text(xy,line,font=f,fill=K,stroke_width=sw,stroke_fill=K)
    for line,xy,f,sw in lines:
        if line.endswith("HOME"):
            d.text(xy,"COMES",font=f,fill="white")
            d.text((xy[0]+f.getlength("COMES "),xy[1]),"HOME",font=f,fill=Y)
        else:
            d.text(xy,line,font=f,fill="white")
    l,t,r,b=layer.getbbox()
    print(key,"text bounds",l,t,r,b)
    assert l>=SAFE[0] and t>=SAFE[1] and r<=SAFE[2] and b<=SAFE[3]
    im.paste((2,4,12),(0,0,*im.size),layer.getchannel('A').filter(ImageFilter.GaussianBlur(9)).point(lambda v:v*.64))
    im.paste(layer,mask=layer)

class Art:
    def __init__(self,full):
        self.full=full
        self.prefix="final_" if full else "rough_"
        self.fire=inferno(2560,1440) if full else array(size(photo(inferno(960,540)),2560,1440))
        self.door=array(size(self.load("door"),1440,1440))
    def load(self,name):
        return Image.open(WORK/(self.prefix+name+".png"))
    def person(self,im,name,x):
        p=self.load(name)
        w=round(p.width*im.height/p.height)
        if p.height!=im.height:
            p=size(p,w,im.height)
        a=p.getchannel("A")
        body=p.convert("RGB")
        body=ImageEnhance.Color(body).enhance(1.12)
        body=ImageEnhance.Contrast(body).enhance(1.075)
        if self.full:
            body=body.filter(ImageFilter.UnsharpMask(1.75,44,3))
        im.paste(body,(x-w//2,0),a)
        if im.height==1440:
            # Scan the top cap of each portrait for hair and the sides of the face.
            bounds=a.crop((0,0,w,829)).point(lambda v:255 if v>64 else 0).getbbox()
            l,t,r,b=bounds
            print(name,"head area",x-w//2+l,t,x-w//2+r,b)
            assert t>=SAFE[1] and x-w//2+l>=SAFE[0] and x-w//2+r<=SAFE[2]
    def icons(self):
        x,y=grid(800,800)
        orange=np.exp(-((x-.61)**2+(y-.57)**2)*3.75)
        a=rgb(.81,.21,.027)+orange[...,None]*rgb(.38,.58,.24)
        b=blur(self.door[240:1040,0:800],26)*rgb(.81,.56,.52)+rgb(.27,.082,.022)
        fire=blur(self.fire[372:1172,410:1210],13)
        dusk=blur(self.door[142:942,30:830],19)*rgb(.43,.42,.67)+rgb(.075,.097,.24)
        split=smooth(.475,.525,x)
        c=fire+(dusk-fire)*split[...,None]
        for key,bg in zip("ABC",[a,b,c]):
            im=photo(bg)
            self.person(im,"icon_"+key,400)
            yield im
    def banners(self):
        x,y=grid(2560,1440)
        edge=1-.45*((x-.5)**2+(y-.51)**2)-.33*smooth(.78,1.03,y)
        road=array(size(self.load("road"),1440,1440))
        left=np.zeros((1440,2560,3),'f')
        left[:,:1080]=bloom(road[:,360:],.54)*rgb(1.03,.94,.88)
        left[:,:945]+=sparks(945,1440,75,512)*(1-smooth(.19,.54,y[:,:945]))[...,None]
        right=np.zeros_like(left)
        right[:,1120:]=bloom(self.door,.75)*rgb(.99,.91,.89)
        # Dusk in the space between the two locations.
        bg=rgb(.034,.077,.137)+rgb(.096,.15,.24)*np.exp(-15*(y-.49)**2)[...,None]
        bg+=(left-bg)*(1-smooth(.25,.415,x))[...,None]
        bg+=(right-bg)*smooth(.49,.68,x)[...,None]
        im=photo(blur(bg,1.45)*edge[...,None])
        self.person(im,"walk",846)
        self.person(im,"wait",1730)
        title(im,"A")
        yield im
        del left,right,bg,road
        bg=array(size(self.load("garden"),2560,1440))
        bg=smoke_trail(bg)
        bg=bloom(bg,.87)*rgb(.94,.81,.83)
        bg+=rgb(.16,.063,.015)*np.exp(-10*(x-.79)**2-11*(y-.54)**2)[...,None]
        bg=blur(bg,6.3)
        shade=1-.48*np.exp(-14*(x-.37)**2-16*(y-.51)**2)
        im=photo(bg*(edge*shade)[...,None])
        self.person(im,"hug",1628)
        title(im,"B")
        yield im
        bg=self.fire*(edge**1.6)[...,None]
        im=photo(bg)
        self.person(im,"hero",904)
        title(im,"C")
        yield im

def circle(im,w):
    mask=Image.new("L",(w*3,w*3),0)
    ImageDraw.Draw(mask).ellipse((0,0,w*3-1,w*3-1),fill=255)
    im=size(im,w,w)
    im.putalpha(size(mask,w,w))
    return im

def draft(icons,banners):
    sheet=Image.new("RGB",(1490,3*596+32),"#101620")
    d=ImageDraw.Draw(sheet)
    for i,(k,ic,ba) in enumerate(zip("ABC",icons,banners)):
        y=32+i*596
        d.text((35,y+8),k,font=font(38),fill=Y)
        d.text((95,y+17),"MIKE ALWAYS COMES HOME    /    DRAFT",font=font(16),fill="#a4b6cd")
        thumb=circle(ic,398)
        sheet.paste(thumb,(33,y+87),thumb)
        thumb=circle(ic,48)
        sheet.paste(thumb,(208,y+510),thumb)
        sheet.paste(size(ba,992,558),(466,y))
    sheet.save(WORK/"draft_sheet.jpg",quality=95,subsampling=0)

if __name__=="__main__":
    full=sys.argv[1]=="final"
    build=Art(full)
    icons=list(build.icons())
    banners=list(build.banners())
    if full:
        from preview import publish
        publish(icons,banners)
    else:
        draft(icons,banners)
