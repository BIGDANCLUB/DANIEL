"""屋根点の全可動範囲に重ならない名札の位置を探す。"""
from review_tokaido import *
def gather(c):
    return c.eval("""(async()=>{
      const {cities,direct}=reviewFrame;
      const {setView}=await import('./src/city.js'),{annotations}=await import('./src/landmarks.js');
      const {probe}=await import('./src/visual-events.js'),g=probe();
      const stations={};
      let d;
      g.inspectTags=cards=>{
        const list=stations[d.target]??={};
        for(const q of cards){
          if(q.k*g.globalAlpha<.25)continue;
          const l=list[q.text]??={width:0,size:0,points:[],origin:[q.cx,q.cy]};
          const info=g.found.find(v=>v.text===q.text);
          l.width=Math.max(l.width,Math.round(info.w));
          l.size=Math.max(l.size,info.size);
          l.points.push([Math.round(q.x),Math.round(q.y)]);
        }
      };
      for(let i=0;i<TIMELINE.duration*60;i+=5){
        d=direct(i/60);
        if(d.city<.5||['辻堂','川崎','戸塚','横浜','東京'].includes(d.target))continue;
        g.found=[];
        const data=cities.district(d.target);
        setView(data,d);annotations(data,g,d);
      }
      return stations;
    })()""")
def resolve(key,items):
    prior=[]
    allpts=np.unique([p for q in items.values() for p in q['points']],axis=0)
    print(key)
    for name,q in sorted(items.items(),key=lambda r:-r[1]['width']-(500 if r[0].startswith('JR ') else 0)):
        pts=np.array(q['points'])
        station=name.startswith('JR ')
        w=q['width']*.5+15;h=q['size']*.5+13
        choices=[]
        for y in range(322,707,12):
            for x in range(52,1041,20):
                if x-w<29 or x+w>1055:continue
                if any(abs(x-X)<w+W+5 and abs(y-Y)<h+H+4 for X,Y,W,H in prior):continue
                if np.any((abs(x-allpts[:,0])<w+11)&(abs(y-allpts[:,1])<h+17)):continue
                d=np.abs(pts-[x,y])
                dist=np.mean(np.hypot(np.maximum(0,d[:,0]-w*.8),d[:,1]))
                # 距離に加え、他の引き出し線上に置いた候補を下げる。
                score=dist+np.linalg.norm(np.array([x,y])-q['origin'])*.21
                for X,Y,W,H in prior:
                    for t in [.2,.4,.6,.8]:
                        p=[x,y]+(pts[::8]-[x,y])*t
                        score+=90*np.mean((abs(p[:,0]-X)<W)&(abs(p[:,1]-Y)<H))
                choices.append((score,x,y))
        if not choices:
            print(name,'該当なし',pts.min(0),pts.max(0));continue
        _,x,y=min(choices)
        print(name,(x,y),q['width'],pts.min(0),pts.max(0))
        prior.append([x,y,w,h])
if __name__=='__main__':
    if 'saved' not in sys.argv:
        with browser() as c:save('envelopes.json',gather(c))
    for k,q in read('envelopes.json').items():resolve(k,q)
