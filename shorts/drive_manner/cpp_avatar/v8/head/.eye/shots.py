from eye_review import *
cams=dict(single=zoom(0,1),
          m1=dict(x=-.039,z=.075,at=236,range=92,angle=-17,roll=14,tilt=3,face={'smile':.87,'lookRight':.28}),
          m3=dict(x=-.038,z=.075,at=237,range=85,angle=19,roll=-17,tilt=-5,face={'smile':.27,'lookLeft':.58}),
          both=dict(at=233,range=212),front=0)
for tag,src in [('start','.eye/F1.glb'),('final','head_b.glb')]:
 render(tag,cams,src,876)
