import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {district,V} from './city-model.js';
import {ground} from './city-ground.js';
import {skyMap,contactShadows,fixedShadows} from './city-light.js';
import {railway} from './city-rail.js';
import {details} from './city-details.js';
import {mix,visits,tour} from './direction.js';
import {pose,views} from './flight.js';
import {planLabels} from './landmarks.js';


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
  const {camera,scene,mainPoint,station}=data;
  const {yaw,pitch,range,cy,fov,progress}=pose(d);
  const [jx,jy]=d.jitter??[0,0];
  const aim=mainPoint.clone();
  aim.y=Math.max(6,aim.y+5);
  
  camera.position.copy(aim).addScaledVector(V(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),
    Math.cos(yaw)*Math.cos(pitch)),range);
  camera.fov=fov;
  camera.setViewOffset(1920,1080,jx,540-cy+jy,1920,1080);
  camera.lookAt(aim);
  camera.updateMatrixWorld();
  scene.fog.near=range+440;
  scene.fog.far=range+7250;
}
function createDistrict(s,meta,glb,surface){
  const station=s.station;
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(37,16/9,14,225000);
  scene.add(camera);
  // 日差しは、カメラが主に見る面に当たる南寄りの向き
  const [bearing,elevation]=[T.MathUtils.clamp(views[station][3]*.7,-55,55),52].map(T.MathUtils.degToRad);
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
  const data={s,station,sun,scene,camera,ground:surface,meta,dispose:[],updates:[]};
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
  const cities=new Map();
  const styles=await local('materials','.json',json);
  const fringe=await local('fringe','.json',json);
  // ?lo=秒&hi=秒：その区間に映る街だけを読み込む（並行して書き出すときのメモリを抑える）
  const q=new URLSearchParams(location.search),lo=+(q.get('lo')??-1e9),hi=+(q.get('hi')??1e9);
  const files=await Promise.all(visits.filter(s=>s.end>lo-1.5&&s.start<hi+3||tour.some(q=>q.station===s.station&&q.end>lo-.5&&q.start<hi+.5)).map(async s=>{
    const slug=window.STATIONS.find(d=>d.name===s.station).slug;
    const [meta,surface]=await Promise.all([local(slug,'.json',json),local(slug,'_ground.json',json)]);
    if(fringe[slug]){
      meta.fringe=await new T.TextureLoader().loadAsync(new URL('../geo/'+fringe[slug],import.meta.url).href);
      meta.fringe.anisotropy=8;
    }
    meta.key=styles[s.station]?.[0]??-1;
    if(meta?.terrain){
      const raw=r=>r.arrayBuffer();
      meta.grid=new Int16Array(await local(slug,'.dem',raw));
      meta.floors=new Float32Array(await local(slug,'.floor',raw));
      meta.baseMap=await new T.ImageLoader().loadAsync(new URL('../geo/'+slug+'_terrain.jpg',import.meta.url).href);
    }
    return {slug,s,meta,surface};
  }));
  // Build the static meshes on the CPU before __ready. Process the input
  // files serially to avoid retaining intermediate GLTF parse trees.
  // No geometry, ground atlas or shadow map is uploaded until it is drawn.
  const prepared=new Map();
  for(const {slug,s,meta,surface} of files){
    const glb=await local(slug,'.glb',model);
    prepared.set(s.station,createDistrict(s,meta,glb,surface));
  }
  for(const data of prepared.values())data.labels=planLabels(data,setView);
  // GPU上に置くのは表示中の駅と次の駅の2地区まで。シーク時も同じ手順。
  function prepare({target}){
    if(!target)return;
    if(!cities.delete(target)&&cities.size===2){
      const oldest=cities.keys().next().value;
      const old=cities.get(oldest);
      cities.delete(oldest);
      release(old,cities.values());
    }
    cities.set(target,prepared.get(target));
  }
  function frame(d){
    const data=cities.get(d.target);
    setView(data,d);
    for(const fn of data.updates)fn(d.opening&&d.stop.station===d.target?d.stop.dt+7:d.t-data.s.start);
    renderer.render(data.scene,data.camera);
  }
  return {
    district:name=>prepared.get(name),
    prepare,frame,
    warm(next){
      if(!next?.target||cities.has(next.target))return;
      prepare(next);
      renderer.shadowMap.needsUpdate=true;
      frame(next);
    }
  };
}
