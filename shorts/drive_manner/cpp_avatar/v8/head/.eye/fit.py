from eye_review import *
from math import radians
tag=sys.argv[1]
src=sys.argv[2] if len(sys.argv)>2 else 'head_b.glb'
model=WORK/'fit.vrm'
subprocess.run(['python3','-B','assemble.py',str(model),str(HERE/src)],cwd=HERE/'../merge',check=True)
views={'front':0,'left':-35,'right':35,'side':90,
       'm3':dict(angle=18,tilt=-7,at=222,roll=-20,range=340,face={'smile':.75,'lookLeft':.3}),
       'm1':dict(angle=-17,tilt=3,at=222,roll=14,range=340,face={'smile':.94,'lookRight':.5}),
       'm6':dict(angle=0,at=217,range=340,face={'openSmile':.88}),
       'smile':dict(angle=-25,at=217,range=340,face={'closedSmile':1})}
views.update({k:zoom(*ZOOM[k]) for k in ('eye','minus','near','profile')})
try:render(tag,views,'.eye/fit.vrm',620)
finally:model.unlink(missing_ok=True)
s=Image.new('RGB',(4*400,3*400),'#fcfafc')
for i,k in enumerate(views):
 im=frame(tag,k).resize((398,398),Image.Resampling.LANCZOS)
 s.paste(im,(400*(i%4),400*(i//4)))
s.save(WORK/(tag+'.jpg'),quality=93,subsampling=0)
