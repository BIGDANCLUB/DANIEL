import sys
from eye_check import *
exec(open('.eye/diagnose.py').read().split('for state in')[0])
issues={}
for state in ['relaxed','surprised','scream','angry','worried','smile','blink','sad','delight','closedSmile','smilingEyes','grin','notice','openSmile','']:
 for g in [{},{'lookUp':1},{'lookDown':1},{'lookLeft':1},{'lookRight':1},{'lookUp':1,'lookLeft':1},{'lookDown':1,'lookLeft':1},{'lookUp':1,'lookRight':1},{'lookDown':1,'lookRight':1}]:
  pose={state:1.,**g}
  ir,tri,uv=points('Iris',pose)
  sk,skin,_=points('Face',pose)
  sh,lht,_=points('EyeShine',pose)
  la,lash,_=points('Lash',pose)
  wh,white,_=points('EyeWhite',pose)
  whitem=next(m for m in doc['meshes'] if m['name']=='EyeWhite')['primitives'][0]
  white=white[(acc(whitem['attributes']['TEXCOORD_0'])[acc(whitem['indices']).reshape(-1,3)][:,:,1]<.9).all(1)]
  skin=skin[((skin[:,:,1]>184)&(skin[:,:,1]<290)&(skin[:,:,2]>57)).all(axis=1)]
  def record(name,val,base):
   j=np.argmin(val)
   if val[j]<issues.get(name,[1.e6])[0]:
    issues[name]=[round(val[j],5),pose,base[j].round(2)]
  if state=='relaxed' and len(sys.argv)>2:
   ir[:,2]-=float(sys.argv[2]);tri[:,:,2]-=float(sys.argv[2])
   sh[:,2]-=float(sys.argv[2]);white[:,:,2]-=float(sys.argv[3])
  val=projected_gap(ir,skin)
  w=projected_gap(ir,white)
  w[np.isfinite(val)]=np.inf
  val[~np.isfinite(val)]=-np.inf
  closest=projected_gap(la,tri)
  st='relaxed ' if state=='relaxed' else 'other '
  d='diagonal ' if len(g)>1 else 'simple '
  record(st+d+'skin to iris',-val,ir)
  record(st+d+'iris to white',w,ir)
  record(st+d+'lash to iris',closest,la)
  record(st+d+'glint to iris',projected_gap(sh,tri),sh)
  if val.max()>0 or w.min()<.01:print('issue',pose,round(val.max(),3),round(w.min(),3))
for k,v in sorted(issues.items()):print(k,*v)
