from face import *
import hair
from PIL import Image
def check(w,cam,path,height=880):
    width=930
    sheet=Image.new('RGB',(width*3,height*2),(208,208,210))
    for k,key in enumerate(views):
        portrait(w,cam,k)
        cam.data.lens*=1254/width
        cam.data.shift_x*=1254/width
        cam.data.shift_y=(w.cams[k,1]-height/2)/width
        ref=Image.open(ROOT/'turn'/f'{w.name}_face_{key}.png')
        sheet.paste(ref.crop((627-width//2,0,627+width//2,height)),(k*width,0))
        src=TMP/f'{w.name}_{key}.jpg'
        render(src,width,height,9)
        sheet.paste(Image.open(src),(k*width,height))
    sheet.save(path,quality=96,subsampling=0)
if __name__=='__main__':
    for n in sys.argv[1:] or ['mike','emily']:
        reset();w=Actor(n)
        features(w);skin(w);details(w);hair.make(w)
        check(w,studio(),OUT/f'face_check_{n}.jpg')
