from joint_tests import *

def samples():
    s=reset();r=load('mike');cam=studio();s.render.threads=4
    s.cycles.max_bounces=1
    for group,cases in [('hands',HANDS),('elbow',[(a,t) for a in (0,45,90,135) for t in (-80,0,80)]),
                        ('shoulder',[(1,0,0),(0,-1,0),(0,0,1),(-.65,-.76,-.1)]),('knee',[90,130])]:
        if len(sys.argv)>1 and group not in sys.argv:continue
        images=[]
        for i,c in enumerate(cases):
            neutral(r)
            if group=='hands':
                hand_pose(r,'Left',c)
                view(cam,.935,.303,-53,x=.555,y=-.04,pitch=17)
                tag=c.upper()
            elif group=='elbow':
                flex(r,'LeftForeArm',*c)
                view(cam,1.26,.48,-65,x=.34,y=-.074,pitch=17)
                tag=f'{c[0]}°    {c[1]:+}°'
            elif group=='shoulder':
                aim_arm(r,'Left',c)
                view(cam,1.49,.72,-22,x=.182,y=-.04,pitch=7)
                tag=['SIDE','FRONT','UP','ACROSS'][i]
            else:
                flex(r,'LeftUpLeg',c);flex(r,'LeftLeg',c)
                update()
                center=r.pose.bones['LeftLeg'].head.lerp(r.pose.bones['LeftUpLeg'].head,.4)
                view(cam,center.z,.89,-73,x=center.x,y=center.y,pitch=12)
                tag=f'KNEE / HIP    {c}°'
            path=TMP/f'joint_{group}_{i}.jpg'
            update();render(path,368,368,3)
            images.append((path,tag))
            if group=='elbow' and i==5:
                tile(images,3,J/'elbow_1.jpg',368,368);images=[]
        tile(images,3 if group in ('hands','elbow') else 2,J/(group+'.jpg'),368,368)
if __name__=='__main__':samples()
