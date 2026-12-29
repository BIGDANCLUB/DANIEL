"""Registration in source coordinates. No warp or retouch of rendered frames."""
from mesh import *
from PIL import Image,ImageDraw,ImageFont
def comparison():
    s=432
    def square(a,x,y,scale=1):
        return a.convert('RGB').transform((s,s),Image.Transform.AFFINE,(scale,0,x-s/2*scale,0,scale,y-s/2*scale),Image.Resampling.BICUBIC,fillcolor='white')
    face=square(Image.open(REF/'orig_faces.png'),317.5,209.5)
    k=155/364
    side=square(Image.open(REF/'orig_turnaround.png'),762.5,9.5+k*200,k)
    font=ImageFont.truetype('DejaVuSans.ttf',13)
    small=ImageFont.truetype('DejaVuSans.ttf',11)
    o=Image.new('RGB',(s*3+14,s*2+2*37),'#ecedf4')
    d=ImageDraw.Draw(o)
    for i,(nm,ref) in enumerate([('front',face),('side',side)]):
        render=Image.open(OUT/(nm+'.jpg')).convert('RGB').resize((s,s),Image.Resampling.LANCZOS)
        for j,(title,pic) in enumerate([('ORIGINAL',ref),('OVERLAY    /    50%',Image.blend(ref,render,.5)),('V8    /    '+nm.upper(),render)]):
            x,y=j*(s+5)+2,(s+37)*i
            o.paste(pic,(x,y+32))
            d.text((x+10,y+8),title,font=font,fill='#39425d')
            d.text((x+295,y+9),'364 px    /    247.5 mm',font=small,fill='#646d83')
    o.save(OUT/'overlay.jpg',quality=98,subsampling=0)
if __name__=='__main__':comparison()
