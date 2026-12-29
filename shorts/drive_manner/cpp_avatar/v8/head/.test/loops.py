from face import *
from inspect_form import winding
for k in ['', 'blink', 'smilingEyes','angry','surprised','scream','sad','worried','relaxed','lookLeft']:
  m=make_face(k)
  p=np.array(m.p)
  for name,loop in m.topology.items():
    if name[1]>0:continue
    q=p[np.asarray(loop[:12]),:2]
    a=q[:-1];b=q[1:];c=np.roll(b,-1,axis=1);d=np.roll(a,-1,axis=1)
    det=lambda u,v:u[...,0]*v[...,1]-u[...,1]*v[...,0]
    areas=np.stack([det(b-a,c-a),det(c-a,d-a)],axis=-1)*name[1]
    if name[0]=='eye':
      print(k,round(areas.max(),6),'max',np.unravel_index(areas.argmax(),areas.shape),'flipped',np.argwhere(areas>=0)[:4].tolist())
      if k=='blink': print(q[-2:,[0,1,2,-2,-1]].round(4))
