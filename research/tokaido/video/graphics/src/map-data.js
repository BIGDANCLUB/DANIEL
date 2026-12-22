import * as T from 'three';

// 東・南 km。DEM と経緯度は tools/tokaido_atlas.py と同じ原点。
export const origin=[139.42,35.39];
export function project({lat,lon},o=origin){
  return new T.Vector3((lon-o[0])*111.32*Math.cos(o[1]*Math.PI/180),0,(o[1]-lat)*110.946);
}
export const stops=STATIONS.map((s,i)=>({...s,i,point:project(s)}));
export const points=stops.map(q=>q.point);
export const pos=n=>stops.find(q=>q.name===n).point;
export const track=new T.CatmullRomCurve3(points.slice(),false,'centripetal');
track.arcLengthDivisions=4096;
export const center=(a,b)=>points[a].clone().lerp(points[b],.5);
export const borders=stops.slice(1).filter((s,i)=>s.pref!==stops[i].pref);
export const heights={};
// 旧 DEM の北・南・東端は画像よりも内側に欠測の帯がある。
// 色と同じ幅で連続的に広域へ移る。両格子の単位は 0.1 m、鉛直倍率は共通。
function sample(a,w,h,x,z){
  const u=T.MathUtils.clamp(x,0,w-1.000001),v=T.MathUtils.clamp(z,0,h-1.000001);
  const i=Math.floor(u)+w*Math.floor(v),m=T.MathUtils.lerp;
  return m(m(a[i],a[i+1],u%1),m(a[i+w],a[i+w+1],u%1),v%1);
}
export function elevation(x,z){
  const weight=T.MathUtils.smoothstep(Math.min(45+x,43-x,38+z,38-z),0,5);
  let a=0,b=0;
  if(weight>0)a=sample(heights.dem,4097,4097,2048+x*4096/96,2048+z*4096/96);
  if(weight<1)b=sample(heights.wide,4865,3649,(x+93)*64/3,(z+78)*64/3);
  return T.MathUtils.lerp(b,a,weight)*.000218;
}
export async function geography(){
  const file=name=>fetch(new URL('../geo/'+name,import.meta.url)).then(r=>{
    if(!r.ok)throw Error(name+' 読込エラー');
    return name.endsWith('.dem')?r.arrayBuffer():r.json();
  });
  const [path,dem,lines,wide]=await Promise.all([file('tokaido-route.json'),file('coast.dem'),file('boundaries.json'),file('wide.dem')]);
  heights.dem=new Uint16Array(dem);
  heights.wide=new Uint16Array(wide);
  heights.lines=lines;
  const shape=new T.CatmullRomCurve3(path.map(([x,z])=>new T.Vector3(x,0,z)));
  shape.arcLengthDivisions=4096;
  track.points=shape.getSpacedPoints(1260);
  for(const p of [...points,...track.points])p.y=elevation(p.x,p.z);
  track.updateArcLengths();
}
