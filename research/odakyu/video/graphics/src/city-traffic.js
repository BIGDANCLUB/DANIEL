import * as T from 'three';
import {seedFor,smooth} from './city-model.js';

// 車体と灯具を別々にまとめ、過去のコマに依存せず配置。
function vehicle(parts,lit) {
  const vertices=[],colors=[],indices=[];
  for(const [x,y,z,w,h,d,hex,power=1] of parts){
    const box=new T.BoxGeometry(w,h,d);
    box.translate(x,y,z);
    const base=vertices.length/3;
    vertices.push(...box.attributes.position.array);
    for(const i of box.index.array)indices.push(base+i);
    const color=new T.Color(hex).multiplyScalar(power);
    for(let i=0;i<box.attributes.position.count;i++)colors.push(...color.toArray());
  }
  const mesh=new T.BufferGeometry();
  mesh.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
  mesh.setAttribute('color',new T.Float32BufferAttribute(colors,3));
  mesh.setIndex(indices);
  mesh.computeVertexNormals();
  return [mesh,lit?new T.MeshBasicMaterial({vertexColors:true}):new T.MeshLambertMaterial({vertexColors:true})];
}
export function deckHeight(road){
  return road.level>0?(road.cls==='motorway'?11.5:2.7):0;
}
export function traffic(data,roads){
  const random=seedFor('車両'+data.station);
  const fleet=[];
  const palette=[0xeaf1f2,0x5a7489,0x365063,0xe7e2d6,0x314256,0xe1b747,0xba3934,0x3065ad,0xc6c7c8];
  for(const road of roads){
    const {pts,width,oneway,cls}=road;
    const height=deckHeight(road);
    let len=0;
    const spans=[];
    for(let i=1;i<pts.length;i++){
      const [x,y]=pts[i-1],dx=pts[i][0]-x,dy=pts[i][1]-y;
      const l=Math.hypot(dx,dy);
      if(l<.1)continue;
      spans.push({x,y,dx:dx/l,dy:dy/l,start:len,end:len+l});
      len+=l;
    }
    if(len<42||len>2200)continue;
    const speed=cls==='motorway'?18:width>=8?7.7:5.4;
    const count=Math.floor(len/(width>=9?32:width>=7?48:98)+random());
    if(!count)continue;
    const dir=random()>.5?1:-1;
    const phase=random();
    for(let i=0;i<count;i++){
      const offset=len*(phase+(i+random()*.37)/count);
      const sign=oneway?1:(i%2===0?dir:-dir);
      fleet.push({offset,sign,speed,height,len,spans,
        lane:width*(oneway?(width>=6?(random()<.55?.22:-.22):0):.237),
        size:.91+random()*.17,paint:palette[Math.floor(random()*palette.length)]});
    }
  }
  if(!fleet.length)return;
  const body=vehicle([
    [0,.67,0,1.8,.81,4.33,0xf0f2ff],
    [0,1.14,-.34,1.61,.55,2.76,0x25374b],
    [0,1.46,-.45,1.54,.19,1.96,0xe6edf1],
    [0,.26,1.38,1.86,.49,.52,0x172130],
    [0,.26,-1.38,1.86,.49,.52,0x172130]
  ]);
  const lights=vehicle([-1,1].flatMap(sign=>[
    [.62*sign,.74,2.13,.47,.37,.29,0xf5f5ed,.65],
    [.59*sign,.8,-2.12,.54,.38,.31,0xff4324,.58]
  ]),true);
  // 走行範囲とライトの長さを含め、初回の車の配置に依存しない境界球を使う。
  const range=730,bounds=new T.Sphere(new T.Vector3(),range+14);
  const meshes=[body,lights].map(([geo,material])=>{
    const mesh=new T.InstancedMesh(geo,material,fleet.length);
    mesh.castShadow=mesh.receiveShadow=!material.isMeshBasicMaterial;
    mesh.frustumCulled=false;
    mesh.boundingSphere=bounds;
    mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);
    data.scene.add(mesh);
    return mesh;
  });
  const matrix=new T.Matrix4(),color=new T.Color();
  const point=(spans,d,p)=>{
    let a=0,b=spans.length-1;
    while(a<b){
      const k=(a+b)>>1;
      if(spans[k].end<d)a=k+1;
      else b=k;
    }
    const s=spans[a],u=d-s.start;
    p.set(s.x+s.dx*u,s.y+s.dy*u);
  };
  const p=new T.Vector2(),q=new T.Vector2();
  data.updates.push(t=>{
    let count=0;
    for(const {spans,len,offset,sign,speed,lane,size,height,paint} of fleet){
      const d=T.MathUtils.euclideanModulo(offset+sign*speed*(t-data.s.start),len);
      const scale=size*smooth(0,speed*.74,Math.min(d,len-d));
      if(scale<.0001)continue;
      point(spans,d-sign*2.3,p); point(spans,d+sign*2.3,q);
      const angle=Math.atan2(q.x-p.x,p.y-q.y);
      const x=(p.x+q.x)*.5+Math.cos(angle)*lane;
      const z=-(p.y+q.y)*.5-Math.sin(angle)*lane;
      if(x*x+z*z>range**2)continue;
      matrix.makeRotationY(angle);
      matrix.multiplyScalar(scale);matrix.elements[15]=1;
      matrix.setPosition(x,height+(data.alt?.(x,z)??0),z);
      meshes[0].setColorAt(count,color.setHex(paint));
      for(const mesh of meshes)mesh.setMatrixAt(count,matrix);
      count++;
    }
    for(const mesh of meshes){
      mesh.count=count;
      mesh.instanceMatrix.needsUpdate=true;
    }
    if(meshes[0].instanceColor)meshes[0].instanceColor.needsUpdate=true;
  });
}
