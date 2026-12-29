"""Optional checks for legacy standing clips. This does not write to the original VRM."""
from verify import *

def test(take):
    tracks=V7['extras']['minasePerformance']['takes'][take]['tracks']
    count=max(len(q)//4 for name,q in tracks if name in names)
    frames=list(range(count))
    matrices().update(matrices(samples=tuple((take,i) for i in frames)))
    issues={}
    for i in frames:
        mode=f'{take}_{i}'
        C=check_pose(mode)['intersections']
        if C:issues[i]=C
    print(take,len(frames),'samples',len(issues),'with contact')
    return dict(frames=frames,intersections=issues,adjusted=take not in ('StepBack','Walk','WalkToCafe'))

if __name__=='__main__':
    model()
    report={n:test(n) for n in V7['extras']['minasePerformance']['takes'] if n not in ('Drive','Itadakimasu')}
    (OUT/'standing_takes.json').write_text(json.dumps(report,indent=2)+'\n')
    if any(d['intersections'] for d in report.values()):sys.exit(1)
