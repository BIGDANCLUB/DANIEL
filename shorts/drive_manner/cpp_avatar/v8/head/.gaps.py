import hair,face
from mesh import *
hair.make_hair()
finish()
for m in PARTS:
 if m.name.startswith(('Fringe','Part ','Fly','Falling','Sweep','Separation','Thread ','Wisp1','Cheek1','Thread1')):
    q=[(round(float((z-face.surf(x,y))*.68),2),round(x),round(y)) for x,y,z in m.p if y>=109 and abs(x)<face.profile(y)[0]]
    print(m.name,min(q),max(q))
for m in PARTS:
 if min(m.p[:,1])<=9.05:print(m.name,m.p[m.p[:,1].argmin()])
