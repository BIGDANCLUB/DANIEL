import cv2,numpy as np,sys
n=sys.argv[1:]; a=[cv2.imread(f'art/out/{x}.png') for x in n]
for x,i in zip(n,a): cv2.imwrite(f'art/out/{x.replace("thumb_","thumbnail_")}.jpg',i,[cv2.IMWRITE_JPEG_QUALITY,92])
row=np.hstack([cv2.resize(i,(860,484),interpolation=cv2.INTER_AREA) for i in a])
sm=np.hstack([cv2.copyMakeBorder(cv2.resize(cv2.resize(i,(168,94),interpolation=cv2.INTER_AREA),(504,282),interpolation=cv2.INTER_NEAREST),20,20,178,178,cv2.BORDER_CONSTANT,value=(255,255,255)) for i in a])
cv2.imwrite('art/out/compare.jpg',np.vstack([row,sm]),[cv2.IMWRITE_JPEG_QUALITY,90])
