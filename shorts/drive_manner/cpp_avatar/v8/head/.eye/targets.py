from eye_review import *
import math
def level(img,center,angle,diam,w=600,h=360):
 img=img.rotate(angle,resample=Image.Resampling.BICUBIC,center=center)
 x,y=center
 return img.crop((x-diam*1.2,y-diam*.60,x+diam*1.2,y+diam*.84)).resize((w,h),Image.Resampling.LANCZOS)
s=Image.open(HERE/'../review/eye_target_video.jpg')
canvas=Image.new('RGB',(1200,1080),'#fffbf5')
for i,im in enumerate([level(s,(110,143),23,112),level(s,(158,562),-14,114),level(s,(1400,516),6,101),level(s,(1304,145),11,91),level(frame('F1','other') if (OUT/'.F1_other.jpg').exists() else frame('F1','eye').transpose(Image.Transpose.FLIP_LEFT_RIGHT),(386,413),0,245),level(frame('F2','other'),(386,413),0,245)]):
 canvas.paste(im,((i%2)*600,(i//2)*360))
canvas.save(WORK/'compare_f2.jpg',quality=96,subsampling=0)
