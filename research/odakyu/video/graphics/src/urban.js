import * as T from 'three';
import {seedFor} from './city-model.js';
import {track} from './map-data.js';

// 仮の広域図用。線路沿いの市街地を一括で描き、海上や軌道上には置かない。
export function districts(world,land,relief){
  const rand=seedFor('東海道線'),blocks=[],m=new T.Matrix4();
  for(let j=0;j<14800;j++){
    const u=rand(),p=track.getPointAt(u),r=.39+rand()**1.7*(u<.27?9:u>.8?1:3.9),v=rand()*6.28;
    const x=p.x+r*Math.cos(v),z=p.z+r*Math.sin(v);
    if(!land(x,z)||Math.abs(track.getTangentAt(u).dot(new T.Vector3(x-p.x,0,z-p.z)))>Math.sqrt(r*r-.12))continue;
    const w=.045+rand()*.13,h=.04+rand()**3*(u<.27?.29:.12),y=relief(x,z);
    blocks.push([m.makeRotationY(.12*Math.floor(x/6)+.22*Math.floor(z/7)).scale(new T.Vector3(w,h+.06,w*1.3)).setPosition(x,y+h/2-.035,z).clone(),[0xbca992,0xb9bebb,0x96a8ae,0xd1c9ac,0xe0d4c4][j%5]]);
  }
  const houses=new T.InstancedMesh(new T.BoxGeometry(),new T.MeshLambertMaterial(),blocks.length);
  blocks.forEach(([m,c],i)=>{houses.setMatrixAt(i,m);houses.setColorAt(i,new T.Color(c));});
  world.add(houses);
}
