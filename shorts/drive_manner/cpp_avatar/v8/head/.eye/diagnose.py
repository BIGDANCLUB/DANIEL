import sys
from eye_check import *
doc,acc=read(source=Path(sys.argv[1] if len(sys.argv)>1 else 'head_b.glb'))
def points(label,pose):
 m=next(m for m in doc['meshes'] if m['name']==label)
 p=m['primitives'][0];base=acc(p['attributes']['POSITION'])
 q=(base-[0,Y0,0])/(S,-S,S)
 for k,t in zip(m['extras']['targetNames'],p['targets']):
  if k in pose:q+=pose[k]*acc(t['POSITION'])/(S,-S,S)
 tri=acc(p['indices']).reshape(-1,3)
 return q,q[tri],acc(p['attributes']['TEXCOORD_0'])
for state in ['relaxed','surprised','angry','smile','blink','sad','']:
 for gaze in ['lookUp','lookDown','lookLeft','lookRight','']:
  pose={state:1.,gaze:1.}
  ir,tri,_=points('Iris',pose)
  sk,skin,_=points('Face',pose)
  whitem=next(m for m in doc['meshes'] if m['name']=='EyeWhite')['primitives'][0]
  sh,lht,_=points('EyeShine',pose)
  wh,white,_=points('EyeWhite',pose)
  white=white[(acc(whitem['attributes']['TEXCOORD_0'])[acc(whitem['indices']).reshape(-1,3)][:,:,1]<.9).all(1)]
  skin=skin[((skin[:,:,1]>184)&(skin[:,:,1]<295)&(skin[:,:,2]>63)).all(axis=1)]
  def measure(label, base):
   p,_,uv=points(label,pose)
   val=projected_gap(p,base)*S*1000
   j=np.argmin(val)
   if val[j]<.50:print('     ',label,round(val[j],4),j,'uv',uv[j].round(3),'xyz',p[j].round(3))
  if state=='relaxed' or gaze=='lookUp':
   print(state,gaze)
   measure('Lash',tri)
   measure('LidLine',tri)
  val=projected_gap(ir,skin)*S*1000
  val[~np.isfinite(val)]=-100.
  j=np.argmax(val)
  w=projected_gap(ir,white)*S*1000
  cover=w[val<-20]
  if val[j]>-.16 or cover.min(initial=5)<.06:print(' ',state,gaze,'max iris through face',round(val[j],4),ir[j].round(2), 'min iris/white gap',round(cover.min(initial=5),4))
