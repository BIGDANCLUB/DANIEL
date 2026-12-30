import sys
from eye_check import *
exec(open('.eye/cross.py').read().split('result={}')[0])
def view(A,a):
 co,si=np.cos(np.deg2rad(a)),np.sin(np.deg2rad(a))
 return A@np.array([[co,0,si],[0,1,0],[-si,0,co]])
def facefwd(t):
 ab,ac=(t[:,1:]-t[:,:1]).transpose(1,0,2)
 return np.cross(ab,ac)[:,2]<0
def front(t):return t[facefwd(t)]
gazes=[{},*({k:1.} for k in LOOK),*({v:1.,h:1.} for v,h in product(LOOK[:2],LOOK[2:]))]
phases=['blink','angry','sad','surprised','relaxed','scream','worried','openSmile','smile','grin','delight','notice','smilingEyes','closedSmile','']
settings=[{k:1} for k in phases]+[{'blink':b,'smile':s} for s,b in product([0,.5,1],[.4,.8,.98,1])]
bad=[]
seen=0
for q in settings:
 _,skin=part('Face',q)
 _,lash=part('Lash',q)
 _,white=part('EyeWhite',q)
 for a in (0,35,-35,65,85,90):
  sf=front(view(skin,a));lf=front(view(lash,a));wf=front(view(white,a))
  for gaze in gazes:
   pose=q|gaze
   _,iris=part('Iris',pose)
   _,shine=part('EyeShine',pose)
   gh=front(view(shine,a))
   if not len(gh):continue
   pts=np.unique(gh.reshape(-1,3),axis=0)
   ir=front(view(iris,a))
   visible=(projected_gap(pts,sf)>0)&(projected_gap(pts,lf)>0)&(projected_gap(pts,wf)>0)
   if not visible.any():continue
   seen+=1
   if any(q.get(k)==1 for k in ('blink','delight','smilingEyes','closedSmile')):
    bad.append(('shut',a,pose,int(visible.sum()),len(pts)))
   hits=projected_gap(pts[visible],ir)
   if (~np.isfinite(hits)).any():
    bad.append(('outside',a,pose,int((~np.isfinite(hits)).sum()),int(visible.sum())))
print('total',len(gazes)*len(settings)*6,'visible',seen,'bad',len(bad))
print(*bad[:12],sep='\n')
