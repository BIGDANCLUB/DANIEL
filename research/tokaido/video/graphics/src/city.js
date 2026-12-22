import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {district,V} from './city-model.js';
import {ground} from './city-ground.js';
import {skyMap,contactShadows,fixedShadows} from './city-light.js';
import {railway} from './city-rail.js';
import {details} from './city-details.js';
import {annotations,highlight,landmarks} from './landmarks.js';
import {mix,ramp} from './direction.js';

// 距離・俯角・方位角・注視点。東京・品川は前作の屋根の位置に合わせる。
import {shots as edits} from './shots.js';
const shots={
 茅ケ崎:[638,44,1.96,-92,25,-31],大磯:[855,32,2.89,48,8,92],
 二宮:[796,34,2.94,-68,8,42],国府津:[1046,45,2.88,-115,4,69],
 鴨宮:[1155,46,1.39,43,15,-41],早川:[917,43,.51,111,2,26],
 根府川:[870,44,.56,10,2,20],真鶴:[839,34,-1.86,152,1,42],
 湯河原:[1240,47,-1.16,-55,12,87],
 東京:[861,47,-1.79,-35,47,35],品川:[780,43,-1.08,74,74,106],
 新橋:[1080,52,2.36,157,50,49],横浜:[801,48,1.15,3,42,-28],
 辻堂:[665,48,1.28,-50,32,-72],川崎:[752,48,-1.12,-25,40,-82],
 熱海:[627,48,-1.36,30,16,56],小田原:[664,46,-1.24,-22,21,60],
 平塚:[673,49,.28,45,18,-63],大船:[686,48,1.24,23,27,43],
 戸塚:[555,48,-1,-40,24,-9],藤沢:[746,49,-1.17,20,26,84]
};
async function local(slug, suffix, parse) {
  const res=await fetch(new URL('../geo/'+slug+suffix, import.meta.url));
  if(res.status===404) return null;
  if(!res.ok) throw new Error(slug+suffix+' の読込失敗 '+res.status);
  return parse(res);
}

const json=res=>res.json();
const loader=new GLTFLoader(new T.LoadingManager().setURLModifier(url=>{
  if(url.startsWith('blob:')||url.startsWith('data:')) return url;
  throw new Error('埋め込み形式の GLB のみ対応しています');
}));
const model=async res=>loader.parseAsync(await res.arrayBuffer(),'');

export function setView(data,d){
  const {t,shot,approach,jitter=[0,0]}=d;
  const {station,camera,scene,mainRail,mainPoint}=data;
  const second=station===shot.pair;
  const visit=second?shot.other:shot.visit,progress=(t-shot.start)/(shot.end-shot.start)-.5;
  const {low}=shot;
  let distance,aim;
  if(low){
    const {dir,height,lead,side}=low;
    const along=mainRail.track.getTangentAt(mainRail.u).setY(0).normalize().multiplyScalar(dir);
    const right=V(-along.z,0,along.x);
    const travel=progress*Math.min(66,6*(shot.end-shot.start));
    aim=mainPoint.clone().addScaledVector(along,lead+travel).addScaledVector(right,side*.51).setY(10);
    camera.position.copy(aim).addScaledVector(along,-height*1.61)
          .addScaledVector(right,side).setY(height);
    distance=camera.position.distanceTo(aim);
  }else{
    let [range,tilt,yaw,x,y,z]=shot.pose??shots[station];
    if(!shot.pose){
      const offset=[0,-1,1,-1.45,1.51,.61,-.65][visit%7];
      yaw+=offset*(['東京','品川','新橋'].includes(station)?.134:.345);
      range*=1+offset*.068;tilt-=offset*3.45;
    }
    if(d.pair){
      range*=1.13;x*=.38;z*=.32;
      if(station==='湯河原'){
        range=shot.id==='W2-5'?1870:1650;tilt=39;
        yaw=shot.id==='W2-5'?-2.55:.69;x=12;z=24;
      }
      if(station==='熱海'&&d.s.id==='p2_yugawara'){
        range=shot.id==='W2-5'?1280:946;yaw=shot.id==='W2-5'?-1.13:1.47;
      }
    }
    const arc=['M2-2','OD-2'].includes(shot.id)?.08:station==='東京'?.078:station==='品川'?.129:.22;
    const angle=yaw+(visit%2?-1:1)*arc*progress;
    const pitch=mix(1.03,(tilt-2.3*progress)*Math.PI/180,approach);
    distance=range*Math.exp((1-approach)*1.12)*(1-.066*progress);
    aim=V(x,y,z);
    camera.position.copy(aim).addScaledVector(V(Math.sin(angle)*Math.cos(pitch),Math.sin(pitch),Math.cos(angle)*Math.cos(pitch)),distance);
  }
  // 低空の一部では、遠い窓の密集を上端から外し、手前の道路と車まで入れる。
  camera.fov=shot.fov??37;
  const cy=shot.cy??(d.pair?(second?683:339):d.s.id==='opening'?565:514);
  camera.setViewOffset(1920,1080,407+jitter[0],540-cy+jitter[1],1920,1080);
  camera.lookAt(aim);camera.updateMatrixWorld();
  scene.fog.near=distance+440;scene.fog.far=distance+7250;
}
function createDistrict(s,meta,glb,surface){
  const station=s.stations[0],azimuth=shots[station][2];
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(37,16/9,14,225000);
  scene.add(camera);
  const [bearing,elevation]=({品川:[-14,53],東京:[-61,51],新橋:[112,58]}[station]??[azimuth>0?12:-27,52]).map(T.MathUtils.degToRad);
  const sun=V(Math.sin(bearing),Math.tan(elevation),Math.cos(bearing)).normalize();
  scene.environment=scene.background=skyMap(sun);
  scene.environmentIntensity=.0625;
  scene.fog=new T.Fog(0xbedcf6,1200,4600);
  const key=new T.DirectionalLight(0xfff8ef,5.85);
  key.position.copy(sun).multiplyScalar(1100);
  key.castShadow=true;
  const span=glb?805:545;
  Object.assign(key.shadow.camera,{left:-span,right:span,bottom:-span,top:span,near:70,far:2120});
  key.shadow.mapSize.set(4096,4096);
  key.shadow.normalBias=.19;
  key.shadow.bias=-.000055;
  key.shadow.radius=1;
  scene.add(new T.HemisphereLight(0xb6d2ff,0xa09788,.625),key);
  const data={s,station,sun,scene,camera,azimuth,real:!!glb,ground:surface,meta,dispose:[],updates:[],rises:[]};
  if(meta.terrain)data.alt=(x,z)=>{
    const a=T.MathUtils.clamp(x/8+256,0,511.99),b=T.MathUtils.clamp(z/8+256,0,511.99);
    const i=Math.floor(a)+513*Math.floor(b),v=meta.grid;
    return mix(mix(v[i],v[i+1],a%1),mix(v[i+513],v[i+514],a%1),b%1)/50;
  };
  data.glow={value:0};
  district(data,glb,meta);
  details(data);

  ground(data);
  contactShadows(data);
  railway(data,meta);
  fixedShadows(scene);

  return data;
}
// Free a district as a unit. Shared train primitives held by another district
// are re-used. A removed district has no live geometry or render targets.
function release(data, keep) {
  const collect=({scene})=>{
    const resources=new Set();
    scene.traverse(o=>{
      if(o.geometry) resources.add(o.geometry);
      if(o.isInstancedMesh || o.isLight) resources.add(o);
      if(o.material) for(const m of [o.material].flat()){
        resources.add(m);
        for(const v of Object.values(m)) if(v?.isTexture) resources.add(v);
      }
    });
    return resources;
  };
  const resources=collect(data);
  for(const other of keep) for(const r of collect(other)) resources.delete(r);
  for(const r of resources) r.dispose?.();
  for(const cleanup of data.dispose) cleanup();
  // dispose() frees WebGL resources. The original CPU buffers are kept,
  // and will be uploaded again on a subsequent seek to this station.
  data.scene.traverse(o=>{
    if(o.isLight && o.shadow) o.shadow.map=null;
  });
}

export async function createCities(renderer) {
  const sources=new Set(), cities=new Map();
  const list=STATIONS.map(({name})=>{
    const found=TIMELINE.scenes.find(s=>s.kind==='station'&&s.stations[0]===name);
    if(found)return found;
    const entry=[...edits.values()].flat().find(q=>q.station===name);
    return {stations:[name],start:entry.start,end:entry.end};
  });
  // Collect credits in timeline order, independent of which stations are drawn.
  const styles=await local('materials','.json',json);
  const fringe=await local('fringe','.json',json);
  const files=await Promise.all(list.map(async s=>{
    const slug=window.STATIONS.find(d=>d.name===s.stations[0]).slug;
    const [meta,surface]=await Promise.all([local(slug,'.json',json),local(slug,'_ground.json',json)]);
    if(fringe[slug]){
      meta.fringe=await new T.TextureLoader().loadAsync(new URL('../geo/'+fringe[slug],import.meta.url).href);
      meta.fringe.anisotropy=8;
    }
    meta.key=styles[s.stations[0]]?.[0]??-1;
    if(slug==='shinagawa')meta.extra=await local('keikyu','.json',json);
    if(meta?.terrain){
      const raw=r=>r.arrayBuffer();
      meta.grid=new Int16Array(await local(slug,'.dem',raw));
      meta.floors=new Float32Array(await local(slug,'.floor',raw));
      meta.baseMap=await new T.ImageLoader().loadAsync(new URL('../geo/'+slug+'_terrain.jpg',import.meta.url).href);
    }
    return {slug,s,meta,surface};
  }));
  for(const {meta,surface} of files){
    for(const source of [...meta?.sources??[],...surface?.sources??[]]) sources.add(source);
  }
  // Build the static meshes on the CPU before __ready. Process the input
  // files serially to avoid retaining intermediate GLTF parse trees.
  // No geometry, ground atlas or shadow map is uploaded until it is drawn.
  const prepared=new Map();
  for(const {slug,s,meta,surface} of files){
    const glb=await local(slug,'.glb',model);
    prepared.set(s.stations[0],createDistrict(s,meta,glb,surface));
  }
  for(const [s,rows] of edits)for(const q of rows){
    for(const n of [q.station,q.pair].filter(Boolean))landmarks(prepared.get(n),s,q);
  }
  window.vectorBuildings=files.some(q=>q.meta.stats?.gsi>0);
  return {
    sources:[...sources],
    district:name=>prepared.get(name),
    real:name=>prepared.get(name)?.real,
    prepare({target,city,pair}) {
      if(city<=0) return;
      // At most two districts have WebGL allocations, including during
      // a seek. Evict before even the first subsample of the new district.
      for(const name of [target,pair].filter(Boolean)){
        if(cities.has(name)) cities.delete(name);
        else if(cities.size===2){
          const oldest=cities.keys().next().value;
          const old=cities.get(oldest);
          cities.delete(oldest);
          release(old,cities.values());
        }
        cities.set(name,prepared.get(name));
      }
    },

    warm(d,next){
      // 1秒以上前に空き枠へ転送。分割中は2地区を維持して入れ替えない。
      if(d.pair||next.shot===d.shot||!next.target||d.shot.end-d.t<1)return;
      // 単独の街から別の2駅へ移る間は、空き枠に載せられるのは1地区だけ。
      // 次の2地区を毎コマ交互に追い出すのを防ぐ。地図上では2枠とも使う。
      const waiting=[next.target,next.pair].filter(n=>n&&n!==d.target);
      const candidate=d.target?waiting[0]:waiting.find(n=>!cities.has(n));
      if(!candidate||cities.has(candidate))return;
      const warm={...next,target:candidate,pair:undefined,city:1};
      this.prepare(warm);
      renderer.shadowMap.needsUpdate=true;
      this.frame(warm,null);
    },
    frame(d,ctx){
      const target=renderer.getRenderTarget();
      for(const name of [d.target,d.pair].filter(Boolean)){
        const data=cities.get(name);
        if(d.pair){
          // 同じカラー面の上下を独立にクリア。深度と影は各地区のカメラ単位。
          target.scissorTest=true;
          if(name===d.target)target.scissor.set(0,570,1920,510);
          else target.scissor.set(0,0,1920,570);
          renderer.setRenderTarget(target);
          renderer.shadowMap.needsUpdate=d.firstSample;
        }
        setView(data,d);
        data.glow.value=highlight(data.meta.landmarks[0]?.name,d)?.56+.1*Math.cos(d.t*4.6):0;
        for(const fn of data.updates)fn(d.t,d.insert,d.t,d.shot);
        renderer.render(data.scene,data.camera);
        if(ctx)annotations(data,ctx,d);
      }
      if(d.pair){
        target.scissorTest=false;renderer.setRenderTarget(target);
        if(ctx){ctx.fillStyle='#061527';ctx.fillRect(0,506,1920,8);}
      }
    }
  };
}
