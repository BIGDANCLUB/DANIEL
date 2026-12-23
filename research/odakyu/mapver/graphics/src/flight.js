import {clamp,ease,mix,ramp,visits} from './direction.js';

// 駅前に降りたときの方位・俯角・距離(m)、線路の先を見るときの方位・俯角・距離。方位は南から東回り。
export const views={
  新宿:        [-105,58,470, -20,20,700],
  代々木上原:  [70,60,400, -5,18,600],
  下北沢:      [ 160,60,380,  95,18,580],
  経堂:        [-75,60,380, 5,17,590],
  登戸:        [ 130,60,390,  55,18,600],
  向ヶ丘遊園:  [120,60,370, 45,18,580],
  小田急多摩センター:[-70,58,430, 5,18,660],
  町田:        [60,59,420, -10,18,640],
  中央林間:    [ 120,61,370,  50,17,570],
  湘南台:      [ -60,60,390,  15,17,600],
  藤沢:        [80,61,390, 5,16,610],
  本厚木:      [-120,59,400, -50,18,620],
  開成:        [60,60,360, -10,16,560],
  小田原:      [120,61,390, 45,16,630]
};
const rad=Math.PI/180;
const shortest=(a,b)=>((b-a+540)%360+360)%360-180;

// 俯角・方位・倍率を地形図と街で共有。駅間は0.5秒で最大高度、
// 等速成分を少し残し、駅の最後までドリーと旋回を続ける。
// 前半で駅前から線路の先へ視線を下げ、後半はやや高い位置から駅のまわりを回り続ける。
function travel(station,u){
  const [a,p,r,b,q,s]=views[station];
  const v=clamp(u/.56),k=.24*v+.76*ease(v),w=clamp((u-.44)/.56),o=w*w*(1.6-.6*w);
  const tokyo=station==='新宿';
  return {k,
    yaw:mix(a,b,tokyo?k+.12*Math.sin(Math.PI*k):k)+Math.sign(b-a)*(tokyo?16:58)*o,
    tilt:mix(mix(p,q,tokyo?k**3:k),36,o),
    distance:mix(mix(r,s,k),.86*s,o)};
}
// 冒頭の主要駅：線路の先を見る方位のまわりを、ゆっくり回り込みながら近づく。
function glide({station,u,index}){
  const [,,,b,,s]=views[station],side=index%2?-1:1;
  return {yaw:(b+side*(u-.5)*22)*rad,pitch:mix(37,31,u)*rad,altitude:0,range:mix(1.0,.84,u)*s,cy:470,fov:46,progress:u};
}
export function pose(d){
  if(d.opening&&d.target)return glide(d.stop);
  const {index,dt,summary,leaving,shot}=d;
  const u=leaving?1:clamp((dt-1)/(shot.end-shot.start-1));
  const m=travel(shot.station,u),k=m.k;
  const rise=leaving?ramp(dt,0,summary?.56:.48):1-ramp(dt,.5,1);
  const altitude=index?rise:1-ramp(dt,-.14,1)**1.65;
  let yaw=m.yaw;
  if(index&&!summary&&dt<1){
    const out=travel(visits[index-1].station,1).yaw;
    yaw=out+shortest(out,views[d.s.station][0])*ramp(dt,.06,.96);
  }
  const tilt=mix(m.tilt,71,altitude);
  const distance=m.distance;
  const high=summary?15000:!index?33500:14000;
  return {
    yaw:yaw*rad,pitch:tilt*rad,altitude,
    range:distance*Math.pow(high/distance,altitude),
    cy:mix(mix(551,641,k),540,altitude),
    fov:mix(mix(42,47,k),45,altitude),progress:k
  };
}
