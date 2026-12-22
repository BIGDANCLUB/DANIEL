"""本編の地表メッシュ・シェーダーで内図四辺のつなぎ目を近くと遠くから見る。"""
from review_tokaido import *
import base64
# 表示単位は km。切り替え帯の中心に注視点を置く。
spots=[('north',23,-35.5),('east',40.5,-28),('south',-34,35.5),('west',-42.5,8)]
def run():
    folder=DEST/'seams';folder.mkdir(exist_ok=True)
    with browser() as c:
        c.eval("""(async()=>{
          const {renderer,optics,direct,map,ctx}=reviewFrame;
          const {elevation}=await import('./src/map-data.js');
          const T=await import('three'),d=direct(20.98);
          let scene;
          const real=renderer.render;
          renderer.render=s=>{scene=s;};map.frame(d,null);renderer.render=real;
          for(const o of scene.children)o.visible=o.renderOrder===-10;
          window.surface=(x,z,w,tilt,yaw,dx=0,dy=0)=>{
            const camera=new T.OrthographicCamera(-w/2,w/2,w*9/32,-w*9/32,.1,440);
            const span=new T.Vector3(x,elevation(x,z),z);
            camera.position.copy(span).addScaledVector(new T.Vector3(Math.sin(yaw)*Math.cos(tilt),Math.sin(tilt),Math.cos(yaw)*Math.cos(tilt)),180);
            camera.lookAt(span);
            ctx.reset();
            for(let i=0;i<4;i++){
              camera.setViewOffset(1920,1080,dx+(i%2)*.5-.25,dy+(i>>1)*.5-.25,1920,1080);
              optics.view('map');renderer.render(scene,camera);optics.accumulate(d,i,4);
            }
            optics.combine(d);renderer.getContext().finish();
          };
          // 同じ場所が画面を毎コマ 1 px 横切るように視錐台をずらす。
          // 同量ずらした窓を読み出せば稜線・斜面でも同じ地物の色を直接比較できる。
          window.panSeam=(side,x,z,w,offset)=>{
            const h=side==='north'||side==='south';
            const gl=renderer.getContext(),n=512*256,hist=new Float64Array(256);
            let a=new Uint8Array(n*4),b=new Uint8Array(n*4),sum=0,peak=0,over=0;
            for(let i=-12;i<=12;i++){
              const dx=h?0:i,dy=h?i:0;
              surface(x+(h?0:offset),z+(h?offset:0),w,1.17,.32,dx,dy);
              gl.readPixels(704-dx,412+dy,512,256,gl.RGBA,gl.UNSIGNED_BYTE,b);
              if(gl.getError()||gl.isContextLost())throw Error('地形差分の読出し失敗');
              let frame=0;
              if(i>-12)for(let j=0;j<b.length;j+=4){
                const d=Math.round(Math.abs(.2126*(b[j]-a[j])+.7152*(b[j+1]-a[j+1])+.0722*(b[j+2]-a[j+2])));
                hist[d]++;frame+=d;if(d>32)over++;
              }
              peak=Math.max(peak,frame/n);sum+=frame;
              [a,b]=[b,a];
            }
            const count=24*n;
            let p99=0,k=hist[0];while(k<count*.99)k+=hist[++p99];
            return {side,w,offset,count,p99,peak,mean:sum/count,over32:over,percent:100*over/count};
          };
          window.seamProbe=()=>{
            const tests=[];
            for(const [side,x,z] of SPOTS){
              const horizontal=side==='north'||side==='south';
              for(const offset of [-2.5,2.5]){
                let max=0;
                for(let i=-35;i<=35;i+=.05){
                  const h=dx=>horizontal?elevation(i,z+offset+dx):elevation(x+offset+dx,i);
                  max=Math.max(max,Math.abs(h(.00001)-h(-.00001))*1000);
                }
                tests.push({side,offset,gapMetres:max});
              }
            }
            return tests;
          };
        })()""".replace('SPOTS',json.dumps(spots)))
        stats=c.eval('seamProbe()')
        save('seams.json',stats)
        print(stats)
        if 'pan' in sys.argv:
            result=[c.eval('panSeam(...'+json.dumps([side,x,z,w,offset])+')')
                    for side,x,z in spots for w in (13,46) for offset in (-2.5,0,2.5)]
            save('pan.json',result)
            print('接続部の移動差分',len(result),'最大',max(q['peak'] for q in result),'平均',np.mean([q['mean'] for q in result]))
        gallery=[]
        def capture(name,*args):
            c.eval('surface('+','.join(map(str,args))+')')
            b=base64.b64decode(c.call('Page.captureScreenshot',format='png')['data'])
            (folder/(name+'.png')).write_bytes(b)
            return cv2.imdecode(np.frombuffer(b,'B'),1)
        for key,x,z in spots:
            row=[]
            for w in [46,13]:
                a=capture(key+str(w),x,z,w,1.17,.32)
                row.append(cv2.resize(a,(768,432),interpolation=cv2.INTER_AREA))
            gallery.append(np.hstack(row))
        cv2.imwrite(str(DEST/'seams.jpg'),np.vstack(gallery),[cv2.IMWRITE_JPEG_QUALITY,95])
        capture('whole',18,8,272,1.49,.06)
        capture('fuji',-53,4,51,.42,1.16)
if __name__=='__main__':run()
