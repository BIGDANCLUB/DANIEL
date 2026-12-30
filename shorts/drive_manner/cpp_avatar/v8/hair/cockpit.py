"""Optional episode 19 check. Assemble only in hair/.work and erase the VRM."""
import sys
from review_views import HERE,WORK,URL,OUT,os,subprocess,json,sheet
def cockpit():
    WORK.mkdir(exist_ok=True)
    path=WORK/'car.vrm'
    os.environ['TMPDIR']=str(WORK)
    try:
        subprocess.run([sys.executable,'-B','assemble.py',str(path),'../head/head_b.glb'],cwd=HERE/'../merge',check=True)
        args=json.dumps({'vrm':URL+'hair/.work/car.vrm'})
        data=subprocess.run(['node','probe.cjs',URL+'hair/cockpit.mjs','check',args],cwd=HERE,stdout=subprocess.PIPE,text=True,check=True)
        results={}
        for line in data.stdout.splitlines():
            key,_,value=line.partition(' ')
            if key in ('wheel','drape'):results[key]=json.loads(value)
            else:print(line[:120])
        assert len(results['wheel'])==8
        assert results['drape'] and all(abs(v-1)<1e-5 for v in results['drape'].values())
        (OUT/'cockpit.json').write_text(json.dumps(results,indent=2)+'\n')
        sheet(['car_mLeft_0','car_mClose_0','car_mF_-40','car_mF_40'],'cockpit',736,2)
    finally:
        path.unlink(missing_ok=True)
if __name__=='__main__':cockpit()
