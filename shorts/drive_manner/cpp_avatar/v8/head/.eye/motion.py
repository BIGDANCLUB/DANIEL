from eye_review import *
from expression import KEYS
tag=sys.argv[1]
src=sys.argv[2] if len(sys.argv)>2 else 'head_b.glb'
names=['neutral']+KEYS
list1={k:dict(at=233,range=204,face={} if k=='neutral' else {k:1}) for k in names}
render(tag,list1,src,480)
s=Image.new('RGB',(4*400,7*179),'#f7f6f9')
d=ImageDraw.Draw(s)
for i,k in enumerate(names):
 im=frame(tag,k).crop((0,143,480,323)).resize((399,150),Image.Resampling.LANCZOS)
 x,y=i%4*400,i//4*179
 s.paste(im,(x,y+27))
 d.text((x+8,y+1),k,fill='#322638',font=ImageFont.truetype('DejaVuSans.ttf',18))
s.save(WORK/(tag+'-motion.jpg'),quality=96,subsampling=0)
