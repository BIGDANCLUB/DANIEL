import sys
from PIL import Image, ImageDraw
L=['neutral','smile','happy','openSmile','grin','aa','ih','ou','ee','oh','sad','worried','surprised','angry','notice','press','relaxed','delight']
m=Image.new('RGB',(9*260,4*200),'white'); d=ImageDraw.Draw(m)
for i,e in enumerate(L):
    for j,k in enumerate('ab'):
        x,y=(i%9)*260,(i//9)*400+j*200; m.paste(Image.open(f'.tmp/m{k}_{e}.jpg').resize((258,194)),(x,y)); d.text((x+4,y+3),e,fill='blue')
m.save(sys.argv[1],quality=93)
