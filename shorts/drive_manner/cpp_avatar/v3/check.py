"""Verify actual deliverables, including paired GLB / VRM renders."""
import hashlib, json, struct, subprocess, sys, re
from pathlib import Path
from PIL import Image, ImageChops, ImageStat
out=Path('out/v3')
tmp=Path('v3/.tmp')
def read(f):
    return json.loads((out/(f+'.json')).read_text())
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def assets():
    schema=read('schema_vrm')
    assert schema['checksPassed']
    takes=schema['takes']
    assert {k:round(v*30) for k,v in read('loaded_v3')['clips']}==takes
    assert set(read('loaded_vrm')['takes'])==set(takes)
    pairs=re.search(r'const pairs=\[(.*?)\]',Path('v3/contact.mjs').read_text())[1]
    pairs=re.findall(r"'([^']+)'",pairs)
    report={'fps':30,'takes':takes,'models':{},'surfacePairs':pairs,
        'sampling':'Post-morph, post-skin mesh intersections at 30 Hz, including the endpoint of every take. Visible materials except ink hulls. Stage objects only when present.','renders':{}}
    for ext,key in [('glb','v3'),('vrm','vrm')]:
        file=Path('out')/('minase_v3.'+ext)
        with file.open('rb') as f:
            magic,ver,n,size,kind=struct.unpack('<4sIII4s',f.read(20))
            assert (magic,ver,n,kind)==(b'glTF',2,file.stat().st_size,b'JSON')
            doc=json.loads(f.read(size))
        stats=read('validator_'+key)
        assert stats['issues']['numErrors']==stats['issues']['numWarnings']==0
        assert len(doc['skins'][0]['joints'])==73
        assert all('uri' not in image for image in doc['images'])
        assert all('uri' not in buf for buf in doc['buffers'])
        tris=outline=vertices=0
        for mesh in doc['meshes']:
            for p in mesh['primitives']:
                count=doc['accessors'][p['indices']]['count']//3
                tris+=count
                vertices+=doc['accessors'][p['attributes']['POSITION']]['count']
                if doc['materials'][p['material']]['name']=='Contour':outline+=count
        assert tris==stats['info']['totalTriangleCount']
        assert vertices==stats['info']['totalVertexCount']
        checks=read('contact_'+ext)['checks']
        assert {k:o['frames']-1 for k,o in checks.items()}==takes
        assert not any(o['intersections'] for o in checks.values())
        report['models'][ext]=dict(bytes=n,sha256=sha(file),triangles=tris,
          ink=outline,surface=tris-outline,vertices=vertices,checkedFrames=sum(takes.values())+len(takes),intersections=0,errors=0,warnings=0)
    for name in ['drive_three_quarter','notice','itadakimasu','grip','profile','hair_ends']:
        ref=Image.open(out/(name+'.png')).convert('RGB')
        vrm=Image.open(tmp/('checkVRM_'+name+'.png')).convert('RGB')
        delta=ImageStat.Stat(ImageChops.difference(vrm,ref))
        mae=sum(delta.mean)/3
        assert mae<.1,(name,mae)
        report['renders'][name]={'size':ref.size,'rgb8_mean_absolute_difference':round(mae,6)}
    for name in ['motion','motion_raise','motion_turn','motion_walk','compare_v2_v3','reference','expressions','dialogue','scenes','driving','knee_and_grip']:
        Image.open(out/(name+'.jpg')).verify()
    assert (out/'preview.html').is_file()
    print('Checks passed',report['models']['glb'],len(pairs),'surface pairs')
    (out/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
def movies():
    report={}
    for name,n in [('notice',63),('itadakimasu',60),('pudding',60),('drive',90),('motion',270)]:
        file=out/(name+'.mp4')
        streams=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-print_format','json','-show_streams',str(file)]))['streams']
        assert len(streams)==1
        s=streams[0]
        assert s['codec_type']=='video' and s['codec_name']=='h264' and s['r_frame_rate']=='30/1'
        assert int(s['nb_frames'])==n and s['height']*9==s['width']*16
        subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(file),'-f','null','-'],check=True)
        report[name]={'frames':n,'fps':30,'width':s['width'],'height':s['height'],'sha256':sha(file)}
    (out/'movies.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Decoded all five silent videos')
if __name__=='__main__':
    if '--movies' in sys.argv:movies()
    else:assets()
