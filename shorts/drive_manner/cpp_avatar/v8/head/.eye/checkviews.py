import sys
from eye_check import *
p=Path('eye_check.py').read_text()
s=p[p.index('def poses('):p.index('    combos=0')]+"""    check_views(morph,tris,gazes)
""" + p[p.index('def check_views('):p.index('def main():')]
s=s.replace("assert not any(q.get(k)==1 for k in ('blink','delight','smilingEyes','closedSmile')),(a,q)", """if any(q.get(k)==1 for k in ('blink','delight','smilingEyes','closedSmile')):
                    print('shut',a,q,gaze,len(points),np.mean(points,axis=0) @ rotate.T)""")
s=s.replace("assert np.isfinite(gap).all(),('floating shine',a,pose)", """if not np.isfinite(gap).all():
                    print('floating',a,pose,len(points),np.mean(points,axis=0)@rotate.T)""")
s=s.replace("angles=[0,35,-35,65,-65,85,-85,90,-90]","angles=[65,85,90]")
s=s.replace("    return dict(angles=", "    print(count,visible)\n    return dict(angles=")
if len(sys.argv)>2:s=s.replace("(y>182)&(y<291)&(abs(x)<100)&(abs(x)>7)&(z>60)", "(y>172)&(y<293)")
exec(s)
poses(read(source=Path(sys.argv[1])))
