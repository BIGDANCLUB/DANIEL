"""差分が出た画素の視線と HDR の値を経路別に確認。"""
from review_tokaido import *
with browser() as c:
    c.eval("""(async()=>{
      const {cities,direct,renderer,optics}=reviewFrame,T=await import('three');
      const {setView}=await import('./src/city.js');
      window.inspectSite=(t,x,y)=>{
        const d=direct(t),a=cities.district(d.pair&&y>=510?d.pair:d.target),camera=a.camera;
        setView(a,d);
        const ray=new T.Raycaster();ray.setFromCamera({x:(x+.5)/960-1,y:1-(y+.5)/540},camera);
        const hits=ray.intersectObjects(a.scene.children,true);
        return hits.slice(0,3).map(h=>[h.point.toArray(),h.object.type,h.object.name,h.object.material.type,!!h.object.material.map,h.object.material.fog,-h.point.clone().applyMatrix4(camera.matrixWorldInverse).z,a.scene.fog.near]);
      };
      window.probePath=async (t,x,y)=>{
        const real=optics.accumulate,values=[];
        optics.accumulate=(d,i,count)=>{
          const p=new Float32Array(4);
          renderer.readRenderTargetPixels(renderer.getRenderTarget(),x,1079-y,1,1,p);
          values.push(Array.from(p));
          real(d,i,count);
        };
        await renderAt(t);optics.accumulate=real;
        return values;
      };
    })()""")
    result={}
    for t,x,y in [(1112.9275,1875,21),(623.75,456,409),(623.75,1018,460),
                  (1091.7765,1186,0),(1097.181,1901,369),(1107.6395,1886,34),(1119,1896,755)]:
        pair=[]
        for seq in [[139,271,18],[505,1100,335]]:
            for s in seq:c.eval(f'renderAt({s})')
            pair.append(c.eval(f'probePath({t},{x},{y})'))
        a=c.eval(f'inspectSite({t},{x},{y})')
        diff=np.abs(np.array(pair[0])-pair[1])
        result[str((t,x,y))]=dict(pair=pair,site=a)
        print(t,x,a,'max',diff.max(),'count',np.sum(diff>0),flush=True)
    save('pixel_probe.json',result)
