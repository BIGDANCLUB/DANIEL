import * as T from 'three';
import {makeGround} from './map-ground.js';
import {pos} from './map-data.js';
import {mix,ramp,visits,opening} from './direction.js';
import {pose} from './flight.js';

// 地形図の座標はkm。駅間では二つのローカル座標系を上空で結ぶ。
export async function createMap(renderer){
  const world=new T.Scene();
  world.background=new T.Color(.089,.182,.305);
  const camera=new T.OrthographicCamera(-960,960,540,-540,.05,460);
  await makeGround(world);
  return {frame(d){
    const {dt,index,summary}=d;
    const v=pose(d);
    let yaw=v.yaw,tilt=v.pitch,cy=v.cy;
    let zoom=540000/(v.range*Math.tan(v.fov*Math.PI/360));
    const aim=pos(visits[Math.max(0,index-1)].station).clone();
    if(d.opening){
      const len=opening.end-opening.start,u=d.clock/len,out=1-ramp(d.clock,len-1.5,len);
      aim.lerp(new T.Vector3(1.5-2*u,0,2),out);
      yaw=mix(yaw,.05+.16*u,out);
      tilt=mix(tilt,.95-.08*u,out);
      zoom*=Math.pow((10.2+1.2*u)/zoom,out);
      cy=mix(cy,541,out);
    }else if(summary){
      const u=dt/(d.s.end-d.s.start),out=ramp(dt,-.04,.61);
      aim.lerp(new T.Vector3(-3+7*u,0,9-5*u),out);
      yaw=.32+.19*u;
      tilt=mix(tilt,.79-.10*u,out);
      zoom*=Math.pow((9.7+1.1*u)/zoom,out);
      cy=mix(cy,541,out);
    }else if(index){
      aim.lerp(pos(d.s.station),ramp(dt,.18,.8));
    }
    const [jx,jy]=d.jitter??[0,0];
    camera.position.copy(aim).addScaledVector(new T.Vector3(Math.sin(yaw)*Math.cos(tilt),
      Math.sin(tilt),Math.cos(yaw)*Math.cos(tilt)),205);
    camera.lookAt(aim);
    camera.zoom=zoom;
    camera.setViewOffset(1920,1080,jx,540-cy+jy,1920,1080);
    camera.updateMatrixWorld();
    renderer.render(world,camera);
  }};
}
