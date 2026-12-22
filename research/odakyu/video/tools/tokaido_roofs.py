"""第3版の撮影カメラと GLB の三角形を使った屋根・遮蔽検査。"""
from review_tokaido import *
from geo_build import split_glb
from review_roofs import inspect
import base64,csv
def scan(c):
    return c.eval("""(async()=>{
      const {cities,direct,renderer,optics,ctx}=reviewFrame;
      const {setView}=await import('./src/city.js'),{landmarks}=await import('./src/landmarks.js');
      const T=await import('three');
      const result={};
      for(let i=0;i<TIMELINE.duration*60;i++){
        const d=direct(i/60);
        if(d.city<1)continue;
        if(d.line==='1-2')continue;
        for(const target of [d.target,d.pair].filter(Boolean)){
        const data=cities.district(target);
        if(!data)throw Error(d.line);
        const {slug}=STATIONS.find(p=>p.name===target);
        const r=result[slug]??={name:target,marks:{},time:d.t};
        setView(data,d);
        for(const q of landmarks(data,d.s,d.shot)){
          if(q.station||q.start>d.t||q.end<=d.t)continue;
          const a=r.marks[q.text]??={point:q.point.toArray(),shots:{}};
          const k=d.s.id+'-'+d.shot.index;
          (a.shots[k]??=[]).push([i,...data.camera.position.toArray()]);
        }
        }
      }
      window.overhead=async key=>{
        const r=result[key],data=cities.district(r.name),d=direct(r.time);
        cities.prepare(d);
        const h=key==='hiratsuka'?1610:key==='odawara'?1040:key==='shimbashi'?750:658;
        const x=key==='hiratsuka'?238:key==='shimbashi'?140:0;
        const z=key==='hiratsuka'?-439:key==='odawara'?215:0;
        const cam=new T.OrthographicCamera(-h*8/9,h*8/9,h*.5,-h*.5,2,5000);
        cam.position.set(x,2100,z);cam.up.set(0,0,-1);cam.lookAt(x,0,z);cam.updateMatrixWorld();
        for(const fn of data.updates)fn(d.t+10,d.insert,d.t+10);
        data.scene.fog.near=3100;data.scene.fog.far=4200;
        renderer.shadowMap.needsUpdate=true;
        ctx.reset();optics.view('city');renderer.render(data.scene,cam);
        optics.accumulate(d,0,1);optics.combine(d);
        for(const [label,m] of Object.entries(r.marks)){
          const q=new T.Vector3(...m.point).project(cam),a=(1+q.x)*960,b=(1-q.y)*540;
          ctx.beginPath();ctx.arc(a,b,14,0,Math.PI*2);
          ctx.lineWidth=10;ctx.strokeStyle='#061632';ctx.stroke();
          ctx.lineWidth=5;ctx.strokeStyle='#ffbb23';ctx.stroke();
          ctx.fillStyle='#e42831';ctx.fillRect(a-4,b-4,8,8);
          ctx.font='900 30px "Noto Sans JP"';ctx.textAlign='center';
          ctx.strokeStyle='#061632';ctx.lineWidth=8;ctx.strokeText(label,a,b-26);
          ctx.fillStyle='#fff';ctx.fillText(label,a,b-26);
        }
        optics.finish();renderer.getContext().finish();
      };
      return result;
    })()""")
def triangles(slug):
    g,b=split_glb((ROOT/'graphics/geo'/(slug+'.glb')).read_bytes())
    def buf(k):
        a=g['accessors'][k];view=g['bufferViews'][a['bufferView']]
        return np.frombuffer(b,'f' if a['componentType']==5126 else 'I',count=view['byteLength']//4,offset=view['byteOffset']).reshape(-1,3)
    return np.vstack([buf(q['attributes']['POSITION'])[buf(q['indices'])] for m in g['meshes'] for q in m['primitives']])
def run():
    path=DEST/'roofs';path.mkdir(exist_ok=True)
    with browser() as c:
        shots=scan(c)
        for key in shots:
            c.eval('overhead('+json.dumps(key)+')')
            (path/(key+'.png')).write_bytes(base64.b64decode(c.call('Page.captureScreenshot',format='png')['data']))
    out=[];thumb=[]
    for key,data in shots.items():
        t=triangles(key);lo=t.min(1);hi=t.max(1)
        thumb.append(cv2.resize(cv2.imread(str(path/(key+'.png'))),(640,360),interpolation=cv2.INTER_AREA))
        for name,m in data['marks'].items():
            for scene,a in m['shots'].items():
                times=np.array(a)
                err,hidden=inspect(t,lo,hi,np.array(m['point']),times[:,1:])
                out.append([scene,key,name,*m['point'],err,len(times),hidden])
                if err>.02 or hidden:print('確認',out[-1],flush=True)
    with (DEST/'roofs.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['ショット','駅','画面名','東','高さ','南','鉛直誤差m','視線数','遮蔽数']);w.writerows(out)
    cv2.imwrite(str(DEST/'roofs.jpg'),np.vstack([np.hstack(thumb[i:i+3]) for i in range(0,len(thumb),3)]))
    print('札',len(out),'視線',sum(r[-2] for r in out),'遮蔽',sum(r[-1] for r in out))
if __name__=='__main__':run()
