from PIL import Image,ImageFilter,ImageDraw,ImageChops,ImageEnhance
import sys; S=sys.argv[1]+'/'; T=S+'th/sd/'        # folder with th3/P_0.png (view) and th3/W_0.png (lines); writes th/sd/near_b.jpg, near_c.jpg
n=Image.open(S+'th3/P_0.png').convert('RGB'); n=ImageEnhance.Color(n).enhance(1.25); w=Image.open(S+'th3/W_0.png').convert('L')
d=Image.new('L',w.size,255); ImageDraw.Draw(d).rectangle((230,535,1098,606),fill=70); w=ImageChops.multiply(w,d)
w=Image.composite(w.filter(ImageFilter.MaxFilter(3)),w.filter(ImageFilter.GaussianBlur(.7)).point(lambda v:min(255,int(v*1.1))),Image.linear_gradient('L').rotate(90).resize(w.size).point(lambda v:255 if v<128 else 0)); base=Image.blend(Image.new('RGB',n.size,(4,26,60)),n,.12); glow=w.filter(ImageFilter.GaussianBlur(7))
W=Image.composite(Image.new('RGB',n.size,(90,230,255)),base,glow.point(lambda v:int(v*.45))); W=Image.composite(Image.new('RGB',n.size,(170,245,255)),W,w)
for name,x in (('near_b',1390),('near_c',470)):
    m=Image.new('L',n.size); ImageDraw.Draw(m).polygon([(0,0),(x+90,0),(x-90,1080),(0,1080)],fill=255); o=Image.composite(W,n,m); ImageDraw.Draw(o).line([(x+90,0),(x-90,1080)],fill=(170,245,255),width=9); o.save(T+name+'.jpg',quality=95)
