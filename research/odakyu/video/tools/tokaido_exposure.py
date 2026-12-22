"""同じショットの代表フレームから固定した黒点・露出・白点・彩度を設定。"""
from tokaido_cuts import *
def analyse(which):
    result={}
    with browser() as c:
        rows=collect(c)
        c.eval("""(async()=>{for(const rows of (await import('./src/shots.js')).shots.values())for(const q of rows)q.light=null;})()""")
        source=(ROOT/'tools/review_v5.js').read_text('utf8')
        c.eval(source.replace('await window.renderAt(t);','await window.renderAt(t); reviewFrame.optics.combine(direct(t));'))
        for r in rows:
            key=r['scene']+'-'+str(r['index'])
            if which.startswith('keys=') and key not in which[5:].split(','):continue
            if which=='low' and 'low' not in r:continue
            if which=='later' and r['scene'] not in ('p2_tokyo','opening','p1_mid','ranking','p1_odawara','p2_odawara','p2_hiratsuka','p2_recovery','p1_west','p2_west','p2_yugawara','defs','scale','summary'):continue
            if which=='maps' and r['tags']:continue
            vals=[]
            for u in np.linspace(.008,.992,7 if 'low' in r or r['start']==0 else 3):
                t=r['start']*(1-u)+u*r['end']
                a=stats([c.eval(f'sampleLight({t:.5f})')])
                vals.append([a[i] for i in (0,2,3,6)])
            result[key]=vals
            if len(result)%25==0:print(key,len(result),flush=True)
    return result
def tune(data):
    curves={}
    for k,rows in data.items():
        arr=np.array(rows)
        black,mid,white,sat=arr.T
        shadow=max(16,max(black)+2)
        hi=min(243,min(white)-3)
        gray=np.median(mid)
        # 極端な陰・日なたでも階調が逆転しない点を選ぶ。
        if hi-shadow<72:raise ValueError('被写体の遮蔽を確認 '+k)
        center=np.clip(gray,max(65,shadow+34),min(184,hi-28))
        target=np.clip(center,113,130)
        if min(mid)<97:target=max(121,target)
        if max(mid)>144:target=min(124,target)
        if k=='p2_tokyo-1':target=127
        color=min(2.35,max(1,59/min(sat)))
        curves[k]=[round(float(x),3) for x in (shadow,center,hi,target,color)]
    save('curves.json',curves)
    (ROOT/'graphics/src/exposure.js').write_text('// tools/tokaido_exposure.py で測った各カットの黒点・中間・白点・仕上げの中間・彩度。\nexport const exposure='+json.dumps(curves,ensure_ascii=False,indent=None,separators=(',',':')).replace('],','],\n')+';\n',encoding='utf8')
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'all'
    data=read('rawLight.json') if (DEST/'rawLight.json').exists() else {}
    if mode!='tune':data.update(analyse(mode))
    save('rawLight.json',data);tune(data)
