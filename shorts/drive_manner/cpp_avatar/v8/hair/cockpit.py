"""Optional episode 19 check. Assemble only in hair/.work and erase the VRM."""
import sys
from review_views import HERE,WORK,URL,OUT,os,subprocess,json,sheet
from build import read_glb,write_glb,MERGED

def match_review_actor(path):
    """Keep the assembled hair and use the exact v8n face and body from review.
    The merge scripts can be edited before the next actor build lands.
    assemble.py appends the replacement hair after the two actor skins.
    """
    doc,local=read_glb(path)
    live,actor=read_glb(MERGED)
    hair,_=read_glb(HERE/'hair.glb')
    def prefix(key):
        return len(doc[key])-len(hair[key])
    for k in ('meshes','skins','materials','bufferViews'):
        n=prefix(k)
        assert doc[k][:n]==live[k][:n], 'v8n actor layout changed: '+k
    cut=doc['bufferViews'][prefix('bufferViews')]['byteOffset']
    n=prefix('accessors')
    if local[:cut]!=actor[:cut] or doc['accessors'][:n]!=live['accessors'][:n]:
        doc['accessors'][:n]=live['accessors'][:n]
        write_glb(path,doc,actor[:cut]+local[cut:])
        print('Using the face and body from',MERGED.name)

def cockpit():
    WORK.mkdir(exist_ok=True)
    path=WORK/'car.vrm'
    os.environ['TMPDIR']=str(WORK)
    try:
        subprocess.run([sys.executable,'-B','assemble.py',str(path),'../head/head_b.glb'],cwd=HERE/'../merge',check=True)
        match_review_actor(path)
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
