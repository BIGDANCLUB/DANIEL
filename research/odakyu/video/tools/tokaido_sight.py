from tokaido_roofs import *
for slug,aim,R in [('shimbashi',[157,50,49],1080),('tokyo',[-35,47,35],861)]:
    meta=json.loads((ROOT/'graphics/geo'/(slug+'.json')).read_text('utf8'))
    targets=[[q['x'],q['h'],-q['y']] for q in meta['landmarks']] if slug!='tokyo' else [[-70.307,27.06,25.499],[-157.976,203.952,135.355]]
    t=triangles(slug);lo=t.min(1);hi=t.max(1)
    for deg in ([43,48,53,58,63] if slug!='tokyo' else [38,40,42,44,46]):
        a=deg*np.pi/180
        valid=[[],[],[]]
        angles=range(-180,180,4) if slug!='tokyo' else range(-113,-93)
        for angle in angles:
            b=angle*np.pi/180
            cam=aim+R*np.array([np.sin(b)*np.cos(a),np.sin(a),np.cos(b)*np.cos(a)])
            for i,p in enumerate(targets):
                if not inspect(t,lo,hi,np.array(p),np.array([cam]))[1]:
                    valid[i].append(angle)
        print(slug,deg,'共通',sorted(set.intersection(*map(set,valid[:len(targets)]))),'2点',sorted(set(valid[0])&set(valid[1])),flush=True)
