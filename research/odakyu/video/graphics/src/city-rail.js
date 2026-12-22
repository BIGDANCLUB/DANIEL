import {C} from './type.js';
import {routes} from './titles.js';
import {at} from './cues.js';
import {trains} from './city-rolling.js';
import {V,smooth,mix} from './city-model.js';
import {alignment,buildPlatforms,trackwork} from './city-tracks.js';

// 路線は実線形をカメラで投影してから描く。ズームや遠近にかかわらず白縁の幅を保つ。
function trace(ctx,camera,points,progress,color,dashed,width){
  if(progress<=0)return;
  const path=new Path2D();
  const end=(points.length-1)*progress;
  let start=true;
  for(let i=0;i<=Math.ceil(end);i++){
    const p=points[i].clone();
    if(i>end)p.lerp(points[i-1],i-end);
    p.project(camera);
    if(p.z<-1||p.z>1){start=true;continue;}
    const x=960*(1+p.x),y=540*(1-p.y);
    if(start)path.moveTo(x,y);
    else path.lineTo(x,y);
    start=false;
  }
  ctx.lineJoin=ctx.lineCap='round';
  if(dashed)ctx.setLineDash([24,31]);
  for(const [w,c] of [[width+11,'#20201eab'],[width+7,'#f4f4f4'],[width,color]]){
    ctx.strokeStyle=c;ctx.lineWidth=w;ctx.stroke(path);
  }
  ctx.setLineDash([]);
}


export function railway(data){
  const rails=data.rails=alignment(data);
  const main=data.mainRail=rails.find(r=>r.route==='tokaido')??rails.find(r=>r.route==='ueno-tokyo')??
    rails.find(r=>r.route==='other'&&r.length>480&&r.path.every(p=>p.y>=0))??rails[0];
  if(data.meta.extra)data.keikyu=alignment({station:data.station,meta:{rails:data.meta.extra}});
  data.mainPoint=main.track.getPointAt(main.u);
  data.mainPath=main.path.map(p=>p.clone().add(V(0,4.5,0)));
  trackwork(data,rails);trains(data,rails);buildPlatforms(data,rails);
  const r=rails.find(r=>r.route===(data.station==='品川'?'shinkansen':'ueno-tokyo'));
  if(!r)return;
  const end=r.track.getPointAt(0).z>r.track.getPointAt(1).z?1:0;
  const start=data.station==='品川'?1-end:r.u;
  data.extension=Array.from({length:140},(_,i)=>r.track.getPointAt(mix(start,end,i/139)).setY(21));
}
export function drawRoutes(data,g,d){
  const {camera,mainPath,extension,station}=data;
  if(!d.shot?.low){
    trace(g,camera,mainPath,1,'#168c49',false,d.pair?7:10);
    trace(g,camera,mainPath,1,'#ff981b',false,d.pair?3:4);
  }
  const keys={相模線:'sagami',御殿場線:'gotemba',東海道新幹線:'shinkansen',京急線:'keikyu',京急:'keikyu',南武線:'nambu',地下鉄:station==='新橋'?'ginza asakusa':'blue',
    ゆりかもめ:'yurikamome',東急:'tokyu',相鉄:'sotetsu',横須賀線:'yokosuka',根岸線:'keihin-tohoku',
    湘南モノレール:'monorail',小田急線:'odakyu',江ノ電:'enoden',横浜市営地下鉄:'blue',箱根登山電車:'hakone-tozan',伊東線:'ito'};
  (routes[d.line]??[]).forEach(([when,name],i)=>{
    const start=at(d.line,when);
    if(d.t<start||!keys[name])return;
    for(const key of keys[name].split(' ')){
      const r=(key==='keikyu'&&data.keikyu||data.rails).find(q=>q.route===key);
      if(!r)throw Error('線形がありません '+station+' '+key);
      g.inspectTrack?.({key,name,route:r});
      const underground=['blue','ginza','asakusa','tokyu'].includes(key);
      const color=[C.up,C.other,C.pass,C.down][i];
      const k=smooth(start,start+.86,d.t);
      const u=Math.round(r.u*(r.path.length-1));
      const pts=r.path.map(p=>p.clone().setY(underground?2:Math.max(1,p.y)+6));
      for(const half of [pts.slice(0,u+1).reverse(),pts.slice(u)])if(half.length>=2)trace(g,camera,half,k,color,underground,12);
    }
  });
  if(!extension)return;
  const begin=d.insert?.place===3?d.insert.reason:station==='東京'?at('TO-2',1):at('S1-3',1);
  const k=smooth(begin,begin+2.1,d.t);
  if(k&&d.t<begin+11)trace(g,camera,extension,k,station==='東京'?'#d82952':'#127ef5',false,14);
}
