import {clamp,ease,mix,ramp,visits} from './direction.js';

// 駅前に降りたときの方位・俯角・距離(m)、線路の先を見るときの方位・俯角・距離。
// 方位は南から東回り。東京は丸の内側、熱海は山側から海を見通す。
const views={
  東京:  [-105,60,414, -12,19,640],
  新橋:  [  65,64,455, 155,19,660],
  品川:  [ 244,59,440, 179,18,680],
  川崎:  [-118,63,412, -43,18,620],
  横浜:  [  45,60,463, -27,17,716],
  戸塚:  [ -64,64,314,  11,17,521],
  大船:  [  72,57,382,   8,17,610],
  藤沢:  [  27,61,383, 100,16,604],
  辻堂:  [ 161,58,350,  97,17,588],
  茅ケ崎:[  25,65,335, -62,16,523],
  平塚:  [-148,56,380, -84,18,600],
  大磯:  [ -15,63,289, -68,16,481],
  二宮:  [-168,59,295,-238,17,509],
  国府津:[ 181,64,338, 109,18,620],
  鴨宮:  [  25,58,316, 105,17,574],
  小田原:[ 212,61,384, 150,16,622],
  早川:  [  64,65,318, -29,16,487],
  真鶴:  [-100,59,323, -42,18,540],
  湯河原:[   9,64,331, -63,17,565],
  熱海:  [ -72,60,365,-202,21,543]
};
const rad=Math.PI/180;
const shortest=(a,b)=>((b-a+540)%360+360)%360-180;

// 俯角・方位・倍率を地形図と街で共有。駅間は0.5秒で最大高度、
// 等速成分を少し残し、駅の最後までドリーと旋回を続ける。
// 前半で駅前から線路の先へ視線を下げ、後半はやや高い位置から駅のまわりを回り続ける。
function travel(station,u){
  const [a,p,r,b,q,s]=views[station];
  const v=clamp(u/.56),k=.24*v+.76*ease(v),w=clamp((u-.44)/.56),o=w*w*(1.6-.6*w);
  const tokyo=station==='東京';
  return {k,
    yaw:mix(a,b,tokyo?k+.12*Math.sin(Math.PI*k):k)+Math.sign(b-a)*(tokyo?16:58)*o,
    tilt:mix(mix(p,q,tokyo?k**3:k),36,o),
    distance:mix(mix(r,s,k),.86*s,o)};
}
export function pose(d){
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
