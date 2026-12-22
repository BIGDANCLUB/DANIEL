import * as T from 'three';
import {track} from './map-data.js';
import {ramp} from './direction.js';
import {at} from './cues.js';

export const runTime=at('0-2','熱海')-1.2;
export const progress=t=>.008+.977*ramp(t,-.61,runTime);
export function createTrain(world){
  const material=c=>new T.MeshLambertMaterial({color:c});
  const body=material(0xe9e8db),glass=material(0x12324d),stripe=material(0xff8617),green=material(0x258657);
  const box=new T.BoxGeometry();
  const cars=Array.from({length:6},(_,i)=>{
    const car=new T.Group();world.add(car);
    function add(x,y,z,w,h,d,mat){
      const m=new T.Mesh(box,mat);m.scale.set(w,h,d);m.position.set(x,y,z);car.add(m);
    }
    add(0,.128,0,.315,.235,.99,body);
    add(0,.146,0,.321,.1,.963,glass);
    add(0,.064,0,.326,.046,.984,green);
    add(0,.092,0,.328,.026,.984,stripe);
    for(let j=-4;j<=4;j++)add(0,.148,j*.098,.325,.108,.018,body);
    for(const k of [-1,1])add(0,.26,k*.214,.185,.034,.281,body);
    if(!i){
      add(0,.13,.5,.31,.219,.04,glass);
      for(const k of [-1,1])add(.111*k,.083,.527,.051,.035,.03,new T.MeshBasicMaterial({color:0xffffbc}));
    }
    return car;
  });
  return t=>{
    const u=progress(t),retire=1-ramp(t,runTime+.39,runTime+1.08);
    cars.forEach((car,i)=>{
      const f=u-i*.00445;
      car.visible=f>=0&&retire>0;
      if(!car.visible)return;
      const p=track.getPointAt(f),v=track.getTangentAt(f);
      car.position.copy(p).setY(p.y+.089);car.scale.set(.64,.685,.431).multiplyScalar(retire);car.rotation.x=-Math.asin(v.y);car.rotation.order="YXZ";
      car.rotation.y=Math.atan2(v.x,v.z);
    });
  };
}
