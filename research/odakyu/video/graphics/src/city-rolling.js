import {at as wordAt} from './cues.js';
import * as T from 'three';
import {Kit,V,smooth,mix,seedFor,mint} from './city-model.js';

// Rounded commuter-car roof, or a tapered nose on the white high-speed sets.
// Coordinates are local to one car and +z faces the direction of travel.
function shell(nose) {
  const outline=[
    [-.425,.152],[-.491,.286],[-.5,.341],[-.5,.8],[-.483,.867],
    [-.41,.91],[-.29,.953],[0,.967],[.29,.953],[.41,.91],
    [.483,.867],[.5,.8],[.5,.341],[.491,.286],[.425,.152]
  ];
  const slices=nose?[
    [-.5,1,1],[.047,1,1],[.118,.985,.975],[.19,.961,.91],
    [.243,.921,.802],[.299,.863,.699],[.401,.71,.51],
    [.462,.46,.45],[.49,.20,.3],[.5,.029,.05]
  ]:[[-.5,.97,.99],[-.489,1,1],[.489,1,1],[.5,.97,.99]];
  const vertices=[],index=[];
  for(let i=0;i<slices.length;i++) {
    const [z,w,h]=slices[i];
    for(let j=0;j<outline.length;j++){
      const [x,y]=outline[j];
      vertices.push(x*w,(y-.31)*h+.31,z);
      if(i===0)continue;
      const a=(i-1)*outline.length+j,b=(i-1)*outline.length+(j+1)%outline.length;
      const c=a+outline.length,d=b+outline.length;
      index.push(a,c,b,b,c,d);
    }
  }
  for(let j=1;j<outline.length-1;j++){
    const base=outline.length*(slices.length-1);
    index.push(0,j,j+1,base,base+j+1,base+j);
  }
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
  geo.setIndex(index);geo.computeVertexNormals();
  return geo;
}

const bodies=[shell(false),shell(true)];
const enamel=new T.MeshPhongMaterial({specular:0xa6d4e9,shininess:22,side:T.DoubleSide});
const stripe={
  sagami:0x38b8ca,gotemba:0x4ba258,tokaido:0xff9224, other:0xff9224, tram:0xffb440, shinkansen:0x499adf, toneri:0x68e7d4,
  keisei:0x78b3ff, 'shonan-shinjuku':0xffa653, saikyo:0x31ccae,
  nambu:0xffc519,keikyu:0xef2433,yurikamome:0x45cce4,odakyu:0x2787e7,enoden:0x29954a,monorail:0xf52326,sotetsu:0x13417c,'keihin-tohoku':0x28b9fe,yokosuka:0x325eac,ito:0x5dafcc,'hakone-tozan':0xdb543c,'ueno-tokyo':0xf9a04f, rinkai:0x66cfff
};

function carriage(kit,color,i,count,len,w,express,tram,rand) {
  const cab=i===0||i===count-1, nose=express&&cab;
  const side=i===0?1:-1;
  const chassis=nose?len*.57:len;
  const z=nose?-side*len*.215:0;
  const alloy=express?0xf8fcff:tram?0xffdea6:0xcbd7de;
  kit.put(0,0,0,w,4.18,len,alloy,i===0?0:Math.PI,enamel,bodies[+nose]);
  kit.put(0,1.02,z,w-.08,.48,chassis,0x2e374d);
  for(const sign of [-1,1]){
    kit.put(0,.58,z+sign*chassis*.31,w-.26,.66,2.76,0x152133);
    kit.put(0,3.84,z+sign*chassis*.205,1.88,.55,chassis*.25,0xaabfce);
    kit.put(0,4.13,z+sign*chassis*.205,1.61,.14,chassis*.19,0x668299);
    for(let j=-1;j<=1;j++)kit.put(0,4.225,z+sign*chassis*.205+j*.51,1.56,.052,.1,0xcad1d3);
  }
  kit.put(0,2.74,z,w+.044,1.28,chassis-.43,0x142c43);
  kit.light(0,1.78,z,w+.071,express?.21:.45,chassis-.22,color,1.08);
  kit.light(0,3.52,z,w-.02,.124,chassis-.1,color,.8);
  const doors=tram?2:express?1:4;
  const pitch=(chassis-.95)/doors;
  for(let j=0;j<doors;j++){
    const b=z-chassis*.5+.47+j*pitch;
    const front=b+.89;
    kit.put(0,2.32,front,w+.056,2.18,1.43,0x8a9fae);
    kit.light(0,1.78,front,w+.082,express?.21:.45,1.41,color,.74);
    for(const dz of [-.32,.32])kit.light(0,2.71,front+dz,w+.073,.79,.46,0x374b55,.52);
    const panes=express?Math.max(4,Math.floor(pitch/1.51)):2;
    const span=(pitch-2.03)/panes;
    for(let k=0;k<panes;k++){
      kit.light(0,2.74,b+1.92+(k+.5)*span,w+.059,express?.72:1.06,
        span*(express?.59:.88),rand()>.45?0x485e6a:0x344957,.55+.15*rand());
    }
  }
  if(!cab && i%3===1){
    for(const sign of [-1,1])kit.put(sign*.43,4.6,0,.19,1.31,.12,0x525d71);
    kit.put(0,5.25,0,2.22,.14,.21,0x697787);
  }
  if(nose){
    kit.put(0,3.49,side*len*.188,w*.67,.31,1.52,0x132d48);
    kit.light(0,3.1,side*len*.255,w*.56,.16,.25,i?0xf63939:0xfffec5,3.9);
  } else if(cab){
    kit.light(0,2.6,side*len*.5,w-.12,2.5,.16,color,.93);
    kit.put(0,2.81,side*(len*.5+.1),w-.39,1.87,.17,0x092335);
    kit.light(0,3.45,side*(len*.5+.19),.83,.19,.089,0xffca85,1.81);
    for(const sign of [-1,1]){
      kit.light(sign*w*.316,2.1,side*(len*.5+.25),.45,.31,.14,i?0xff4330:0xfff0c8,i?2.5:5.9);
    }
  }
}

// Keep all the fittings of a train in four instanced batches. Each car
// rides its own chord of the track instead of pivoting an entire rigid train.
function consist(data,rail,dir,timing) {
  const {route,track,length}=rail;
  const express=route==='shinkansen', tram=route==='tram', compact=['monorail','yurikamome','enoden'].includes(route);
  const count=tram?1:express?10:compact?5:route==='tokaido'?11:8;
  const len=tram?12.9:express?24.6:compact?8.3:19.37;
  const w=tram?2.44:express?3.31:compact?2.56:2.93;
  const kit=new Kit(data.scene),rand=seedFor(route+' train');
  const pieces=[];
  for(let i=0;i<count;i++){
    const sizes=new Map();
    for(const b of kit.batches.values())sizes.set(b,b.items.length);
    carriage(kit,stripe[route]??mint,i,count,len,w,express,tram,rand);
    for(const b of kit.batches.values()){
      if(!b.poses)b.poses=[];
      for(let j=sizes.get(b)??0;j<b.items.length;j++)b.poses.push(i);
    }
  }
  const groups=[...kit.batches.values()];
  const root=kit.finish();
  // Three.js はカリングを切っても描画順に境界球の中心を使う。
  // 初めて見た時刻の車両位置をキャッシュせず、編成全体で線路の範囲を共有する。
  const bounds=new T.Sphere().setFromPoints(track.points);
  bounds.radius+=len;
  root.children.forEach((mesh,i)=>{
    mesh.frustumCulled=false;
    mesh.boundingSphere=bounds;
    mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);
    pieces.push({mesh,poses:groups[i].poses,original:groups[i].items.map(([m])=>m)});
  });
  const matrices=Array.from({length:count},()=>new T.Matrix4());
  const zero=new T.Matrix4().makeTranslation(0,-700,0),matrix=new T.Matrix4();
  const rotation=new T.Quaternion(),scale=V();
  const spacing=len+(tram?0:.53), half=.5*(count-1)*spacing;
  const speed=tram?8.2:express?29:compact?13.46:19.72;
  const point=d=>track.getPointAt(T.MathUtils.clamp(d/length,.00001,.99999));
  const [pass,open]=timing;
  const dwell=tram?.25:compact?.64:express?1.25:2.25;
  const cycle=length/speed+2*dwell+(half*2+90)/speed;
  const lead=((dir===1?rail.u:1-rail.u)*length+half+45)/speed+dwell;
  data.updates.push((t,insert,now,shot)=>{
    // 短い街のカットでも、ホーム進入と発車が画面の近くに来るようにする。
    if(shot&&route===data.mainRail.route)t=data.s.start+(shot.low?17.8:15.6)+(t-(shot.start+shot.end)/2);
    const when=T.MathUtils.euclideanModulo(t-pass+lead,cycle)-lead;
    const displacement=(when-dwell*Math.tanh(when/(dwell+.42)))*speed;
    const visibility=smooth(open,open+.8,t);
    const center=rail.u*length+dir*displacement;
    root.visible=visibility>0 && center+half>0 && center-half<length;
    if(!root.visible)return;
    for(let i=0;i<count;i++){
      const d=center+dir*(half-spacing*i),pose=matrices[i];
      const k=visibility*smooth(0,Math.min(17,speed),Math.min(d,length-d));
      if(k<=0){pose.copy(zero);continue;}
      const front=point(d+dir*len*.34),back=point(d-dir*len*.34);
      const tangent=front.sub(back).normalize();
      // Tangent gives yaw and pitch, never bank the roof on a descending ramp.
      const yaw=Math.atan2(tangent.x,tangent.z),pitch=-Math.asin(tangent.y);
      rotation.setFromEuler(new T.Euler(pitch,yaw,0,'YXZ'));
      const p=point(d);p.y+=route==='monorail'?-5.2:.07;
      pose.compose(p,rotation,scale.setScalar(k));
    }
    for(const {mesh,poses,original} of pieces){
      for(let i=0;i<poses.length;i++)mesh.setMatrixAt(i,matrix.multiplyMatrices(matrices[poses[i]],original[i]));
      mesh.instanceMatrix.needsUpdate=true;
    }
  });
}
export function trains(data,rails) {
  const start=data.s.start;
  const jr=rails.filter(r=>r.route===data.mainRail.route);
  const north=r=>r.track.getTangentAt(r.u).z<0?1:-1;
  const primary=jr[0];
  if(primary){
    consist(data,primary,north(primary),[start+10,0]);
    if(jr[1]){
      const sign=primary.track.getTangentAt(primary.u).dot(jr[1].track.getTangentAt(jr[1].u))>0?1:-1;
      consist(data,jr[1],-sign*north(primary),[start+24.1,0]);
    }
  }
  const timetable={
    ...Object.fromEntries(['monorail','yurikamome','odakyu','keikyu','enoden','ito','nambu','sotetsu','keihin-tohoku','yokosuka','hakone-tozan','sagami','gotemba'].map((k,i)=>[k,[start+3.6+i*1.7,0]])),
    shinkansen:data.station==='品川'?[wordAt('S1-3')+4.3,wordAt('S1-3')]:[start+14,0],
    'ueno-tokyo':data.station==='東京'&&data.mainRail.route!=='ueno-tokyo'&&[wordAt('TO-2',1)+3,wordAt('TO-2',1)]
  };
  for(const [route,timing] of Object.entries(timetable)){
    if(!timing||!timing.every(Number.isFinite))continue;
    const r=rails.find(r=>r.route===route&&r.near<242&&r.length>135&&r.path.some(p=>p.y>=0));
    if(r)consist(data,r,north(r)*(route==='shinkansen'?-1:1),timing);
  }
}
