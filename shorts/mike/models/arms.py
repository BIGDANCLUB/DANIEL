"""Compare the dressed silhouette to the normalized original photographs."""
from girth import *

def flex(r,side):
    s=1 if side=='Left' else -1
    rotate(r,side+'Shoulder',xyz_rotation(0,-s*15,0))
    point(r,side+'Arm',(s,-.04,-.14),-s*65)
    point(r,side+'ForeArm',(-s*.16,-.24,1),s*5)
    point(r,side+'Hand',(-s*.46,-.07,1),s*8)
    curl(r,side,81)
    for j,d in enumerate([(s*-.84,-.45,.25),(-s*.81,-.31,.31),(s*.27,-.12,.82)],1):point(r,side+"HandThumb"+str(j),d)

def shots(test):
    s=reset();r=load('mike')
    c=studio()
    w,h=(640,456) if test else (1520,1080)
    for a in ([1] if 'flex' in sys.argv else [0,180,1]):
        if 'single' in sys.argv and a!=int(sys.argv[-1]):continue
        if a==1:
            for side in ['Left','Right']:flex(r,side)
            bpy.context.view_layer.update()
            print('flex',[(k.name,k.value) for k in part(r,'Skin').data.shape_keys.key_blocks if k.name.startswith('Flex')],flush=True)
            view(c,1.617,1.29,0)
        else:view(c,1.222,1.295,a)
        render(TMP/f'arm{a}.jpg',w,h,2 if test else 4)

def proof():
    w,h=1520,1080
    canvas=Image.new('RGB',(2*w,3*h),(175,175,175))
    for i,a in enumerate((0,180)):
        img=Image.open(SRC/f'mike_{a:03d}.png')
        _,b,scale=source(a)
        # 1.295 m in the camera at dressed height ~1.91 m.
        fac=1.91/1.88
        dx=64.75*scale/fac;dy=dx*h/w
        y=b-122.2*scale/fac
        canvas.paste(img.crop((512-dx,y-dy,512+dx,y+dy)).resize((w,h),Image.Resampling.LANCZOS),(i*w,0))
        canvas.paste(Image.open(TMP/f'arm{a}.jpg'),(i*w,h))
    im=Image.open(TMP/'arm1.jpg')
    canvas.paste(im,(0,2*h))
    canvas.paste(im.crop((768,174,1520,709)).resize((w,h),Image.Resampling.LANCZOS),(w,2*h))
    canvas.save(OUT/'mike_arms.jpg',quality=96,subsampling=0)
if __name__=='__main__':
    if 'proof' not in sys.argv:shots('test' in sys.argv)
    if 'test' not in sys.argv and 'single' not in sys.argv:proof()
