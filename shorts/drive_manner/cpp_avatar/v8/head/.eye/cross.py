import sys, itertools
from eye_check import *
doc,acc=read(source=Path(sys.argv[1]))
meshes={}
for m in doc['meshes']:
 name=m['name']
 if name not in EYE:continue
 p=m['primitives'][0];a=p['attributes']
 P=(acc(a['POSITION'])-[0,Y0,0])/(S,-S,S)
 D={k:acc(t['POSITION'])/(S,-S,S) for k,t in zip(m['extras']['targetNames'],p['targets'])}
 f=acc(p['indices']).reshape(-1,3)
 if name=='EyeWhite':f=f[(acc(a['TEXCOORD_0'])[f,1]<.90).all(1)]
 if name=='Face':f=f[((P[f,1]>185)&(P[f,1]<290)&(P[f,2]>60)&(P[f,0]>10)).all(axis=1)]
 else:f=f[(P[f,0]>10).all(axis=1)]
 meshes[name]=(P,D,f)
def part(name,pose):
 P,D,f=meshes[name]
 xyz=P.copy()
 for k,v in pose.items():
  if k in D:xyz+=v*D[k]
 if name=='Iris' and len(sys.argv)>2:
  xyz[:,2]-=float(sys.argv[2])*(pose.get('lookLeft',0)+pose.get('lookRight',0))
 if name=='EyeWhite' and len(sys.argv)>3:xyz[:,2]-=float(sys.argv[3])
 return xyz,xyz[f]
result={}
def measure(k,v,points,pose):
 j=np.argmin(v)
 if k not in result or v[j]<result[k][0]:
  result[k]=(float(v[j]),pose,points[j].round(3).tolist())
def test(pose):
 _,skin=part('Face',pose)
 _,white=part('EyeWhite',pose)
 for gaze in gazes:
  s=pose|gaze
  p,t=part('Iris',s)
  p=p[p[:,0]>10]
  d=projected_gap(p,skin)
  q=np.isfinite(d)
  if q.any():measure('skin',-d[q],p[q],s)
  if (~q).any():measure('white',projected_gap(p[~q],white),p[~q],s)
  if 'relaxed' in s or 'blink' in s:
   h='relaxed' if 'relaxed' in s else 'blink'
   if q.any():measure(h+' skin',-d[q],p[q],s)
   if (~q).any():measure(h+' white',projected_gap(p[~q],white),p[~q],s)
phases=['blink','angry','sad','surprised','relaxed','scream','worried','openSmile','smile','grin','delight','notice','smilingEyes','']
gazes=[{},*({k:1.} for k in LOOK),*({v:1.,h:1.} for v,h in product(LOOK[:2],LOOK[2:]))]
settings=[{k:1} for k in phases]+[{k:f,k2:1-f} for (k,k2),f in product(itertools.combinations(phases,2),(.25,.5,.75))]
for q in settings:test(q)
print('tested',len(settings)*len(gazes))
for k,v in result.items():print(k,v)
